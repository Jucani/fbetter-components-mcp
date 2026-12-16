<!-- mcp-name: tech.fbetter/fbetter-components-mcp -->

# Fbetter Components

[Agent installation guide](https://github.com/Jucani/fbetter-components-mcp/blob/main/INSTALL.md) · [AI 客户端安装指南](https://github.com/Jucani/fbetter-components-mcp/blob/main/INSTALL.zh-CN.md)

Connect a local MCP host to [Fbetter](https://www.fbetter.tech) over Streamable HTTP. Both packages forward the host’s MCP session to the same service. Choose one connection per client.

## Direct connection

In a client that supports remote MCP, select **Streamable HTTP** and enter `https://www.fbetter.tech/mcp`. No local package is required. See [VS Code remote settings](https://github.com/Jucani/fbetter-components-mcp/blob/main/examples/remote.json).

## Local stdio connectors

These versioned commands apply once the corresponding package is published. To run from source before release, see the project repository.

| Runtime | MCP host command | Example |
| --- | --- | --- |
| Node.js 20+ | `npx -y fbetter-components-mcp@1.1.1` | [Claude Desktop](https://github.com/Jucani/fbetter-components-mcp/blob/main/examples/claude-desktop.json), [Cursor](https://github.com/Jucani/fbetter-components-mcp/blob/main/examples/cursor.json), [VS Code](https://github.com/Jucani/fbetter-components-mcp/blob/main/examples/vscode.json) |
| Python 3.10+ and uv | `uvx fbetter-components-mcp==1.1.1` | [uvx](https://github.com/Jucani/fbetter-components-mcp/blob/main/examples/uvx.json) |

For a persistent Python installation, run `python -m pip install fbetter-components-mcp==1.1.1` in a virtual environment. For Node.js, use `npm install -g fbetter-components-mcp@1.1.1`. Both install a command named `fbetter-components-mcp`. Use separate environments or an absolute path if both are installed.

The command waits for MCP messages on stdin. Configure it in your host, restart the host and inspect the tool list. An idle terminal is expected. Protocol messages go to stdout and diagnostics go to stderr.

## Try it

Ask your agent to “Search for 60 V BMS MOSFETs and retrieve a datasheet for the first matching model if available.”

| Current tool | Purpose |
| --- | --- |
| `search_parts` | Search the curated BMS selection table |
| `get_datasheet` | Look up a PDF by exact model and read the associated MCP resource |
| `site_profile` | Find company and inquiry contact information |

The remote server supplies the live schemas, including Chinese parameter names. Check `tools/list` before calling tools. Website catalog coverage may differ. Live pricing, inventory, BOM automation and order placement are not advertised by this release.

## Data and networking

An internet connection is required. Requests, arguments and protocol metadata go to Fbetter. Review [privacy](https://github.com/Jucani/fbetter-components-mcp/blob/main/PRIVACY.md) before sharing data. Both connectors use the fixed endpoint `https://www.fbetter.tech/mcp`. No account key is required for public tools.
