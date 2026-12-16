# Fbetter Components

[Agent installation guide](INSTALL.md) · [AI 客户端安装指南](INSTALL.zh-CN.md)

这两个连接器将 AI 客户端发出的 MCP 消息从本地标准输入输出转发到福伯特远程服务。同一客户端选择一种方式即可。

## 接入方式

支持远程 MCP 的客户端可选择 Streamable HTTP，填写 `https://www.fbetter.tech/mcp`。仅支持 stdio 的客户端可在对应软件包发布后使用以下命令。

- Node.js 20 及以上版本使用 `npx -y fbetter-components-mcp@1.1.1`。
- Python 3.10 及以上版本搭配 uv 使用 `uvx fbetter-components-mcp==1.1.1`。
- 也可在虚拟环境中运行 `python -m pip install fbetter-components-mcp==1.1.1`，然后将客户端命令设为该环境中的 `fbetter-components-mcp`。

[配置示例](examples/) 包含 Claude Desktop、Cursor、VS Code、uvx 和远程接入方式。保存后重启客户端，检查工具列表。直接在终端运行时，程序会等待标准输入中的协议消息。

## 试用

可以让 AI 帮你查找耐压 60 V 的 BMS MOSFET，并尝试读取首个匹配型号的规格书。

- `search_parts` 搜索 BMS 选型表。
- `get_datasheet` 按精确型号查找规格书，可通过 MCP 资源读取 PDF。
- `site_profile` 查询公司及询价联系方式。

实际工具及入参以服务端返回的定义为准。官网目录和 MCP 检索范围可能不同。当前版本未承诺实时库存、自动 BOM 配单或在线下单。

## 数据与开发

请求参数及协议元数据会发送到远程服务。请勿提交未经授权的客户资料或保密物料清单。两个连接器的服务地址均固定为 `https://www.fbetter.tech/mcp`。

[本地构建与测试](README.md#development) · [发布说明](RELEASING.md) · [隐私说明](PRIVACY.md) · [安全反馈](SECURITY.md)
