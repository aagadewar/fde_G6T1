import logging

from sdc.guardrails.redaction import mask, redact
from sdc.observability.logging import get_logger


def test_mask_keeps_last_four():
    assert mask("000123456789") == "********6789"


def test_redact_account_numbers_and_iban():
    text = "acct 000123456789 iban GB29NWBK60161331926819 trade T-1001"
    out = redact(text)
    assert "000123456789" not in out
    assert "GB29NWBK60161331926819" not in out
    assert "T-1001" in out


def test_logger_never_emits_account_number(caplog):
    log = get_logger("sdc.test")
    with caplog.at_level(logging.INFO, logger="sdc.test"):
        log.info("settle to %s", "000987654321")
    assert "000987654321" not in caplog.text
    assert "4321" in caplog.text
