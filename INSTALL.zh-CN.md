# AI Agent 安装与接入指南

[English](INSTALL.md)

支持 Streamable HTTP 时优先直连。每个客户端只配置一种方式。已有配置请合并服务器条目，保留其他服务。

**Fbetter Components** · `https://www.fbetter.tech/mcp`

公开工具无需密钥。请求内容会发往福伯特，请勿提交未经授权的敏感数据。

## Codex CLI

在终端执行第一条命令注册服务，第二条命令检查配置。重新打开 Codex 会话，用 /mcp 查看工具。

```sh
codex mcp add fbetter-components --url https://www.fbetter.tech/mcp
codex mcp get fbetter-components
```

## Claude Code

在项目目录执行命令。进入 Claude Code 后输入 /mcp，检查 fbetter-components 的连接状态。

```sh
claude mcp add --transport http fbetter-components https://www.fbetter.tech/mcp
```

## Cursor

将配置写入项目的 .cursor/mcp.json，或写入用户目录的 ~/.cursor/mcp.json。打开 Cursor 设置中的 Tools & MCP，启用服务。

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

在工作区创建 .vscode/mcp.json。保存后运行命令面板中的 MCP: List Servers，选择服务并启动。核对地址后确认信任，在 Agent 模式中选用工具。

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

在终端添加 HTTP 服务，然后列出已配置的服务。打开 Gemini CLI 后输入 /mcp 查看工具。

```sh
gemini mcp add --transport http fbetter-components https://www.fbetter.tech/mcp
gemini mcp list
```

## ChatGPT

在支持自定义 MCP 的 ChatGPT 网页版中，打开设置 → 应用 → 高级设置，启用开发者模式。选择创建应用，填写名称和服务地址，认证选无。核对权限后创建，在新对话中从工具菜单添加该应用。入口受账户方案及工作区策略限制。

## Claude Desktop / Claude.ai

在设置 → Connectors 中选择 Add custom connector，填写名称和远程地址。保存并连接，在对话中启用工具。若账户未开放此入口，桌面版可使用下方 stdio 配置。

## Cherry Studio

在设置 → MCP 服务器中添加服务，类型选 Streamable HTTP。填写名称和服务地址，保存并启用。在聊天窗口的 MCP 菜单中选中该服务。

## Cline

打开 MCP Servers → Remote Servers，添加名称和服务地址。选择 Streamable HTTP（若提供传输方式选项），连接后展开服务器检查工具列表。

## Windsurf

打开 Cascade 的 MCP 设置，选择查看原始配置，将下方内容合并到 mcp_config.json。保存并刷新 MCP 列表，启用服务。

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

仅在无法直连时使用。在桌面版设置 → Developer → Edit Config 打开 claude_desktop_config.json。软件包发布后，选择以下一种配置，保存并完全退出后重新启动。

## npm · stdio

需要 Node.js 20 或更新版本。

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

需要 uv 和 Python 3.10 或更新版本。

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

软件包尚未发布时，可用 Node.js 20+ 在终端执行以下命令。将上方 npm 配置的 command 改为 node，args 改为仅包含 dist/index.js 绝对路径的数组，例如 ["/path/to/fbetter-components-mcp/npm/dist/index.js"]。

```sh
git clone https://github.com/Jucani/fbetter-components-mcp.git
cd fbetter-components-mcp/npm
npm ci
npm run build
node -p "require('path').resolve('dist/index.js')"
```

## 验证与排错

新建会话，确认工具列表包含 `search_parts`、`get_datasheet`、`site_profile`。试问「请使用 Fbetter 搜索 60 V MOSFET，并列出候选型号」。检查调用记录是否实际使用了 `search_parts`。

- 浏览器直接打开地址返回 405 时，请改用客户端的 MCP 连接测试。
- 找不到 npx、uvx 或 node 时，填写可执行文件的绝对路径，重启客户端。
- 软件包版本不可用时请直连或使用 GitHub 源码。若工作区禁用了 MCP，请联系管理员。
