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

1. Update server.json, both manifests, npm lockfile, examples, READMEs and changelog together. The Registry package versions must exist before the Registry submission.
2. After review, push the release commit and matching tag (for example v1.1.1). GitHub requires dispatch workflows on the default branch. Select the tag as the workflow ref, then enter the numeric version (1.1.1).
3. Run Publish npm and Publish pypi separately. Skip a distribution already published manually. Test the public npx and uvx commands in clean environments.
4. Run Publish registry last. It checks both package identities, validates the manifest and authenticates with the domain key.
5. Verify the directory listing and installation examples. The old BMS Registry identity remains a separate record. If a release is defective, prepare a corrected version and document the change.

See the [MCP Registry](https://github.com/modelcontextprotocol/registry), [npm trusted publishing](https://docs.npmjs.com/trusted-publishers/) and [PyPI trusted publishing](https://docs.pypi.org/trusted-publishers/).
