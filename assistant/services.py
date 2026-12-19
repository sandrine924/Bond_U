import re
from .models import BotRule, ChatMessage

REFUSAL_TEXT = (
    "I’m not sure. For your situation please contact your sector civil registrar, "
    "Abunzi, or a legal aid clinic."
)

SAFEGUARD_TEXT = (
    "If you are in danger or someone is hurting you, contact the nearest police station "
    "or a support service immediately. This service cannot provide emergency help."
)

DISCLAIMER = "Education only – not legal advice. Confirm details with a legal professional."

# Keywords that trigger safeguarding before anything else.
SAFEGUARD_PATTERNS = re.compile(
    r"(violence|violent|beat|beats|beating|threat|threaten|danger|dangerous|"
    r"hurt me|hurts me|hit me|abuse|abusive|kill|suicide)",
    re.IGNORECASE,
)


def _rule_match(text):
    """Return the first active BotRule whose pattern matches text, or None."""
    for rule in BotRule.objects.filter(active=True):
        try:
            if re.search(rule.pattern, text, flags=re.IGNORECASE):
                return rule
        except re.error:
            # A malformed regex in admin must not crash chat.
            continue
    return None


def answer(user, text):
    """
    Process one user question:
      1. store the user message
      2. choose reply (safeguard / rule / refusal)
      3. store the bot message with citation
    Returns the stored bot ChatMessage.
    """
    text = (text or "").strip()
    if not text:
        return None

    ChatMessage.objects.create(user=user, role=ChatMessage.ROLE_USER, text=text)

    if SAFEGUARD_PATTERNS.search(text):
        bot = ChatMessage.objects.create(
            user=user,
            role=ChatMessage.ROLE_BOT,
            text=SAFEGUARD_TEXT,
            citation="Safeguarding notice",
        )
        return bot

    rule = _rule_match(text)
    if rule:
        bot = ChatMessage.objects.create(
            user=user,
            role=ChatMessage.ROLE_BOT,
            text=rule.answer,
            citation=rule.citation,
        )
        return bot

    bot = ChatMessage.objects.create(
        user=user,
        role=ChatMessage.ROLE_BOT,
        text=REFUSAL_TEXT,
        citation="",
    )
    return bot