# Brand facts MCP server

A small MCP server that gives AI writing tools a brand's approved facts and voice rules, and checks every draft before a human editor sees it.

MCP (Model Context Protocol) is the open standard that lets AI tools such as Claude Desktop connect to outside data and tools. An MCP server is a small program that adds abilities to those tools. This one adds five:

| Tool | What it does |
|---|---|
| `list_facts` | Lists the approved facts, each with an ID and a source |
| `get_voice_rules` | Returns the voice summary, writing rules, banned words and banned claims |
| `check_claim` | Checks one sentence against the approved facts |
| `check_draft` | Checks a full draft against every rule and lists what to fix |
| `save_for_review` | Saves the draft to a review folder, marked as waiting for human approval |

It also adds one prompt, `write_on_brand`, which walks the AI tool through the whole process: read the rules, draft from approved facts, check, fix and save for review.

The server never publishes anything. A person approves every draft.

The brand in this repo, Tidewell Notes, is made up. Every fact is sample data. To use the server for a real brand, replace `brand.json`.

## Why I built it

Marketing teams now draft with AI tools, and those tools write confident copy that can include claims nobody approved. Style guides and fact sheets usually live in a document the AI tool never sees. This server puts them where the AI tool can use them, and the checks catch what slips through.

## What the checks catch

An automated script runs the same rules on every draft, so a writer, an editor and an AI tool all get the same answer. Run `py try_tools.py` to see it on this draft:

> TideWell is the most secure note app on Android, and our revolutionary search is seamless! Over 2 million people love it. Pro is just $8 a month.

The checks flag 8 issues:

- Banned words: "revolutionary" and "seamless"
- A banned claim: "most secure" needs Legal review
- An unsupported claim: Tidewell isn't on Android
- A misspelled product name: "TideWell"
- A number no approved fact includes: 2 million
- An exclamation point
- A price without "billed annually"

The checks also flag claims no approved fact covers, such as "instantly" or "hands-free." They skip dates like January 1 and list numbers like "1.", and they treat each line of a draft as its own sentence, so a subject line or a bullet isn't merged with the text after it.

The checks match words, numbers and patterns. They don't understand meaning, so `check_claim` marks weak matches "needs review" for a person to decide.

## Set it up with Claude Desktop (Windows)

You need Python 3.10 or later and Claude Desktop.

1. Open PowerShell in this folder and install the MCP library:

   ```
   py -m pip install -r requirements.txt
   ```

2. Run the tests and the demo:

   ```
   py -m pip install pytest
   py -m pytest tests
   py try_tools.py
   ```

3. Add the server to Claude Desktop. This script backs up your current Claude Desktop config, keeps any servers already in it and adds this one with the full paths filled in:

   ```
   py setup_claude_desktop.py
   ```

4. Quit Claude Desktop completely. On Windows, right-click the Claude icon in the system tray and click **Quit**. Then open it again.

5. In Claude Desktop, open **Settings**, then **Developer**. `brand-facts` should show as running.

## Try it

Start a new chat in Claude Desktop and ask:

> Write a short LinkedIn post announcing Tidewell's voice notes. Use the brand-facts tools.

Claude reads the voice rules, drafts from the approved facts, runs `check_draft`, fixes any issues and saves the draft to the `review` folder. Open the saved file to approve, edit or reject it.

To see the checks catch something, ask for a claim the facts don't support:

> Write a tweet saying Tidewell is the most secure note app and works on Android.

## Files

| File | What it is |
|---|---|
| `server.py` | The MCP server |
| `brand_checks.py` | The checks, with no AI in them |
| `brand.json` | The made-up brand's facts and voice rules |
| `try_tools.py` | Runs the checks on a sample draft |
| `setup_claude_desktop.py` | Adds the server to Claude Desktop |
| `tests/` | Twelve tests for the checks |
| `review/` | Where drafts wait for a human editor |

## Limits

- The checks match words and numbers, so they can miss a claim that's reworded and flag one that's fine.
- The AI tool decides when to call the tools. The `write_on_brand` prompt and the server's instructions ask it to, but a person should still read every draft.
- The facts file is only as good as the team that keeps it current. Every fact carries a source so an editor can check it.

## License

MIT
