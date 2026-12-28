from unittest.mock import MagicMock

from sdc.llm import bedrock
from sdc.llm.bedrock import BedrockClient


def test_converse_parses_text_and_usage(monkeypatch):
    fake = MagicMock()
    fake.converse.return_value = {
        "output": {"message": {"content": [{"text": "hello"}]}},
        "usage": {"inputTokens": 10, "outputTokens": 5},
        "metrics": {"latencyMs": 42},
    }
    monkeypatch.setitem(bedrock.PRICE_PER_1K, "test-model", (1.0, 2.0))

    resp = BedrockClient(model_id="test-model", client=fake).converse("hi", system="sys")

    assert resp.text == "hello"
    assert (resp.input_tokens, resp.output_tokens, resp.latency_ms) == (10, 5, 42)
    assert resp.cost_usd == (10 * 1.0 + 5 * 2.0) / 1000
    kwargs = fake.converse.call_args.kwargs
    assert kwargs["system"] == [{"text": "sys"}]
