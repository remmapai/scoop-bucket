# RemMap Scoop Bucket

Scoop bucket for RemMap open-source command-line tools on Windows.

## Install

[Scoop](https://scoop.sh) and Python 3.10 or newer are required. If Python is not installed yet:

```powershell
scoop install python
```

Add this bucket and install a tool:

```powershell
scoop bucket add remmap https://github.com/remmapai/scoop-bucket
scoop install remmap/remmap
```

Install any of the other tools the same way:

```powershell
scoop install remmap/remmap-threats
scoop install remmap/remmap-mcp-conformance
scoop install remmap/remmap-llms-lint
scoop install remmap/remmap-xmcp-header-guard
scoop install remmap/remmap-crosswalk
```

## Tools

| Manifest | Command | What it does | Source |
|---|---|---|---|
| [`remmap`](bucket/remmap.json) | `remmap` | Unified AI, MCP, agentic, ML model, and Snowflake security CLI and MCP server, with SARIF 2.1.0 and OCSF 1.3.0 output. | [PyPI: remmap](https://pypi.org/project/remmap/) |
| [`remmap-check`](bucket/remmap-check.json) | `remmap-check` | Audit, fix and verify AI-agent readiness for websites, APIs, MCP servers and A2A agents. | [PyPI: remmap-check](https://pypi.org/project/remmap-check/) |
| [`remmap-threats`](bucket/remmap-threats.json) | `remmap-threats` | Query the RemMap AI and MCP security threat feed (JSON, Atom, RSS, STIX 2.1). | [PyPI: remmap-threats](https://pypi.org/project/remmap-threats/) |
| [`remmap-mcp-conformance`](bucket/remmap-mcp-conformance.json) | `remmap-mcp-conformance` | Test MCP servers (Streamable HTTP and stdio) for protocol conformance, schema validity and security headers. | [GitHub: remmap-mcp-conformance](https://github.com/remmapai/remmap-mcp-conformance) |
| [`remmap-llms-lint`](bucket/remmap-llms-lint.json) | `remmap-llms-lint` | Lint `llms.txt` and `llms-full.txt` files for structure, link health, token budgets and freshness. | [GitHub: remmap-llms-lint](https://github.com/remmapai/remmap-llms-lint) |
| [`remmap-crosswalk`](bucket/remmap-crosswalk.json) | `remmap-crosswalk` | Audit cross-framework mappings between MITRE ATLAS, OWASP GenAI/Agentic/MCP, CSA MAESTRO and NIST AI RMF for stale identifiers; export JSON or STIX 2.1, or serve a read-only MCP server. | [GitHub: remmap-crosswalk](https://github.com/remmapai/remmap-crosswalk) |

Each manifest downloads a pinned, SHA256-verified source archive and installs a small launcher that runs the tool with your Python 3.10+ interpreter. The tools have no third-party Python dependencies.

## Update and uninstall

```powershell
scoop update
scoop update remmap-check
scoop uninstall remmap-check
scoop bucket rm remmap
```

## Other install options

- macOS and Linux: `brew install remmapai/tap/remmap` ([Homebrew tap](https://github.com/remmapai/homebrew-tap))
- Python: `pip install remmap-check` or `uvx remmap-check --help` ([PyPI](https://pypi.org/project/remmap-check/))
- Node.js: `npx @remmap/check` ([npm](https://www.npmjs.com/package/@remmap/check))

## Development

```powershell
pwsh -File scripts/validate.ps1
```

The validation script checks every manifest against the official Scoop JSON schema, confirms each download URL is reachable, and verifies its SHA256 hash. The same checks run in GitHub Actions on every push and pull request, followed by a real `scoop install` and a `--help` run of each tool on Windows.

Learn more at [remmap.com](https://remmap.com) and [remmap.com/tools](https://remmap.com/tools).

## License

MIT. See [LICENSE](LICENSE).
