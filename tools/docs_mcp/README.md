# OpenAMRobot docs MCP server (read-only)

Lets an AI assistant search and read the public OpenAMRobot documentation and get the rc.1 release facts, with the
page URL, source file and commit on every answer. It reads only the files that the docs build publishes
(`docs-index.json`, `llms-full.txt`, and the public roadmap table `assets/roadmap/model/bom_coverage.csv`).

**It cannot:** write anything, call GitHub, use a token, reach the robot or the simulator, or read internal data.
Every tool is marked read-only. It accepts only a page url or source file that is in the index, and the data base is a
local directory or one https URL given when you start it, never a path or URL from the assistant.

## Run

```bash
pip install -r tools/docs_mcp/requirements.txt          # mcp 2.x
mkdocs build                                            # writes site/docs-index.json and site/llms-full.txt
python3 tools/docs_mcp/server.py --base site            # stdio server
python3 tools/docs_mcp/server.py --base https://docs.openamrobot.ai/   # after the index is deployed
```

Claude Code: `claude mcp add openamrobot-docs -- python3 /path/to/tools/docs_mcp/server.py --base /path/to/site`.

## Tools

| Tool | What it returns |
|---|---|
| `search_docs(query, section?, limit?)` | best pages with snippet, section, source file, commit |
| `get_page(ref, max_chars?)` | the text of one page (`ref` = url or source file from the index) |
| `list_pages(section?)`, `list_sections()` | the index |
| `get_release_facts()` | rc.1 tag, pinned commits, supported environment, scope; each with its source page and `verify_in` |
| `get_part_model_coverage(query, limit?)` | BOM lines of the public roadmap table and whether they are drawn in the 3D model (model coverage, not delivery or verification status) |

## Not yet

Part delivery and verification status (the Progress page data is inside the HTML today), the release evidence table, and a
hosted deployment. Hosting is the project lead's decision.

## Tests

`python3 -m pytest tools/docs_mcp/tests`. The protocol test runs when the `mcp` package is installed and is skipped otherwise.
