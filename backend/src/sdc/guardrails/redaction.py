"""Local redaction helpers.

Sprint 3 (increment 3.7): account numbers must never appear in logs or traces.
This is a first line of defence; Bedrock Guardrails is wired in on top of it.
"""

import re

# Bank/custody account numbers: 8-20 consecutive digits (tune with the data pack).
_ACCOUNT_RE = re.compile(r"\b\d{8,20}\b")
# IBAN: 2 letters, 2 check digits, 11-30 alphanumerics.
_IBAN_RE = re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b")


def mask(value: str, keep_last: int = 4) -> str:
    if len(value) <= keep_last:
        return "*" * len(value)
    return "*" * (len(value) - keep_last) + value[-keep_last:]


def redact(text: str) -> str:
    """Mask anything that looks like an account number or IBAN."""
    text = _IBAN_RE.sub(lambda m: mask(m.group()), text)
    return _ACCOUNT_RE.sub(lambda m: mask(m.group()), text)
