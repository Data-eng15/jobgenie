"""Core job-description generation logic for JobGenie.

Implements the paper's pipeline: structured recruiter input -> LLM (Llama)
generation, with a deterministic template fallback so the app is always
functional even without an API key or during rate limits / outages.

Paper: "Optimizing Recruitment Processes: Harnessing the Power of LLM Models
for Efficient Job Description Creation." Dharne et al., 2025.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

import requests

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "llama-3.3-70b-versatile"
REQUEST_TIMEOUT = 30

SENIORITY_LABEL = {
    "internship": "Internship",
    "entry": "Entry-level",
    "mid": "Mid-level",
    "senior": "Senior",
    "lead": "Lead / Principal",
}

TONE_GUIDANCE = {
    "professional": "clear, polished and corporate",
    "friendly": "warm, approachable and human",
    "inclusive": "inclusive, bias-aware and welcoming to all backgrounds",
    "startup": "energetic, ambitious and startup-flavoured",
}


@dataclass
class JobInput:
    title: str
    company: str = ""
    industry: str = ""
    location: str = ""
    seniority: str = "mid"
    work_mode: str = "hybrid"
    responsibilities: str = ""
    skills: str = ""
    tone: str = "professional"


def validate(job: JobInput) -> Optional[str]:
    """Return an error string, or None if the input is valid."""
    if not job.title or not job.title.strip():
        return "Job title is required."
    if len(job.title) > 120:
        return "Job title is too long (max 120 characters)."
    return None


def build_prompt(job: JobInput) -> str:
    """Build the instruction prompt sent to the Llama model."""
    lines = [
        "You are JobGenie, an expert technical recruiter and copywriter.",
        "Write a complete, compelling job description in Markdown for the role below.",
        "",
        f"Role: {job.title}",
        f"Company: {job.company or '(a growing organization)'}",
    ]
    if job.industry:
        lines.append(f"Industry: {job.industry}")
    if job.location:
        lines.append(f"Location: {job.location}")
    lines += [
        f"Seniority: {SENIORITY_LABEL.get(job.seniority, job.seniority)}",
        f"Work mode: {job.work_mode}",
    ]
    if job.responsibilities:
        lines.append(f"Key responsibilities hints: {job.responsibilities}")
    if job.skills:
        lines.append(f"Required skills hints: {job.skills}")
    lines += [
        f"Tone: {TONE_GUIDANCE.get(job.tone, job.tone)}",
        "",
        "Structure the output with these Markdown sections in order:",
        "# {Job Title}",
        "## About the Role (2-3 sentence summary)",
        "## Key Responsibilities (5-7 bullet points)",
        "## Required Qualifications (5-6 bullet points)",
        "## Preferred / Nice-to-Have (3-4 bullet points)",
        "## What We Offer (3-4 bullet points)",
        "",
        "Rules: Be specific and realistic to the seniority level. Do not invent a salary.",
        "Avoid biased or exclusionary language. Return ONLY the Markdown, no preamble.",
    ]
    return "\n".join(lines)


def _to_bullets(raw: str, fallback: List[str]) -> List[str]:
    if not raw or not raw.strip():
        return fallback
    parts = [p.strip() for chunk in raw.splitlines() for p in chunk.split(",")]
    parts = [p for p in parts if p]
    return parts[:8] if parts else fallback


def template_job_description(job: JobInput) -> str:
    """Deterministic fallback generator. Always available, no API needed."""
    org = job.company.strip() or "our team"
    sector = f" in the {job.industry.strip()} space" if job.industry.strip() else ""
    level = SENIORITY_LABEL.get(job.seniority, job.seniority)
    loc = job.location.strip() or ("Remote" if job.work_mode == "remote" else "On-site")

    resp = _to_bullets(
        job.responsibilities,
        [
            f"Own and deliver core {job.title} work from concept through to production",
            "Collaborate cross-functionally with product, design and engineering peers",
            "Translate business requirements into clear, actionable deliverables",
            "Uphold quality, documentation and best-practice standards",
            "Continuously improve processes, tooling and team output",
        ],
    )
    skills = _to_bullets(
        job.skills,
        [
            f"Proven experience relevant to a {level.lower()} {job.title} role",
            "Strong problem-solving and communication skills",
            "Ability to work independently and manage priorities",
            f"Comfort collaborating in a {job.work_mode} environment",
            "A track record of shipping high-quality work",
        ],
    )

    resp_md = "\n".join(f"- {b}" for b in resp)
    skills_md = "\n".join(f"- {b}" for b in skills)

    return f"""# {job.title}

## About the Role
{org} is hiring a {level} **{job.title}**{sector}. Based in {loc} ({job.work_mode}), \
you'll play a pivotal part in driving impact and growth. This is a hands-on role for \
someone who thrives on ownership and delivering real results.

## Key Responsibilities
{resp_md}

## Required Qualifications
{skills_md}

## Preferred / Nice-to-Have
- Familiarity with modern tooling and industry best practices
- Experience working in fast-paced, collaborative teams
- A growth mindset and eagerness to learn

## What We Offer
- A supportive, high-trust team and real ownership of your work
- Opportunities to grow, learn and take on new challenges
- A {job.work_mode} setup with flexibility that respects your time

---
*Generated by JobGenie · template mode (add a GROQ_API_KEY for live Llama generation).*"""


def generate(
    job: JobInput,
    api_key: Optional[str],
    model: str = DEFAULT_MODEL,
) -> Tuple[str, str, Optional[str]]:
    """Generate a job description.

    Returns (markdown, source, note) where source is "llama" or "template".
    Falls back to the template generator on any error.
    """
    if not api_key:
        return template_job_description(job), "template", None

    try:
        resp = requests.post(
            GROQ_URL,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            json={
                "model": model,
                "temperature": 0.6,
                "max_tokens": 1200,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are JobGenie, an expert recruiter that writes clear, "
                            "inclusive, well-structured job descriptions in Markdown."
                        ),
                    },
                    {"role": "user", "content": build_prompt(job)},
                ],
            },
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException:
        return (
            template_job_description(job),
            "template",
            "Network error reaching model; served template.",
        )

    if resp.status_code != 200:
        return (
            template_job_description(job),
            "template",
            f"Live model unavailable (HTTP {resp.status_code}); served template.",
        )

    try:
        content = resp.json()["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, ValueError):
        content = ""

    if not content:
        return (
            template_job_description(job),
            "template",
            "Empty model response; served template.",
        )

    return content, "llama", None
