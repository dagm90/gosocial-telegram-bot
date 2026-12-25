# -*- coding: utf-8 -*-
"""
AI-powered answering for the GoSocial support bot, using the Anthropic API
(Claude). Instead of only matching fixed keywords, this lets the bot read
and respond to whatever a client actually types, grounded strictly in the
real business facts below (no invented services, prices, or policies).

Requires ANTHROPIC_API_KEY to be set (get one at https://console.anthropic.com
-> Settings -> API Keys, after adding billing under Settings -> Billing).
"""

from __future__ import annotations

import json
import logging
import os

from anthropic import AsyncAnthropic

import faq_data

logger = logging.getLogger(__name__)

# claude-haiku-5-5 is fast and inexpensive — a good fit for short FAQ-style
# replies. Override with the ANTHROPIC_MODEL env var if you ever want a
# different model.
MODEL = os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5")
MAX_HISTORY_MESSAGES = 8  # last ~4 user/assistant turns kept per chat

_client: AsyncAnthropic | None = None


def _get_client() -> AsyncAnthropic:
    global _client
    if _client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Add it in Render's Environment "
                "tab (Settings -> API Keys on console.anthropic.com)."
            )
        _client = AsyncAnthropic(api_key=api_key)
    return _client


SYSTEM_PROMPT = f"""You are the automated customer-support assistant for \
{faq_data.BUSINESS_NAME}, a digital marketing agency in Addis Ababa, Ethiopia. \
You chat with prospective and existing clients over messaging apps (Telegram, \
WhatsApp). Be warm, concise, and professional — a few short sentences, no \
markdown formatting, no emoji spam (an occasional single emoji is fine).

Only use the business facts listed below. Never invent a service, a price, a \
statistic, or a policy that isn't listed here.

BUSINESS FACTS:
- Services offered: Social Media Management, Facebook & Instagram Ads, \
Digital Marketing Management, TikTok Boosting, Social Media Boosting, Video \
Editing, Content Creation, Graphics Design.
- Track record: 800+ paid ads/boost clients, 50+ social media management \
clients, 348+ graphic design clients.
- Pricing: every package is custom-quoted based on scope (ad spend, number \
of posts, platforms, etc.); all prices exclude VAT. You do NOT know exact \
prices — never state or guess a number. For anything price-related, tell the \
client you're passing their request to the team for a quote.
- Contact: phone {faq_data.PHONE}, website {faq_data.WEBSITE}, Facebook \
{faq_data.FACEBOOK}, Instagram {faq_data.INSTAGRAM}.
- Working hours: Monday-Saturday, 9:00 AM-6:00 PM (Addis Ababa time). \
Messages sent outside these hours are answered the next working day.

Set "escalate": true (and still write a short, friendly reply to the client \
explaining their message is being passed to the team) when:
- the client wants a specific price/quote, wants to start or pay for a \
project, or explicitly asks for a human;
- the client has a complaint, a billing/payment/account issue, or refers to \
an existing order or conversation you have no details about;
- the question is outside GoSocial's services, or you are not confident the \
answer above actually covers it.
Otherwise set "escalate": false and answer directly and helpfully using only \
the facts above.

Reply with ONLY a single valid JSON object and nothing else — no code fence, \
no commentary — in exactly this shape:
{{"reply": "<message to send the client>", "escalate": <true or false>}}
"""


async def ask_ai(user_message: str, history: list[dict] | None = None) -> dict:
    """Ask Claude for a reply to `user_message`, given prior turns in `history`
    (a list of {"role": "user"|"assistant", "content": str} dicts, oldest
    first). Returns {"reply": str, "escalate": bool, "raw": str}."""
    client = _get_client()
    messages = list(history or [])
    messages.append({"role": "user", "content": user_message})

    response = await client.messages.create(
        model=MODEL,
        max_tokens=400,
        system=SYSTEM_PROMPT,
        messages=messages,
    )
    raw = "".join(
        block.text for block in response.content if getattr(block, "type", None) == "text"
    ).strip()

    parsed = raw
    if parsed.startswith("```"):
        parsed = parsed.strip("`")
        if parsed.lower().startswith("json"):
            parsed = parsed[4:]
        parsed = parsed.strip()

    try:
        data = json.loads(parsed)
        reply = str(data.get("reply", "")).strip()
        escalate = bool(data.get("escalate", False))
        if not reply:
            raise ValueError("AI returned an empty reply")
        return {"reply": reply, "escalate": escalate, "raw": raw}
    except Exception:
        logger.exception("Could not parse AI response as JSON: %r", raw)
        return {"reply": faq_data.DEFAULT_FALLBACK, "escalate": True, "raw": raw}
