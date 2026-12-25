# -*- coding: utf-8 -*-
"""
FAQ content for the GoSocial Digital Marketing Agency Telegram bot.

Edit the text below to match your real prices, hours and offers.
Everything a client sees comes from this file — you don't need to
touch bot.py to update your answers.
"""

BUSINESS_NAME = "GoSocial Digital Marketing Agency"
WEBSITE = "https://gosocialet.com"
PHONE = "0910571062"
FACEBOOK = "https://facebook.com/GoSocialDigitalMarketingAgency"
INSTAGRAM = "https://instagram.com/go_social_digital_marketing"

WELCOME_MESSAGE = (
    f"👋 Welcome to *{BUSINESS_NAME}*!\n\n"
    "I'm your automated assistant — I can answer common questions right away, "
    "24/7. Pick a topic below, or just type your question and I'll do my best "
    "to help. If I can't answer, I'll pass your message straight to our team."
)

# Each entry: button label -> (short callback key, answer text)
MENU = {
    "services": "📱 Our Services",
    "prices": "💰 Pricing",
    "portfolio": "🏆 Our Track Record",
    "contact": "📞 Contact Us",
    "hours": "🕒 Working Hours",
    "human": "🙋 Talk to a Human",
}

ANSWERS = {
    "services": (
        "*Our Services:*\n"
        "• Social Media Management\n"
        "• Facebook & Instagram Ads\n"
        "• Digital Marketing Management\n"
        "• TikTok Boosting\n"
        "• Social Media Boosting\n"
        "• Video Editing\n"
        "• Content Creation\n"
        "• Graphics Design\n\n"
        "Tell me which one you're interested in and I'll share more details, "
        "or tap *Talk to a Human* for a custom plan."
    ),
    "prices": (
        "*Pricing:*\n"
        "Our packages are tailored to each client's goals and budget, so the "
        "exact price depends on scope (ad spend, number of posts, platforms, "
        "etc.). All prices exclude VAT.\n\n"
        "Send me a one-line description of what you need (e.g. \"Instagram + "
        "Facebook ads for a restaurant, 1 month\") and our team will send you "
        "a quote, or tap *Talk to a Human* to speak with us directly."
    ),
    "portfolio": (
        "*Our Track Record:*\n"
        "• 800+ paid ads / boost clients\n"
        "• 50+ social media management clients\n"
        "• 348+ graphic design clients\n\n"
        f"See examples of our work on Instagram: {INSTAGRAM}"
    ),
    "contact": (
        "*Contact Us:*\n"
        f"📞 Phone: {PHONE}\n"
        f"🌐 Website: {WEBSITE}\n"
        f"📘 Facebook: {FACEBOOK}\n"
        f"📸 Instagram: {INSTAGRAM}"
    ),
    "hours": (
        "*Working Hours:*\n"
        "Monday – Saturday, 9:00 AM – 6:00 PM (Addis Ababa time).\n"
        "Messages sent outside these hours will be answered the next working day."
    ),
    "human": (
        "🙋 No problem — I've flagged this chat for our team and someone will "
        "reply here as soon as possible. You can also call us directly at "
        f"{PHONE}."
    ),
}

# Free-text keyword matching: if a client types a question instead of using
# the menu, the bot looks for these keywords and returns the matching answer.
# Add more keywords/synonyms any time to improve matching.
KEYWORD_MAP = {
    "services": ["service", "services", "what do you do", "offer", "social media management",
                 "ads", "advert", "tiktok", "video edit", "graphic", "design", "content"],
    "prices": ["price", "prices", "pricing", "cost", "how much", "fee", "fees", "package", "quote", "budget"],
    "portfolio": ["portfolio", "clients", "work", "examples", "experience", "track record", "results"],
    "contact": ["contact", "phone", "number", "call", "email", "address", "website", "facebook", "instagram"],
    "hours": ["hours", "open", "closed", "time", "schedule", "when are you"],
    "human": ["human", "agent", "person", "manager", "speak to someone", "real person", "representative"],
}

DEFAULT_FALLBACK = (
    "🤔 I'm not 100% sure how to answer that automatically, but I've sent "
    "your message straight to our team and someone will get back to you here "
    "shortly.\n\n"
    f"You can also reach us directly at {PHONE}."
)
