# GROQ8.py: REAPER-1 Tactical Inference Engine
import os
from openai import OpenAI

try:
    import config
except ImportError:
    config = None

GROQ_URL = "https://" + "api.groq.com/openai/v1"
DEFAULT_MODELS = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]
MODELS = getattr(config, "GROQ_MODELS", None) or DEFAULT_MODELS

def format_user_error(err: Exception) -> str:
    err_str = str(err).lower()
    err_type = type(err).__name__

    if "401" in err_str or "invalid_api_key" in err_str or "authentication" in err_str:
        user_fix = "System credentials are offline or unauthorized. Please contact the Admin to update the API access key."
        admin_note = "ADMIN ACTION: Verify GROQ_API_KEY in .env / Streamlit Secrets."
    elif "429" in err_str or "rate" in err_str or "limit" in err_str:
        user_fix = "High traffic detected (request limit reached). Wait 60 seconds and launch your equation again. If this persists, contact the Admin."
        admin_note = "ADMIN ACTION: Free-tier RPM/TPM quota temporarily saturated."
    elif "405" in err_str or "404" in err_str or "not found" in err_str:
        user_fix = "Targeting server endpoint mismatch. Please contact the Admin to check the server configuration."
        admin_note = "ADMIN ACTION: Check GROQ_URL endpoint or model ID availability in GROQ8.py."
    elif "timeout" in err_str or "connection" in err_str or "network" in err_str:
        user_fix = "Connection to the solver core timed out. Check your internet connection and try again, or switch to a lower Strike Tier."
        admin_note = "ADMIN ACTION: Network/API latency or upstream Groq timeout."
    elif "empty" in err_str:
        user_fix = "The solver returned an empty payload (the equation may be too complex for the current tier). Try simplifying the input or switching Strike Tiers."
        admin_note = "ADMIN ACTION: Reasoning tokens may have exhausted max_tokens before final output."
    else:
        user_fix = "An unexpected targeting interruption occurred. Try refreshing the page or simplifying your equation. If it continues, contact the Admin."
        admin_note = f"ADMIN ACTION: Inspect {err_type} in GROQ8.py."

    return (
        "[!] REAPER-1 TARGETING SYSTEM INTERRUPTED\n\n"
        f"WHAT TO DO: {user_fix}\n\n"
        f"TECHNICAL DIAGNOSTICS:\n"
        f"- {admin_note}\n"
        f"- Error Code: {err_type} ({err})"
    )

def generate_response(
    prompt: str,
    temperature: float = 0.3,
    max_tokens: int = 512,
    reasoning_effort: str = "low",
) -> str:
    key = getattr(config, "GROQ_API_KEY", None) or os.getenv("GROQ_API_KEY")
    if not key or key == "YOUR_GROQ_API_KEY":
        return (
            "[!] REAPER-1 TARGETING SYSTEM INTERRUPTED\n\n"
            "WHAT TO DO: System credentials have not been configured yet. Please contact the Admin to activate the solver.\n\n"
            "TECHNICAL DIAGNOSTICS:\n"
            "- ADMIN ACTION: Add a valid GROQ_API_KEY to .env or Streamlit Secrets."
        )

    c = OpenAI(api_key=key, base_url=GROQ_URL)

    last_err = None
    for m in MODELS:
        try:
            is_reasoning = "gpt-oss" in m
            extra = {"reasoning_effort": reasoning_effort} if is_reasoning else {}
            effective_tokens = int(max_tokens * 1.5) if is_reasoning else max_tokens

            r = c.chat.completions.create(
                model=m,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=effective_tokens,
                **extra,
            )
            text = r.choices[0].message.content
            if text and text.strip():
                return text
            last_err = Exception(f"{m} returned an empty response")
        except Exception as e:
            last_err = e

    return format_user_error(last_err)