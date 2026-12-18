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
| Node.js 20+ | `npx -y fbetter-components-mcp@2.0.0` | [Claude Desktop](https://github.com/Jucani/fbetter-components-mcp/blob/main/examples/claude-desktop.json), [Cursor](https://github.com/Jucani/fbetter-components-mcp/blob/main/examples/cursor.json), [VS Code](https://github.com/Jucani/fbetter-components-mcp/blob/main/examples/vscode.json) |
| Python 3.10+ and uv | `uvx fbetter-components-mcp==2.0.0` | [uvx](https://github.com/Jucani/fbetter-components-mcp/blob/main/examples/uvx.json) |

For a persistent Python installation, run `python -m pip install fbetter-components-mcp==2.0.0` in a virtual environment. For Node.js, use `npm install -g fbetter-components-mcp@2.0.0`. Both install a command named `fbetter-components-mcp`. Use separate environments or an absolute path if both are installed.

The command waits for MCP messages on stdin. Configure it in your host, restart the host and inspect the tool list. An idle terminal is expected. Protocol messages go to stdout and diagnostics go to stderr.

## 10 public tools

Try “Use Fbetter to find 100 nF capacitors in a 0603 package rated for at least 50 V and compare matching parts.”

| Tool | Purpose |
| --- | --- |
| `search_components` | Search by part number, brand, package or technical parameters |
| `get_component_details` | Read raw and structured specifications |
| `get_component_datasheet` | Check for a datasheet and retrieve its link when available |
| `compare_components` | Compare specifications for 2–10 parts |
| `find_alternatives` | Find candidates for engineering review |
| `check_availability` | Check available stock, prices and lead times when known |
| `analyze_bom` | Parse CSV, TSV or JSON and consolidate quantities |
| `source_bom` | Match BOM lines and retain unmatched parts |
| `optimize_bom` | Prioritize lines for review and calculate totals when data is complete |
| `request_quote` | Submit a request for quotation after explicit approval |

Read tools/list for current input schemas. Unknown availability does not mean zero stock. Keep BOM IDs private. They expire after 24 hours. Review items and contact details with the user before setting confirmed=true to submit an RFQ.

## Data and networking

An internet connection is required. Requests, arguments and protocol metadata go to Fbetter. Review [privacy](https://github.com/Jucani/fbetter-components-mcp/blob/main/PRIVACY.md) before sharing data. Both connectors use the fixed endpoint `https://www.fbetter.tech/mcp`. No account key is required for public tools.
