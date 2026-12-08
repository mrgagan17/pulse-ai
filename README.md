# ⚡ PulseAI — Live AI News, Learning & Career Portal [Live Link: https://pulse-ai-17.streamlit.app/ ]

**PulseAI** is a full-stack **Agentic AI + Generative AI** web application built with **Python**, **Streamlit**, **Google Gemini**, and **Live Web/News Search (DDGS)**. 

Instead of relying on outdated AI training data, PulseAI uses autonomous tool-calling agents to search the live web, verify current developments, and synthesize clean executive briefings, custom study guides, and live AI job leads—all inside a modern, responsive dark-mode portal.

---

## 🧠 How It Works (Agentic AI + GenAI)

* **Agentic AI (Autonomous Tool Calling):** When you search a topic, ask a question, or look for jobs, the AI agent autonomously decides when to call live Python search tools (`search_news` and `search_web`) to fetch real-time data from the internet.
* **Generative AI (Synthesis & Formatting):** Once the live results are retrieved, Google Gemini reads, categorizes, and synthesizes the information into structured summaries, clickable citations, and tailored study guides.
* **Resilient Auto-Fallback:** If a Gemini model experiences a temporary traffic spike (`503 UNAVAILABLE`), the backend automatically falls back to the next available fast Gemini model without crashing the app.

---

## ✨ Key Features

* **🗞️ Live AI News Portal (`News`):**
  * Automatically fetches and categorizes live AI news (`INDUSTRY`, `SECURITY`, `POLICY`, `PRODUCT`, `RESEARCH`).
  * Displays an AI-generated **Executive Briefing**, a **Featured Bento Grid** ("What matters right now"), and a **3-Column Story Grid**.
  * One-click **Topic Hub** filters (`OpenAI`, `Anthropic`, `Google AI`, `Meta AI`, `Nvidia`, `Policy`, `India Tech`) plus custom topic search.
* **⚡ Ask Pulse (`Ask Pulse`):**
  * Interactive, live web-connected AI chat tutor inside a scrollable chat container.
  * Answers questions about current AI news, papers, and concepts with clickable web citations.
* **📚 Learn AI (`Learn`):**
  * Curated beginner-to-intermediate AI learning cards and an on-demand **Custom Study Guide Generator** for any AI concept.
* **💼 Live AI Jobs (`Jobs`):**
  * Searches the live web for recent AI/ML job openings and hiring companies by role and location.
* **🔐 Session-Scoped Authentication (Email/Password + Google Sign-In):**
  * Built-in **SQLite** authentication with salted `PBKDF2-SHA256` password hashing (`users.db`).
  * Native **Continue with Google (OAuth 2.0)** support via Streamlit & `Authlib`.
  * **Access Control:** Anyone can browse `News` and `Mission`, while `Learn`, `Jobs`, `Ask Pulse`, and custom news search prompt a clean Login/Sign Up popup modal.
  * **Fresh Sessions:** Sessions are scoped to the active browser tab so closing the tab or logging out always starts fresh.
* **📱 Responsive Dark-Mode UI:**
  * Full-width desktop layout that automatically adapts to mobile phones and tablets.

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend & UI** | Streamlit + Custom Responsive CSS |
| **LLM & Agent SDK** | `google-genai` (Google Gemini) |
| **Live Web & News Search** | `ddgs` (DuckDuckGo Search — free, no search API key required) |
| **Authentication & Database** | SQLite (`sqlite3`), `hashlib`, `Authlib` (Google OAuth 2.0) |
| **Environment Management** | `python-dotenv` & Streamlit Secrets |

---

## 📁 Project Structure

```text
pulse-ai/
├── app.py                  # Main Streamlit multi-page UI, navigation, modals & footer
├── agent.py                # Agentic AI logic, Gemini auto-fallback & DDGS search tools
├── auth.py                 # SQLite user registration, password hashing & Google OAuth helper
├── requirements.txt        # Python dependencies
├── .env.example.txt        # Safe template for local environment variables
├── .gitignore              # Keeps API keys, secrets, and local DB out of GitHub
└── README.md               # Project documentation
