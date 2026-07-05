"""JobGenie — AI Job Description Generator (Streamlit app).

A working MVP realizing the system proposed in the published research paper
"Optimizing Recruitment Processes: Harnessing the Power of LLM Models for
Efficient Job Description Creation" (Dharne et al., 2025).
"""

import os

import streamlit as st

from jobgenie_core import JobInput, generate, validate

# --------------------------------------------------------------------------- #
# Page config + styling
# --------------------------------------------------------------------------- #
st.set_page_config(
    page_title="JobGenie — AI Job Description Generator",
    page_icon="🧞",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container { padding-top: 2.2rem; max-width: 1200px; }
      .jg-badge {
        display: inline-block; padding: 4px 12px; border-radius: 999px;
        border: 1px solid #2a3454; background: rgba(124,92,255,.12);
        color: #9d86ff; font-size: 13px; font-weight: 500;
      }
      .jg-hero h1 { font-size: 2.4rem; line-height: 1.15; margin: .6rem 0 .3rem; }
      .jg-grad { background: linear-gradient(90deg,#9d86ff,#33e1c0);
                 -webkit-background-clip: text; background-clip: text;
                 -webkit-text-fill-color: transparent; }
      .jg-sub { color: #9aa3b8; font-size: 1.02rem; max-width: 640px; }
      .jg-result {
        border: 1px solid #1e2740; border-radius: 16px; padding: 1.4rem 1.6rem;
        background: rgba(17,23,38,.6);
      }
      .jg-pill-live { color:#33e1c0; font-weight:600; }
      .jg-pill-tpl  { color:#9d86ff; font-weight:600; }
      div[data-testid="stForm"] {
        border: 1px solid #1e2740; border-radius: 16px; padding: 1.2rem 1.4rem;
        background: rgba(17,23,38,.5);
      }
    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------------------------------------------------------------- #
# Session state defaults + example loader
# --------------------------------------------------------------------------- #
DEFAULTS = {
    "title": "",
    "company": "",
    "industry": "",
    "location": "",
    "work_mode": "Hybrid",
    "seniority": "Mid-level",
    "tone": "Professional",
    "responsibilities": "",
    "skills": "",
}
for k, v in DEFAULTS.items():
    st.session_state.setdefault(k, v)

EXAMPLES = [
    {
        "title": "Machine Learning Engineer", "company": "Nimbus AI",
        "industry": "Artificial Intelligence", "location": "Bengaluru, India",
        "work_mode": "Hybrid", "seniority": "Mid-level", "tone": "Startup",
        "responsibilities": "", "skills": "Python, PyTorch, NLP, MLOps, AWS",
    },
    {
        "title": "Frontend Developer", "company": "Brightline",
        "industry": "SaaS", "location": "Remote",
        "work_mode": "Remote", "seniority": "Entry-level", "tone": "Friendly",
        "responsibilities": "", "skills": "React, TypeScript, Tailwind CSS, REST APIs",
    },
    {
        "title": "Product Manager", "company": "Vaultify",
        "industry": "Fintech", "location": "Mumbai, India",
        "work_mode": "On-site", "seniority": "Senior", "tone": "Professional",
        "responsibilities": "", "skills": "Roadmapping, Agile, Stakeholder management, Analytics",
    },
]


def load_example() -> None:
    idx = st.session_state.get("_ex_idx", 0) % len(EXAMPLES)
    st.session_state["_ex_idx"] = idx + 1
    for k, v in EXAMPLES[idx].items():
        st.session_state[k] = v


def get_api_key() -> str | None:
    """Read the Groq key from Streamlit secrets or the environment."""
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GROQ_API_KEY")


WORK_MODES = ["On-site", "Hybrid", "Remote"]
SENIORITIES = ["Internship", "Entry-level", "Mid-level", "Senior", "Lead / Principal"]
TONES = ["Professional", "Friendly", "Inclusive", "Startup"]

SENIORITY_KEY = {
    "Internship": "internship", "Entry-level": "entry", "Mid-level": "mid",
    "Senior": "senior", "Lead / Principal": "lead",
}
TONE_KEY = {"Professional": "professional", "Friendly": "friendly",
            "Inclusive": "inclusive", "Startup": "startup"}

# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.markdown("### 🧞 JobGenie")
    st.caption("AI job description generator")
    st.markdown("---")
    st.markdown("**How it works**")
    st.markdown(
        "1. Describe the role (title, seniority, skills, tone).\n"
        "2. Inputs become a guided prompt for a **Llama** model.\n"
        "3. A structured, inclusive description is generated instantly."
    )
    st.markdown("---")
    st.markdown("**Based on published research**")
    st.caption(
        "“Optimizing Recruitment Processes: Harnessing the Power of LLM Models "
        "for Efficient Job Description Creation.” Dharne et al., 2025."
    )
    st.markdown("---")
    if get_api_key():
        st.success("Llama live mode is active.", icon="⚡")
    else:
        st.info("Template mode (add GROQ_API_KEY for live Llama).", icon="📝")

# --------------------------------------------------------------------------- #
# Hero
# --------------------------------------------------------------------------- #
st.markdown('<span class="jg-badge">⚡ Powered by Llama · From a peer-reviewed research paper (2025)</span>',
            unsafe_allow_html=True)
st.markdown(
    '<div class="jg-hero"><h1>Turn a job title into a '
    '<span class="jg-grad">recruiter-ready</span> description in seconds</h1></div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="jg-sub">JobGenie uses NLP and a large language model to generate '
    "comprehensive, consistent and personalized job descriptions — eliminating the "
    "hours recruiters spend writing them by hand.</p>",
    unsafe_allow_html=True,
)
st.write("")

# --------------------------------------------------------------------------- #
# Main layout: input form | result
# --------------------------------------------------------------------------- #
left, right = st.columns([1, 1], gap="large")

with left:
    st.button("✨ Try an example", on_click=load_example, use_container_width=False)
    with st.form("job_form"):
        st.text_input("Job title *", key="title", placeholder="e.g. Machine Learning Engineer")
        c1, c2 = st.columns(2)
        c1.text_input("Company", key="company", placeholder="Nimbus AI")
        c2.text_input("Industry", key="industry", placeholder="Fintech")
        c3, c4 = st.columns(2)
        c3.text_input("Location", key="location", placeholder="Bengaluru, India")
        c4.selectbox("Work mode", WORK_MODES, key="work_mode")
        c5, c6 = st.columns(2)
        c5.selectbox("Seniority", SENIORITIES, key="seniority")
        c6.selectbox("Tone", TONES, key="tone")
        st.text_area("Key responsibilities (optional)", key="responsibilities",
                     placeholder="Comma or line separated hints…", height=80)
        st.text_area("Required skills (optional)", key="skills",
                     placeholder="Python, PyTorch, NLP, AWS…", height=80)
        submitted = st.form_submit_button("✦ Generate job description", type="primary",
                                          use_container_width=True)

with right:
    st.markdown("#### Result")
    if submitted:
        job = JobInput(
            title=st.session_state["title"],
            company=st.session_state["company"],
            industry=st.session_state["industry"],
            location=st.session_state["location"],
            seniority=SENIORITY_KEY[st.session_state["seniority"]],
            work_mode=st.session_state["work_mode"].lower(),
            responsibilities=st.session_state["responsibilities"],
            skills=st.session_state["skills"],
            tone=TONE_KEY[st.session_state["tone"]],
        )
        err = validate(job)
        if err:
            st.error(err)
        else:
            with st.spinner("Generating with Llama…"):
                md, source, note = generate(job, get_api_key())
            if source == "llama":
                st.markdown('<span class="jg-pill-live">⚡ Llama live</span>',
                            unsafe_allow_html=True)
            else:
                st.markdown('<span class="jg-pill-tpl">◇ Template mode</span>',
                            unsafe_allow_html=True)
            if note:
                st.caption(note)
            with st.container(border=True):
                st.markdown(md)
            st.download_button(
                "⬇ Download .md", data=md,
                file_name=f"{(job.title or 'job-description').replace(' ', '-')}.md",
                mime="text/markdown",
            )
    else:
        st.info("Fill in a role on the left and JobGenie will craft a complete, "
                "recruiter-ready job description in seconds. 🧞", icon="🪄")

st.write("")
st.markdown("---")
st.caption("🧞 JobGenie — built by Soham Dharne · Streamlit · Llama (Groq) · "
           "based on the 2025 research paper.")
