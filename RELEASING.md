# 本地发布

在项目根目录执行。两个入口共用根目录唯一的 `server.json`，各自只更新对应的 packages 版本，顶层 Registry 版本独立维护。

| 操作 | npm | PyPI |
| --- | --- | --- |
| 交互选择 | `./publish-npm.sh` | `./publish-pypi.sh` |
| 指定版本（示例） | `./publish-npm.sh 1.2.0` | `./publish-pypi.sh 1.2.0` |
| 预演当前版本 | `./publish-npm.sh --dry-run` | `./publish-pypi.sh --dry-run` |
| 预演指定版本 | `./publish-npm.sh 1.2.0 --dry-run` | `./publish-pypi.sh 1.2.0 --dry-run` |

- 需要联网、Python 3.11+ 和可用的本机回环端口。npm 另需 Node.js 20+ 和 npm。两个入口优先使用 python/.venv-publish，PyPI 入口在缺失时自动创建并准备发布工具。
- npm 正式发布前执行 `npm login --registry=https://registry.npmjs.org/`。按 npm 提示完成二次认证。PyPI 由 Twine 在终端提示时读取令牌，勿写入仓库。
- 支持三段式正式版本号。预演可检查已存在版本，在临时目录构建、检查并安装测试，退出后清理临时产物。正式发布拒绝重复版本及降级。仅在终端准确输入平台和版本（例如 `npm 1.2.0`）才会上传。
- 正式上传前将本次产物保存在 npm/ 或 python/dist/。仅上传本次构建的明确文件，保留历史包。确认线上校验值后更新对应清单、示例及文档，再从官方源安装并运行本机协议测试。若上传中断，先确认官方源是否已收录，避免重复上传。
- 两个平台请依次运行。脚本不执行 Git、GitHub 或 MCP Registry 发布操作。下方为可选的独立 GitHub 工作流说明。

# Release checklist

The intended public repository is `Jucani/fbetter-components-mcp`. The Go service and catalog stay outside this repository. The release jobs run only by manual dispatch. Pushing a tag alone runs tests.

## Before the first release

1. Verify ownership and availability of the package names on npm and PyPI. Confirm the MIT license, support mailbox, domain and repository URL. Keep the repository public for npm provenance.
2. Verify the public endpoint, icon and website. Check the live tools and edit the descriptions, keywords, client examples and README files to match what users can actually call. The supplied 31 Registry keywords include future capabilities. Remove unsupported claims before publication.
3. Configure GitHub environments named `npm`, `pypi` and `registry` with tag restrictions and approval protection. Review the workflow files on the release commit.
4. Configure npm trusted publishing for `publish-npm.yml` and environment `npm`. If npm requires an initial published package, sign in to the official registry with 2FA, inspect the tarball and publish the first npm version manually from the npm directory. Do not republish the same version.
5. Set up a PyPI trusted publisher (pending publisher for a new project) for `publish-pypi.yml` and environment `pypi`.
6. Verify DNS ownership of fbetter.tech with the official MCP Registry publisher. Store the matching Ed25519 hex key only as the protected registry environment secret `MCP_PRIVATE_KEY`. Check that the Registry namespace and version are available. Do not commit credentials.

## Test and package

Use the development setup in README.md and run these commands from the repository root in the activated Python 3.12 environment.

```sh
python -m pip install build twine
(cd npm && npm pack)
python -m build python
python -m twine check python/dist/*
FBETTER_LIVE_TEST=1 python -m unittest discover -s tests -v
```

The optional live test sends initialize, tools/list and resources/list requests. Use a fresh checkout to avoid stale artifacts. Check the archive contents and ensure the npm mcpName field and PyPI README marker match server.json.

## Dispatch order

1. Match each package to its own packages entry in the root server.json. The top-level version tracks the Registry release. The Registry package versions must exist before the Registry submission.
2. After review, push the release commit and matching tag for the selected workflow. GitHub requires dispatch workflows on the default branch. Select the tag as the workflow ref, then enter the numeric version (1.1.1).
3. Run Publish npm and Publish pypi separately. Skip a distribution already published manually. Test the public npx and uvx commands in clean environments.
4. Run Publish registry last. It checks both package identities, validates the manifest and authenticates with the domain key.
5. Verify the directory listing and installation examples. The old BMS Registry identity remains a separate record. If a release is defective, prepare a corrected version and document the change.

See the [MCP Registry](https://github.com/modelcontextprotocol/registry), [npm trusted publishing](https://docs.npmjs.com/trusted-publishers/) and [PyPI trusted publishing](https://docs.pypi.org/trusted-publishers/).
