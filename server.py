"""Brand facts MCP server.

Gives AI tools such as Claude Desktop a brand's approved facts and voice rules,
plus tools that check a draft and save it for a human editor. The server never
publishes anything.

Run it from an MCP client. To test the tools without one, run: py try_tools.py
"""

from mcp.server.mcpserver import MCPServer

import brand_checks as bc

BRAND = bc.load_brand()

server = MCPServer(
    name="brand-facts",
    instructions=(
        f"Approved facts and voice rules for {BRAND['brand']}. Before writing about the brand, "
        "call get_voice_rules and list_facts. Use only approved facts. Run check_draft and fix "
        "every issue, then call save_for_review. Never present a draft as approved."
    ),
)


@server.tool()
def list_facts(topic: str = "") -> list[dict]:
    """List the brand's approved facts, each with an ID and a source. Optionally filter by topic,
    such as company, platforms, features, security, pricing, customers or launch."""
    return bc.list_facts(BRAND, topic)


@server.tool()
def get_voice_rules() -> dict:
    """Get the brand's voice summary, writing rules, banned words, banned claims and things the
    product doesn't do."""
    return BRAND["voice"]


@server.tool()
def check_claim(claim: str) -> dict:
    """Check one sentence against the approved facts. Returns supported, not supported,
    needs review or not found, with the closest fact."""
    return bc.check_claim(BRAND, claim)


@server.tool()
def check_draft(text: str) -> dict:
    """Check a full draft against every voice and fact rule. Returns each issue with a fix."""
    return bc.check_draft(BRAND, text)


@server.tool()
def save_for_review(text: str, channel: str, notes: str = "") -> dict:
    """Save a finished draft to the review folder for a human editor to approve. Include notes
    on any claim you weren't sure about."""
    return bc.save_for_review(text, channel, notes)


@server.prompt()
def write_on_brand(channel: str, topic: str) -> str:
    """Draft brand content the checked way."""
    return (
        f"Write a {channel} piece about {topic} for {BRAND['brand']}. First call get_voice_rules and "
        "list_facts. Use only approved facts, and note each fact ID you use. Then call check_draft, "
        "fix every issue and run it again until it passes. Check any claim you're unsure of with "
        "check_claim. Finally call save_for_review with your notes, and show me the draft and the "
        "file path. Don't call the draft approved. A human editor decides that."
    )


if __name__ == "__main__":
    server.run()
