# 🧠 AI Resume Optimizer (Local & Free)

An AI-powered resume analysis tool built with **Streamlit**, **LangChain**, and a **local LLM via Ollama**.  
It helps you optimize your resume for a specific role without sending your data to any external paid API.

## ✨ Features

- 🎯 **Target Role-Aware Analysis** – Tailors feedback to the role you specify  
- 📌 **Overall Resume Review** – Strengths, weaknesses, and concrete improvement tips  
- 📊 **ATS Match Score (0–100)** – Estimate of how well your resume matches the role/JD  
- 🧩 **Keywords Analysis** – Missing and weak keywords across tech, tools, domain, soft skills  
- ✏️ **Improved Bullet Points** – Stronger, impact-focused bullets with action + metrics  
- ⭐ **Professional Summary Generator** – 2–3 line summary for the top of your resume  
- 🧾 **Two Input Modes** – Paste text **or** upload a **PDF resume**  
- 🔒 **100% Local** – Uses a local Ollama model (e.g. `llama3`), no cloud LLM required

---

## 🧱 Tech Stack

- [Streamlit](https://streamlit.io/) – UI
- [LangChain](https://www.langchain.com/) – LLM orchestration
- [Ollama](https://ollama.com/) – Local LLM runtime (e.g. `llama3`, `phi3`, `mistral`)
- [PyPDF](https://pypi.org/project/pypdf/) – PDF text extraction
- `python-dotenv` – environment variable loading

---

## 📂 Project Structure

```bash
AI-Resume-Optimizer/
├─ resume_optimizer_app.py   # Main Streamlit app
├─ requirements.txt          # Python dependencies
├─ .gitignore
└─ README.md
