import pytest
from mcp import Client

from sdc.mcp_servers.ssi_lookup.server import mcp as ssi_server
from sdc.mcp_servers.trade_lookup.server import mcp as trade_server

pytestmark = pytest.mark.anyio


async def test_trade_lookup_tool():
    async with Client(trade_server) as client:
        tools = await client.list_tools()
        assert [t.name for t in tools.tools] == ["get_trade"]
        result = await client.call_tool("get_trade", {"trade_id": "T-1001"})
        assert "CP-ALPHA" in result.content[0].text


async def test_ssi_lookup_masks_account_number():
    async with Client(ssi_server) as client:
        result = await client.call_tool(
            "get_ssi", {"counterparty_id": "CP-ALPHA", "currency": "USD"}
        )
        text = result.content[0].text
        assert "000123456789" not in text
        assert "6789" in text
