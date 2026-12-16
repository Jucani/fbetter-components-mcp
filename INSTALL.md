# AI agent installation guide

[中文](INSTALL.zh-CN.md)

Prefer Streamable HTTP. Choose one method per client. Merge the server entry into existing configuration to preserve other services.

**Fbetter Components** · `https://www.fbetter.tech/mcp`

Public tools require no API key. Requests go to Fbetter. Do not send unauthorized sensitive data.

## Codex CLI

Run the first command to register the server and the second to inspect it. Start a new Codex session and use /mcp to check tools.

```sh
codex mcp add fbetter-components --url https://www.fbetter.tech/mcp
codex mcp get fbetter-components
```

## Claude Code

Run this in the project directory. Open Claude Code, enter /mcp and check the status of fbetter-components.

```sh
claude mcp add --transport http fbetter-components https://www.fbetter.tech/mcp
```

## Cursor

Save this in .cursor/mcp.json for one project or ~/.cursor/mcp.json for your account. Enable the server in Cursor Settings → Tools & MCP.

```json
{
  "mcpServers": {
    "fbetter-components": {
      "url": "https://www.fbetter.tech/mcp"
    }
  }
}
```

## VS Code + GitHub Copilot

Save this as .vscode/mcp.json in your workspace. Run MCP: List Servers in the Command Palette, select the server and start it. Review the trust prompt and enable its tools in Agent mode.

```json
{
  "servers": {
    "fbetter-components": {
      "type": "http",
      "url": "https://www.fbetter.tech/mcp"
    }
  }
}
```

## Gemini CLI

Register the HTTP server and list configured servers. Enter /mcp in a Gemini CLI session to inspect its tools.

```sh
gemini mcp add --transport http fbetter-components https://www.fbetter.tech/mcp
gemini mcp list
```

## ChatGPT

In ChatGPT on the web, go to Settings → Apps → Advanced settings and enable Developer mode if available. Choose Create app, enter the name and server URL and select no authentication. Review permissions, create the app and select it from a new chat’s tools menu. Availability depends on your plan and workspace policy.

## Claude Desktop / Claude.ai

In Settings → Connectors, choose Add custom connector. Enter the name and remote URL, save, connect and enable the tools in chat. If the option is unavailable, Claude Desktop can use the stdio setup below.

## Cherry Studio

Open Settings → MCP Servers, add a Streamable HTTP server and enter the name and URL. Save, enable it and select it in the chat MCP menu.

## Cline

Open MCP Servers → Remote Servers, enter the name and URL and select Streamable HTTP if prompted. Connect and expand the server to inspect its tools.

## Windsurf

Open MCP settings in Cascade, view the raw configuration and merge this into mcp_config.json. Save, refresh the MCP list and enable the server.

```json
{
  "mcpServers": {
    "fbetter-components": {
      "serverUrl": "https://www.fbetter.tech/mcp"
    }
  }
}
```

## Claude Desktop · stdio

Use this only when remote access is unavailable. Open Settings → Developer → Edit Config in Claude Desktop. Once the packages are published, merge one of the following configurations into claude_desktop_config.json and fully restart the app.

## npm · stdio

Requires Node.js 20 or later.

```json
{
  "mcpServers": {
    "fbetter-components": {
      "command": "npx",
      "args": [
        "-y",
        "fbetter-components-mcp@1.1.1"
      ]
    }
  }
}
```

## PyPI · stdio

Requires uv and Python 3.10 or later.

```json
{
  "mcpServers": {
    "fbetter-components": {
      "command": "uvx",
      "args": [
        "fbetter-components-mcp==1.1.1"
      ]
    }
  }
}
```

## GitHub · stdio

Before package publication, use Node.js 20+ to run these commands. In the npm configuration above, set command to node and args to an array containing only the absolute path to dist/index.js, e.g. ["/path/to/fbetter-components-mcp/npm/dist/index.js"].

```sh
git clone https://github.com/Jucani/fbetter-components-mcp.git
cd fbetter-components-mcp/npm
npm ci
npm run build
node -p "require('path').resolve('dist/index.js')"
```

## Verify and troubleshoot

Open a new chat. Look for `search_parts`, `get_datasheet` and `site_profile`. Ask “Use Fbetter to search for 60 V MOSFETs and list candidates.” Check the tool log for a real `search_parts` call.

- A direct browser visit may return HTTP 405. Use the MCP client connection test.
- If npx, uvx or node is missing, specify its absolute executable path and restart the host.
- If the package version is unavailable, use remote HTTP or build from GitHub. Contact the administrator if MCP is disabled by workspace policy.
