"""Read-only MCP server for trade capture lookups (increment 2.7).

Run over stdio: `uv run sdc-mcp-trade`
"""

from mcp.server.mcpserver import MCPServer

from sdc.mock import systems

mcp = MCPServer("trade_lookup", instructions="Read-only lookups against booked trades.")


@mcp.tool()
def get_trade(trade_id: str) -> dict:
    """Return the booked trade for a trade id (e.g. 'T-1001').

    Fields: trade_id, counterparty_id, isin, side, quantity, price, currency,
    trade_date, settlement_date. Returns {"error": "not_found"} if unknown.
    """
    trade = systems.get_trade(trade_id)
    return trade.model_dump(mode="json") if trade else {"error": "not_found", "trade_id": trade_id}


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
