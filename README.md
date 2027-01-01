# 📟 REAPER-1
**Full Tactical Name:** `DEFCON-1 REAPER AUTONOMOUS RESOLVER // ALL-DOMAIN MATH ENGINE`

REAPER-1 is an autonomous mathematical firing-solution engine built with **Streamlit** and powered by **Groq** (`openai/gpt-oss-120b`, `openai/gpt-oss-20b`, and `qwen/qwen3.8-27b`). Designed with a dark military HUD interface, it solves problems across algebra, calculus, geometry, probability, linear algebra, and theoretical number theory with clean LaTeX rendering and threaded follow-up Q&A.

---

## 🎯 Strike Tiers

| Strike Tier | Reasoning Effort | Output Payload |
| :--- | :--- | :--- |
| **STRIKE** | `low` | Direct hit: Target Equation, Final Answer, and a 1-line verification check. |
| **PRECISION STRIKE** *(Default)* | `medium` | Step-by-step firing solution, an alternate solving trajectory, verification, and concepts used. |
| **ORBITAL STRIKE** | `high` | Exhaustive derivation, full alternate mathematical trajectory, domain/edge-case checks, and rigorous proof telemetry. |

---

## ⚙️ Key Features
* **Tactical Military HUD:** Matte olive-drab, desert-khaki, and sage-green terminal interface with custom HTML/CSS cards.
* **Native LaTeX Math Rendering:** Cleanly formats stacked fractions, radicals, integrals, limits, and matrices via Streamlit's KaTeX engine.
* **Inline Follow-Up Comms:** Each solved target in the Combat Log includes a context-aware follow-up chatbox to drill down into specific steps or ask for alternate shortcuts.
* **Multi-Model Fallback:** Automatically cycles through Groq reasoning and general models if a rate limit or timeout occurs.
* **Combat Log Export:** Download full session solutions and follow-up threads as a clean `.txt` telemetry report.

---

## 🚀 Local Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure your Groq API key locally** (create a `.env` file in the root directory—do **not** commit this file to GitHub):
   ```env
   GROQ_API_KEY=gsk_your_actual_groq_api_key_here
   ```

3. **Create a local `config.py`** (keep local only—do **not** upload to GitHub):
   ```python
   import os
   from pathlib import Path
   from dotenv import load_dotenv

   load_dotenv(Path(__file__).with_name(".env"), override=True)
   GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
   ```

4. **Launch the HUD:**
   ```bash
   streamlit run Main8.py
   ```

---

## ☁️ Deploying on Streamlit Community Cloud

1. Push **only** the safe repository files to GitHub:
   * `Main8.py`
   * `GROQ8.py`
   * `requirements.txt`
   * `README.md`
   * `.streamlit/config.toml`
2. Go to [share.streamlit.io](https://streamlit.io) and click **New app**.
3. Select your GitHub repository and set **Main file path** to `Main8.py`.
4. Open **Advanced settings → Secrets**, paste your API key in TOML format, and click **Deploy**:
   ```toml
   GROQ_API_KEY = "gsk_your_actual_groq_api_key_here"
   ```
