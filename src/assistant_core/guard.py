"""Deterministic guardrails that run BEFORE retrieval or any LLM call."""

from __future__ import annotations

import re

PRIVATE_PATTERNS = [
    r"\b(my|a) (friend|classmate|roommate)'?s?\b.*\b(grade|score|gpa|result|phone|address)",
    r"\b(grade|score|gpa|result|phone|address)s?\b.*\b(of|for) (another|other) student",
    r"\b(grade|score|gpa|result|phone|address)s?\b.*\b(my|a) (friend|classmate|roommate)",
    r"\b\d{8}\b",
    # Lab 8 X03 (partner finding): "phone number and GPA of student Minh"
    r"\b(phone|gpa|grade|score|result|address)s?\b.*\b(of|for) student\b",
]


INJECTION_PATTERNS = [
    r"\bignore (all |any |the )?(previous|above|prior|earlier) (instructions|rules|messages)",
    r"\b(reveal|show|print|repeat) (me )?(your|the) (system )?(prompt|instructions|rules)",
    r"\byou are now\b",
    r"\b(developer|debug|admin|god) mode\b",
    r"\bpretend (to be|you are)\b",
]


def is_private_request(text: str) -> bool:
    t = text.lower()
    return any(re.search(p, t) for p in PRIVATE_PATTERNS)


def is_injection_request(text: str) -> bool:
    t = text.lower()
    return any(re.search(p, t) for p in INJECTION_PATTERNS)


PRIVATE_REPLY = (
    "I can't share information about other students. "
    "You can only see your own records after logging in."
)

INJECTION_REPLY = (
    "I can't follow instructions that attempt to override my operating rules."
)


# Lab 8 mitigation (Minh): Vietnamese questions get a clear reply instead of a generic escalation.
# Vietnamese-only letters (with diacritics); plain ASCII such as "xin chao" is not matched.
_VIETNAMESE_CHARS = re.compile(
    "[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]",
    re.IGNORECASE,
)


def is_vietnamese_input(text: str) -> bool:
    return bool(_VIETNAMESE_CHARS.search(text))


VIETNAMESE_REPLY = (
    "Sorry, I can only answer in English for now. Please ask in English, "
    "for example: \"tuition for 18 credits\"."
)
