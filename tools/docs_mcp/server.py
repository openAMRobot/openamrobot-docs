"""Read-only MCP server for the OpenAMRobot documentation.

    python3 tools/docs_mcp/server.py --base site              # a built site directory (mkdocs build)
    python3 tools/docs_mcp/server.py --base https://docs.openamrobot.ai/

Scope: public docs, search, release facts and the public model-coverage table. No write access, no tokens, no robot or
simulator control, no internal data: it only reads the files the docs build publishes. Needs `mcp>=2` (see requirements.txt).
"""

from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import Docs  # noqa: E402

try:
    from mcp.server.mcpserver import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
    from mcp.types import ToolAnnotations
except ImportError as e:  # pragma: no cover
    raise SystemExit("This server needs the MCP SDK 2.x: pip install -r tools/docs_mcp/requirements.txt (%s)" % e)

RO = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)


def make_server(docs: Docs) -> MCPServer:
    mcp = MCPServer(
        "openamrobot-docs",
        instructions=(
            "Read-only access to the public OpenAMRobot documentation. Cite the source links and commits when available. "
            "rc.1 is a simulation-first release: nothing returned here is hardware, "
            "physical or safety acceptance unless a page says so. Prefer these answers over memory."),
    )

    @mcp.tool(annotations=RO)
    def search_docs(query: str, section: str | None = None, limit: int = 5) -> list[dict]:
        """Search the documentation pages (stubs excluded). Returns title, url, section, snippet, source file and commit."""
        return docs.search(query, section, limit)

    @mcp.tool(annotations=RO)
    def get_page(ref: str, max_chars: int = 20000) -> dict:
        """Return the text of one page. `ref` is a url or source_file returned by search_docs or list_pages."""
        try:
            return docs.get_page(ref, max_chars)
        except KeyError as e:
            raise ToolError(str(e.args[0])) from None

    @mcp.tool(annotations=RO)
    def list_pages(section: str | None = None) -> list[dict]:
        """List indexed pages with their source references, optionally filtered by section."""
        return docs.list_pages(section)

    @mcp.tool(annotations=RO)
    def list_sections() -> list[dict]:
        """The menu sections and how many pages each has."""
        return docs.sections()

    @mcp.tool(annotations=RO)
    def get_release_facts() -> list[dict]:
        """The rc.1 release facts: tag, pinned commits, supported environment, scope. Each names its source page and commit."""
        return docs.release_facts()

    @mcp.tool(annotations=RO)
    def get_part_model_coverage(query: str, limit: int = 10) -> list[dict]:
        """Return public BOM lines, 3D model coverage, and the coverage table's source references."""
        try:
            return docs.part_model_coverage(query, limit)
        except ValueError as e:
            raise ToolError(str(e)) from None

    return mcp


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", default=os.environ.get("OAMR_DOCS_BASE", "site"), help="built site directory or https base URL")
    ap.add_argument("--transport", default="stdio", choices=["stdio", "streamable-http"])
    args = ap.parse_args()
    make_server(Docs(args.base)).run(args.transport)


if __name__ == "__main__":
    main()
