"""Read-only MCP server for standing settlement instructions (increment 2.7).

SSI data is classified CONFIDENTIAL: the account number is masked in tool output.
Run over stdio: `uv run sdc-mcp-ssi`
"""

from mcp.server.mcpserver import MCPServer

from sdc.guardrails.redaction import mask
from sdc.mock import systems

mcp = MCPServer("ssi_lookup", instructions="Read-only lookups of golden SSI records.")


@mcp.tool()
def get_ssi(counterparty_id: str, currency: str) -> dict:
    """Return our golden SSI for a counterparty and ISO currency (e.g. 'CP-ALPHA', 'USD').

    Fields: counterparty_id, currency, custodian_bic, account_number (masked).
    Returns {"error": "not_found"} if no SSI is on file.
    """
    ssi = systems.get_ssi(counterparty_id, currency)
    if not ssi:
        return {"error": "not_found", "counterparty_id": counterparty_id, "currency": currency}
    data = ssi.model_dump()
    data["account_number"] = mask(data["account_number"])
    return data


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
