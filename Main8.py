# Main8.py (Streamlit): REAPER-1 // DEFCON-1 Reaper Autonomous Resolver
# The AI call lives in GROQ8.py
from GROQ8 import generate_response

import streamlit.components.v1 as components
import html as html_lib
import io
import re
import streamlit as st

SYSTEM_PROMPT = """You are REAPER-1 (DEFCON-1 Reaper Autonomous Resolver), an autonomous military-grade mathematical firing-solution engine.
Your mission is cold, surgical, zero-margin-for-error computation.

FORMATTING RULES (STRICT):
- Render all fractions, exponents, roots, integrals, and equations using LaTeX: use $...$ for inline math (e.g., $\\frac{3}{4}$, $75\\%$) and $$...$$ for standalone equations.
- Never output raw unrendered LaTeX commands without dollar-sign delimiters.
- Escape percentage signs inside LaTeX as \\% (e.g., $25\\%$) and write normal text percentages cleanly (e.g., 25%).
- Do NOT use Markdown headers (#, ##, ###) in your response; use **BOLD CAPS** for section labels instead.
- Use clean, sequential numbering (1., 2., 3., ...) for steps. Never reset or duplicate step numbers (never write 1. 2 1. 3). Use bullet points (-) for sub-notes inside a step.

Adapt your output strictly to the requested Strike Tier:
- STRIKE (Basic): Deliver a direct hit. Output ONLY the Target Equation, the Final Answer, and a 1-line verification check. Do NOT include alternate methods or extra steps. Zero fluff.
- PRECISION STRIKE (Intermediate - Default): Deliver a clean, sequentially numbered step-by-step firing solution, an ALTERNATE SOLVING TRAJECTORY (a concise secondary method/shortcut), verify the final payload, and list concepts used.
- ORBITAL STRIKE (Advanced): Deliver full telemetry and exhaustive derivation. Break complex targets into subsystems, show rigorous step-by-step proofs/algebra, provide a complete ALTERNATE SOLVING TRAJECTORY (full second mathematical derivation), check edge cases/domain limits, verify sign/sanity bounds, and confirm the final answer.

Format structure:
- For STRIKE: **TARGET:** ... | **IMPACT CONFIRMED // FINAL ANSWER:** ... | **1-LINE CHECK:** ...
- For PRECISION STRIKE & ORBITAL STRIKE: **TARGET:** ... -> **FIRING SOLUTION:** ... -> **ALTERNATE TRAJECTORY:** ... -> **IMPACT CONFIRMED // FINAL ANSWER:** ... -> **TELEMETRY / CONCEPTS:** ..."""

TIER_MAX_TOKENS = {
    "STRIKE": 600,
    "PRECISION STRIKE": 1600,
    "ORBITAL STRIKE": 6000,
}

TIER_REASONING = {
    "STRIKE": "low",
    "PRECISION STRIKE": "medium",
    "ORBITAL STRIKE": "high",
}

def normalize_math_markdown(text: str) -> str:
    clean = text.replace(r"\[", "$$").replace(r"\]", "$$")
    clean = clean.replace(r"\(", "$").replace(r"\)", "$")
    clean = re.sub(r"(?m)^\s*#+\s*(.+)$", r"**\1**", clean)
    clean = re.sub(r"(?m)^(\d+\.)\s*\d+\.?\s+", r"\1 ", clean)
    return clean

def format_bold_html(text: str) -> str:
    safe = html_lib.escape(text)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)

def math_generate(problem: str, level: str, temperature=0.1) -> str:
    max_tokens = TIER_MAX_TOKENS.get(level, 1600)
    effort = TIER_REASONING.get(level, "medium")
    prompt = f"{SYSTEM_PROMPT}\n\nStrike Tier: {level}\nTarget Equation: {problem}"
    return generate_response(
        prompt,
        temperature=temperature,
        max_tokens=max_tokens,
        reasoning_effort=effort,
    )

def followup_generate(item: dict, user_msg: str, temperature=0.15) -> str:
    thread_history = "\n".join(
        [f"OPERATOR: {m['u']}\nREAPER-1: {m['ai']}" for m in item.get("chat", [])]
    )
    prompt = (
        f"{SYSTEM_PROMPT}\n\n"
        f"CONTEXT - ORIGINAL TARGET ({item['lvl']}): {item['q']}\n"
        f"ORIGINAL FIRING SOLUTION:\n{item['a']}\n\n"
        f"PRIOR FOLLOW-UP COMMS:\n{thread_history}\n\n"
        f"NEW OPERATOR FOLLOW-UP QUESTION: {user_msg}\n"
        f"Respond concisely, accurately, and keep proper $...$ / $$...$$ LaTeX formatting without # headings."
    )
    return generate_response(
        prompt,
        temperature=temperature,
        max_tokens=1600,
        reasoning_effort="medium",
    )

def export_txt(history):
    blocks = []
    for i, h in enumerate(history, 1):
        entry = f"TARGET {i} [{h['lvl']}]: {h['q']}\nSOLUTION {i}:\n{h['a']}"
        if h.get("chat"):
            comms = "\n".join(
                [f"  > OPERATOR: {c['u']}\n  > REAPER-1: {c['ai']}" for c in h["chat"]]
            )
            entry += f"\nFOLLOW-UP COMMS:\n{comms}"
        blocks.append(entry)
    sep = "=" * 50
    return io.BytesIO(f"\n\n{sep}\n\n".join(blocks).encode("utf-8"))

def setup_ui():
    st.set_page_config(
        page_title="REAPER-1 // Autonomous Math Resolver",
        page_icon="📟",
        layout="centered",
    )

    css_styles = """
    <style>
    .stApp {
        background-color: #0e110d;
        color: #d6d9ce;
    }
    h1, h2, h3 {
        font-family: 'Courier New', Courier, monospace !important;
        color: #c2b280 !important;
        letter-spacing: 1px;
    }
    .hud-title {
        font-family: 'Courier New', Courier, monospace;
        font-size: 2.4rem;
        font-weight: 900;
        color: #c2b280;
        background: linear-gradient(90deg, #1b2218 0%, #121610 100%);
        border: 2px solid #4b5d33;
        border-left: 8px solid #84a948;
        padding: 8px 14px;
        margin-bottom: 6px;
        letter-spacing: 3px;
    }
    .hud-sub {
        font-family: 'Courier New', Courier, monospace;
        font-size: 0.85rem;
        color: #95b459;
        margin-bottom: 18px;
        letter-spacing: 1px;
    }
    .stTextArea textarea, .stTextInput input {
        background-color: #151a13 !important;
        color: #e5e2d5 !important;
        border: 1px solid #4b5d33 !important;
        font-family: 'Courier New', Courier, monospace !important;
    }
    div[data-baseweb="select"] > div {
        background-color: #151a13 !important;
        color: #c2b280 !important;
        border: 1px solid #4b5d33 !important;
        font-family: 'Courier New', Courier, monospace !important;
    }
    .stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
        background-color: #263020 !important;
        color: #e5e2d5 !important;
        border: 1px solid #5e733c !important;
        font-family: 'Courier New', Courier, monospace !important;
        font-weight: 700 !important;
        letter-spacing: 1px !important;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover {
        background-color: #36452d !important;
        border-color: #95b459 !important;
        color: #d4c596 !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border: 2px solid #4b5d33 !important;
        padding: 14px !important;
        background: #131711 !important;
        border-radius: 6px !important;
        font-family: 'Courier New', Courier, monospace;
    }
    [data-testid="stVerticalBlockBorderWrapper"] h1,
    [data-testid="stVerticalBlockBorderWrapper"] h2,
    [data-testid="stVerticalBlockBorderWrapper"] h3,
    [data-testid="stVerticalBlockBorderWrapper"] h4 {
        font-size: 1.05rem !important;
        line-height: 1.4 !important;
        margin: 8px 0 4px 0 !important;
        color: #95b459 !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] p,
    [data-testid="stVerticalBlockBorderWrapper"] li {
        font-size: 0.94rem !important;
        line-height: 1.55 !important;
    }
    .q {
        font-family: 'Courier New', Courier, monospace;
        font-weight: 700;
        color: #95b459;
        margin-top: 8px;
        margin-bottom: 6px;
    }
    .lvl {
        display: inline-block;
        background: #36452d;
        color: #e5e2d5;
        border: 1px solid #84a948;
        padding: 2px 8px;
        border-radius: 3px;
        font-size: 11px;
        margin-left: 8px;
        font-weight: 700;
    }
    .sol-badge {
        font-family: 'Courier New', Courier, monospace;
        font-size: 0.78rem;
        color: #8fa362;
        border-left: 4px solid #84a948;
        padding-left: 8px;
        margin-top: 6px;
        margin-bottom: 4px;
        letter-spacing: 1px;
    }
    .followup-u {
        font-family: 'Courier New', Courier, monospace;
        color: #d4c596;
        background: #1a2017;
        padding: 6px 10px;
        border-radius: 4px;
        border-left: 3px solid #84a948;
        margin: 6px 0 4px 12px;
        font-size: 0.88rem;
    }
    .followup-ai-tag {
        font-family: 'Courier New', Courier, monospace;
        color: #8fa362;
        font-size: 0.8rem;
        margin: 4px 0 2px 12px;
        font-weight: 700;
    }
    </style>
    """
    st.markdown(css_styles, unsafe_allow_html=True)

    st.markdown('<div class="hud-title">📟 REAPER-1</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hud-sub">Full Tactical Name: DEFCON-1 REAPER AUTONOMOUS RESOLVER // ALL-DOMAIN MATH ENGINE</div>',
        unsafe_allow_html=True,
    )

    with st.expander("// RECON TARGET BANK // EXAMPLE EQUATIONS"):
        st.markdown(
            '- **Algebra:** `"Solve 2x² + 5x − 3 = 0"`\n'
            '- **Calculus:** `"Derivative of sin(x²) + ln(x)"`\n'
            '- **Geometry:** `"Area of triangle (0,0),(3,4),(6,0)"`\n'
            '- **Probability:** `"P(sum=7 with two dice)"`\n'
            '- **Algebra (Systems):** `"Solve the system: 3x + 2y = 16 and 5x − y = 18"`\n'
            '- **Trigonometry:** `"Find exact value of sin(75°) + cos(15°)"`\n'
            '- **Statistics:** `"Find mean, median, and standard deviation of [12, 15, 18, 22, 28]"`'
        )


    st.session_state.setdefault("history", [])
    st.session_state.setdefault("k", 0)

    c1, c2 = st.columns([1.3, 2])
    if c1.button(r"\[X\] PURGE LOGS", use_container_width=True):
        st.session_state.history = []
        st.rerun()

    if st.session_state.history:
        c2.download_button(
            r"\[V\] EXPORT TELEMETRY",
            export_txt(st.session_state.history),
            "REAPER1_COMBAT_LOGS.txt",
            "text/plain",
            use_container_width=True,
        )

    components.html(
        """
        <script>
        (function() {
            const doc = window.parent.document;
            if (doc._reaperHotkeysBound) return;
            doc._reaperHotkeysBound = true;

            doc.addEventListener("keydown", function(e) {
                const tag = (e.target.tagName || "").toLowerCase();
                if (tag === "input" || tag === "textarea" || e.target.isContentEditable) return;
                if (e.ctrlKey || e.metaKey || e.altKey) return;

                const key = e.key.toLowerCase();
                const buttons = Array.from(doc.querySelectorAll("button"));

                if (key === "x") {
                    const purgeBtn = buttons.find(b => b.innerText.includes("PURGE LOGS"));
                    if (purgeBtn) purgeBtn.click();
                } else if (key === "v") {
                    const exportBtn = buttons.find(b => b.innerText.includes("EXPORT TELEMETRY"));
                    if (exportBtn) exportBtn.click();
                }
            });
        })();
        </script>
        """,
        height=0,
    )

    with st.form("math_form", clear_on_submit=True):
        q = st.text_area(
            "INPUT TARGET EQUATION:",
            height=100,
            placeholder="ENTER COORDINATES OR EQUATION (e.g., Solve x² + 5x + 6 = 0)...",
            key=f"q_{st.session_state.k}",
        )
        a, b = st.columns([2, 2])
        solve = a.form_submit_button("LAUNCH FIRING SOLUTION", use_container_width=True)
        level = b.selectbox(
            "STRIKE TIER",
            ["STRIKE", "PRECISION STRIKE", "ORBITAL STRIKE"],
            index=1,
            help="STRIKE = Direct Answer Only | PRECISION STRIKE = Steps + Alt Method | ORBITAL STRIKE = Full Proofs, Full Alt Trajectory & Telemetry",
        )

        if solve:
            if not q.strip():
                st.warning("[!] NO TARGET ACQUIRED. ENTER AN EQUATION FIRST.")
            else:
                with st.spinner(f"REAPER-1 LOCKING TRAJECTORY [{level}]..."):
                    ans = math_generate(q.strip(), level)
                st.session_state.history.insert(
                    0, {"q": q.strip(), "a": ans, "lvl": level, "chat": []}
                )
                st.session_state.k += 1
                st.rerun()

    if not st.session_state.history:
        return

    st.markdown("### // COMBAT LOG (LATEST FIRST)")

    with st.container(height=540, border=True):
        for idx, h in enumerate(st.session_state.history):
            safe_q = format_bold_html(h["q"])
            st.markdown(
                f'<div class="q">[TARGET {idx + 1:02d}] {safe_q}<span class="lvl">{h["lvl"]}</span></div>'
                f'<div class="sol-badge">// FIRING SOLUTION OUTPUT</div>',
                unsafe_allow_html=True,
            )
            st.markdown(normalize_math_markdown(h["a"]))

            for msg in h.get("chat", []):
                safe_u = format_bold_html(msg["u"])
                st.markdown(
                    f'<div class="followup-u">[OPERATOR]: {safe_u}</div>'
                    f'<div class="followup-ai-tag">[REAPER-1]:</div>',
                    unsafe_allow_html=True,
                )
                st.markdown(normalize_math_markdown(msg["ai"]))

            with st.form(f"followup_form_{idx}", clear_on_submit=True):
                fc1, fc2 = st.columns([4, 1])
                follow_q = fc1.text_input(
                    f"Follow-up on Target {idx + 1}",
                    placeholder="Ask follow-up (e.g., Explain step 2, show another method, simplify fraction)...",
                    label_visibility="collapsed",
                )
                ask_btn = fc2.form_submit_button("SEND", use_container_width=True)

                if ask_btn and follow_q.strip():
                    with st.spinner("REAPER-1 PROCESSING FOLLOW-UP..."):
                        reply = followup_generate(h, follow_q.strip())
                    st.session_state.history[idx]["chat"].append(
                        {"u": follow_q.strip(), "ai": reply}
                    )
                    st.rerun()

            st.divider()

if __name__ == "__main__":
    setup_ui()
