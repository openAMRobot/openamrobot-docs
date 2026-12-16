# OpenAMRobot docs MCP server (read-only)

Lets an AI assistant search and read the public OpenAMRobot documentation and retrieve the rc.1 release facts and
the roadmap model coverage. It reads only the files that the docs build publishes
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
| `search_docs(query, section?, limit?)` | matching pages with snippets, sections, and source references |
| `get_page(ref, max_chars?)` | page text and source references. Use a URL or source file from the index for `ref`. |
| `list_pages(section?)` | indexed pages with source references |
| `list_sections()` | section names and page counts |
| `get_release_facts()` | rc.1 tag, pins, supported environment, and scope, with source paths, verification links, and the build commit |
| `get_part_model_coverage(query, limit?)` | public BOM rows, 3D model coverage, and source references for the coverage CSV |

Page and coverage references include the public URL, repository source file, source commit, and build commit. A shallow build
reports an unavailable file revision as `null`. The index records a digest for the public coverage CSV so the server can check
its build attribution. Coverage rows from older indexes without a digest carry `null` revisions. Coverage describes whether
a part is drawn in the model.

## Not yet

Part delivery and verification status (the Progress page data is inside the HTML today), the release evidence table, and a
hosted deployment. Hosting is the project lead's decision.

## Tests

Run `python3 -m unittest discover -s tools/docs_mcp/tests -v` after installing the requirements. The Documentation workflow
installs the MCP SDK and runs the tool and protocol tests.
