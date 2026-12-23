"""Follow-up email drafts: an LLM call when LLM_API_KEY is set, a template otherwise.

The key is read only here, on the server. It never reaches the browser.
"""
import logging
import os
from typing import Optional

from app.models import Application

logger = logging.getLogger(__name__)

LLM_MODEL = "gemini-3.5-flash-lite"  # Google Gemini API model id; fast enough for the timeout
LLM_TIMEOUT_MS = 20_000  # google-genai timeouts are in milliseconds


def format_date(d) -> str:
    """2026-11-10 -> '10 Nov 2026'."""
    return d.strftime("%d %b %Y")


def template_draft(app: Application, tone: str) -> str:
    company = app.company.name
    if tone == "friendly":
        greeting, closing = f"Hi team at {company},", "Thanks a lot,"
    else:
        greeting, closing = f"Dear Hiring Team at {company},", "Yours sincerely,"
    return (
        f"{greeting}\n\n"
        f"I applied for the {app.role} role on {format_date(app.applied_on)}. "
        f"I am still very interested in the position and wanted to follow up. "
        f"Could you please share an update on the status of my application?\n\n"
        f"{closing}\n"
        f"[Your name]"
    )


def llm_draft(app: Application, tone: str, api_key: str) -> Optional[str]:
    """Ask Gemini for a draft. Returns None on any failure so the caller can fall back."""
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=LLM_TIMEOUT_MS),
        )
        prompt = (
            "Write a short follow-up email from a fresher to a company about a job application.\n"
            f"Company: {app.company.name}\n"
            f"Role: {app.role}\n"
            f"Applied on: {format_date(app.applied_on)}\n"
            f"Tone: {tone}\n\n"
            "Ask politely for a status update. Keep it under 120 words. "
            "Sign off with the placeholder [Your name]. "
            "Return only the email body, with no subject line and no commentary."
        )
        response = client.models.generate_content(model=LLM_MODEL, contents=prompt)
        text = (response.text or "").strip()
        return text or None
    except Exception as exc:  # never let the provider cause a 500
        # Log only the error type: messages or tracebacks could carry request details.
        logger.warning("LLM follow-up draft failed (%s); using template", type(exc).__name__)
        return None


def follow_up_draft(app: Application, tone: str) -> tuple:
    """Returns (source, draft)."""
    api_key = os.getenv("LLM_API_KEY")
    if api_key:
        draft = llm_draft(app, tone, api_key)
        if draft:
            return "llm", draft
    return "template", template_draft(app, tone)
