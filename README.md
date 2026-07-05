# 🧞 JobGenie — AI Job Description Generator

> Turn a job title into a comprehensive, recruiter-ready job description in seconds.

**JobGenie** is a working MVP that realizes the system proposed in the peer-reviewed research paper
**“Optimizing Recruitment Processes: Harnessing the Power of LLM Models for Efficient Job Description Creation”** (Soham Dharne et al., 2025).

The paper (published in 2025) identified that manual job-description creation is time-consuming, subjective, inconsistent, and hard to optimize for visibility. This app — built afterwards as a practical realization of that research — turns structured recruiter input into a polished description using NLP and a large language model (**Llama**).

🔗 **Live demo:** _add your Streamlit URL here after deploying_

---

## ✨ Features

- **Structured input → full description** — role, seniority, work mode, skills, and tone.
- **Live Llama generation** via the Groq API, with a **deterministic template fallback** so the demo never breaks (even without an API key or during rate limits).
- **Four tones** — professional, friendly, inclusive, startup — with bias-aware prompting.
- **Download** the result as Markdown.
- **One-click example roles** to try instantly.
- Clean dark UI built with **Streamlit**.

---

## 🏗️ How it works

```
Recruiter input (Streamlit form)
      │
      ▼
jobgenie_core.generate()
      │
      ├─ GROQ_API_KEY set ─► Groq / Llama 3.x ─► Markdown JD
      │
      └─ no key / error   ─► deterministic template generator ─► Markdown JD
      │
      ▼
Rendered in the app · downloadable as .md
```

This mirrors the paper's pipeline: structured input → NLP/LLM processing → generated description → review-ready output.

---

## 🚀 Run locally

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) add a free Groq key for live Llama generation
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
#   then paste your key from https://console.groq.com/keys

# 3. Run
streamlit run streamlit_app.py
```

Without a key, JobGenie runs in **template mode** and is fully usable.

---

## ☁️ Deploy to Streamlit Community Cloud (free live link)

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. **New app** → pick this repo, branch `main`, main file `streamlit_app.py`.
4. Under **Advanced settings → Secrets**, add:
   ```toml
   GROQ_API_KEY = "your_key_here"
   ```
5. Deploy — you get a public `*.streamlit.app` URL for your portfolio and LinkedIn.

---

## 🧰 Tech stack

| Layer     | Choice                    |
| --------- | ------------------------- |
| App       | Streamlit                 |
| Language  | Python 3.9+               |
| LLM       | Llama 3.x via Groq API    |
| Hosting   | Streamlit Community Cloud |

---

## 📄 Research paper

Implements the concepts from:

> **Optimizing Recruitment Processes: Harnessing the Power of LLM Models for Efficient Job Description Creation.**
> Soham Dharne, Ritesh Patil, Rutuja Vhanamane, Pallavi Mohite, Sajid Momin. 2025.

---

## 📝 License

MIT © Soham Dharne
