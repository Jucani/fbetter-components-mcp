# Fbetter Components

[Agent installation guide](INSTALL.md) · [AI 客户端安装指南](INSTALL.zh-CN.md)

这两个连接器将 AI 客户端发出的 MCP 消息从本地标准输入输出转发到福伯特远程服务。同一客户端选择一种方式即可。

## 接入方式

支持远程 MCP 的客户端可选择 Streamable HTTP，填写 `https://www.fbetter.tech/mcp`。仅支持 stdio 的客户端可在对应软件包发布后使用以下命令。

- Node.js 20 及以上版本使用 `npx -y fbetter-components-mcp@2.0.0`。
- Python 3.10 及以上版本搭配 uv 使用 `uvx fbetter-components-mcp==2.0.0`。
- 也可在虚拟环境中运行 `python -m pip install fbetter-components-mcp==2.0.0`，然后将客户端命令设为该环境中的 `fbetter-components-mcp`。

[配置示例](examples/) 包含 Claude Desktop、Cursor、VS Code、uvx 和远程接入方式。保存后重启客户端，检查工具列表。直接在终端运行时，程序会等待标准输入中的协议消息。

## 10 个公开工具

试问「请用 Fbetter 查找 0603 封装、100 nF、耐压至少 50 V 的电容，并比较候选型号。」

| 工具 | 用途 |
| --- | --- |
| `search_components` | 按型号、品牌、封装或技术参数搜索 |
| `get_component_details` | 查看原始及结构化技术参数 |
| `get_component_datasheet` | 查询规格书及可用的下载链接 |
| `compare_components` | 对比 2–10 个器件的参数差异 |
| `find_alternatives` | 查找替代候选，使用前需工程验证 |
| `check_availability` | 查询已维护的库存、价格和交期 |
| `analyze_bom` | 解析 CSV、TSV 或 JSON 并合并用量 |
| `source_bom` | 匹配 BOM 并保留未匹配物料 |
| `optimize_bom` | 按策略排列待复核物料，数据完整时计算总价 |
| `request_quote` | 经用户明确确认后提交单料、多料或整单询价 |

通过 tools/list 获取最新入参。库存未知时请询价。BOM 编号有效期为 24 小时，请妥善保管。提交询价前请核对物料和联系方式，获得用户明确同意后再设置 confirmed=true。

## 数据与开发

请求参数及协议元数据会发送到远程服务。请勿提交未经授权的客户资料或保密物料清单。两个连接器的服务地址均固定为 `https://www.fbetter.tech/mcp`。

[本地构建与测试](README.md#development) · [发布说明](RELEASING.md) · [隐私说明](PRIVACY.md) · [安全反馈](SECURITY.md)
