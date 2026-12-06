# Thao AI Toolkit

[![CI](https://github.com/lesongthao/thao-ai-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/lesongthao/thao-ai-toolkit/actions/workflows/ci.yml)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/Dependencies-0%20stdlib--only-0F766E?style=flat-square)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-1E293B?style=flat-square)](LICENSE)

Zero-dependency Python 3.12+ AI engineering harness, 5-tool MCP server (`toolkit-memory`), and 13 domain skill packs (`145` indexed technical references) built exclusively on the Python standard library (`dependencies = []`, `< 80 ms` cold start, `118/118` tests passing on Windows and Ubuntu). It replaces ad-hoc prompts with deterministic AST repo-mapping, diff blast-radius analysis, tiered SQLite FTS5 memory, 3-tier workspace cleanup, and statistical ML/evaluation gates.

## System Architecture

```mermaid
flowchart LR
    CLI["Unified CLI (tools/tk.py)"] --> GS["Git-Aware Scanner (tools/git_files.py)"]
    MCP["5-Tool MCP Server (tools/toolkit_mcp.py)"] --> RM["PageRank Repo-Map (tools/repo_map.py)"]
    MCP --> MEM["Tiered SQLite FTS5 (tools/memory_store.py)"]
    CLI --> RM
    CLI --> DI["AST Diff & Blast Radius (tools/diff_impact.py)"]
    CLI --> CK["Strict Quality Gate (tools/check.py)"]
    CLI --> JN["3-Tier Janitor & Deadcode (tools/janitor.py)"]
    CLI --> EV["ML & Eval Gates (eval_gate.py / ml_bundle_audit.py)"]
    RM --> GS
    HK["SessionStart Hook (tools/memory_hook.py)"] --> MEM
```

## Core Subsystems & Verified Benchmarks

| Subsystem | Module(s) | Mechanism | Verified Metric / Scope |
| :--- | :--- | :--- | :--- |
| **Unified CLI & Workspace Hub** | `tools/tk.py`, `tools/workspace_hub.py` | Single entry point for 15 commands (`ws`, `map`, `outline`, `sym`, `diff`, `search`, `ui`, `clean`, `bundle`, `handoff`, `brief`, `mem`, `check`, `init`, `doctor`) across multi-repo workspaces | `dependencies = []` (Python 3.12+ stdlib), `< 80 ms` startup |
| **PageRank AST Repo-Map** | `tools/repo_graph.py`, `tools/repo_map.py` | Scans `git ls-files`, extracts Python AST symbols (`@router`, `@tool`) and TypeScript class/method line spans, ranks files via PageRank | `75–92%` context token reduction vs full-file ingestion |
| **AST Diff & Blast Radius** | `tools/diff_impact.py`, `tools/git_diff.py` | Maps `git diff` hunks to enclosing AST functions, scans added `+` lines for secret patterns, lists reverse-importing dependents | Zero-dependency changed-scope review & secret guard |
| **Tiered Memory & MCP Server** | `tools/memory_db.py`, `tools/memory_store.py`, `tools/toolkit_mcp.py` | 3-tier SQLite FTS5 store (`pin`, `handoff`, `curate`), `SessionStart` hook, JSON-RPC 2.0 MCP server with strict argument validation | `< 20 ms` FTS5 recall; schema-locked 5-tool MCP surface |
| **3-Tier Janitor & Dead-Code** | `tools/janitor.py`, `tools/deadcode_scan.py` | Audits `cache`, `build`, and `dormant` artifacts plus orphan modules (`0` imports) and unused packages | Hard lock refuses deleting any `git ls-files` tracked file |
| **ML & Eval Statistical Gates** | `skills/super-quant-ml/scripts/ml_bundle_audit.py`, `skills/super-ai-rag-eval/scripts/eval_gate.py` | Group/temporal split-leakage check, Colab ZIP CRC32/SHA-256 verification, Wilson CI, Cohen's Kappa, Paired Bootstrap | Deterministic stdlib math; rejects unverified `mock` metrics |
| **Strict Code, UI & Doc Gates** | `tools/check.py`, `ui_slop_audit.py`, `md_quality_check.py` | Enforces `<= 400` warn / `<= 600` hard file line limits, `<= 60`-line functions, Type Hints, `.env` hygiene, WCAG/UI presets, and Mermaid syntax | `0` errors, `0` warnings under `--strict` (`240` files scanned) |

## Repository Layout

```text
thao-ai-toolkit/
├── tools/                # 28 pure-stdlib Python modules (CLI tk.py, MCP server, Repo-Map, FTS5, Janitor, Check)
├── skills/               # 13 engineering skills & 145 indexed references grouped into 5 packs (packs.json)
│   ├── core/             # thao-context-harness, thao-qa, super-markdown-docs, thao-swarm-squad
│   ├── ai/               # super-ai-rag-eval, super-cv-edge-ai, super-quant-ml
│   ├── embedded/         # super-embedded-firmware, super-iot-telemetry
│   ├── web/              # super-backend-api, super-frontend-ui, super-creative-3d-game
│   └── devops/           # super-sdlc-devops
├── tests/                # 16 unittest modules (118/118 passing on Windows & Ubuntu CI)
├── mcp/                  # mcp-catalog.json registry (toolkit-memory + optional external MCPs)
├── profiles/             # Optional workflow presets (default.json, learn.json, thao.example.json)
├── docs/                 # PRD, ARCHITECTURE, USER_GUIDE, VALIDATION, SYNC, HANDOVER, WINDOWS_HARDENING
└── vendor/superpowers/   # Upstream MIT reference preserved with original LICENSE
```

*(Note: In `skills/`, all 13 skill directories live directly under `skills/<skill-name>/`; `packs.json` defines the 5 logical packs listed above.)*

## Quickstart

Prerequisites: **Python 3.12+** and **Git**. No third-party packages or virtual environment setup are required to run the core toolkit.

### 1. Clone the repository

```powershell
git clone https://github.com/lesongthao/thao-ai-toolkit.git
cd thao-ai-toolkit
```

### 2. Verify environment, structure, and strict quality gates

```powershell
python -X utf8 -B tools/tk.py doctor
python -X utf8 -B tools/audit.py --root .
python -X utf8 -B tools/tk.py check --root . --strict
```

Expected output summary:

```text
Audit ĐẠT: 13 skills
Kiểm tra tổng hợp (full) ĐẠT: 240 tệp tại <repo-root> | Lỗi: 0 | Cảnh báo: 0
```

### 3. Run daily workflows against any Git repository

```powershell
# Multi-repo Git radar across a parent workspace
python -X utf8 -B tools/tk.py ws --root ..

# Token-efficient PageRank Repo-Map focused on a module/topic
python -X utf8 -B tools/tk.py map --root ../target-repo --focus "api"

# Inspect changed AST functions, secret leaks, and reverse-import blast radius
python -X utf8 -B tools/tk.py diff --root ../target-repo
python -X utf8 -B tools/tk.py check --root ../target-repo --changed

# Preview 3-tier workspace cleanup (dry-run by default; add --apply to delete)
python -X utf8 -B tools/tk.py clean --root ../target-repo

# Optional: sync skills, SessionStart hook, and toolkit-memory MCP to local IDE/CLI
python -X utf8 -B tools/sync_vibe_plugin.py --apply --with-mcp
```

## Verification & CI Matrix

Every push and pull request runs [.github/workflows/ci.yml](.github/workflows/ci.yml) on a dual-OS matrix (`windows-latest` and `ubuntu-latest`, Python 3.12):

| Command | Verified Scope | Result |
| :--- | :--- | :--- |
| `python -X utf8 -B tools/audit.py --root .` | `13` skill manifests, Markdown links, `145` indexed references, `packs.json`, `sources.json`, `400/600` Python line limits | `0` errors, `0` warnings |
| `python -X utf8 -B -m unittest discover -s tests -v` | Harness, PageRank Repo-Map, ACI diff/search, SQLite FTS5, Janitor/Deadcode, UI/MD audits, Windows path/junction hardening | `118/118` passed (`0` skipped) |
| `python -X utf8 -B tools/tk.py check --root . --strict` | File/function size gates (`<= 400/600`, `<= 60` lines), Type Hints, secret scan, WCAG/UI & Mermaid syntax | `0` errors, `0` warnings |
| `python -X utf8 -B tools/tk.py doctor` | CLI availability, SQLite FTS5 store integrity, hook JSON syntax (offline) | Passed |

## Operational Guardrails

> [!IMPORTANT]
> - **Dry-run by default:** Mutating commands (`sync_skills.py`, `init_project.py`, `tk.py clean`, `tk.py mem curate`) preview changes first and require explicit `--apply` to modify disk state.
> - **Git-tracked deletion lock:** `tools/janitor.py` queries `git ls-files` and refuses to delete any tracked source file during cache/build/dormant cleanup.
> - **Boundary & secret protection:** File scanners reject path traversal, symlinks escaping the project root, `.env`, `auth.json`, and embedded credential patterns before writing to logs, memory, or bundles.
> - **Static analysis scope:** `tools/repo_graph.py` and `tools/deadcode_scan.py` inspect static imports and references; dynamically imported plugins or environment-loaded modules must be reviewed manually before deletion.

## Documentation & Licensing

- **Core docs (Vietnamese engineering specs):** [User Guide](docs/USER_GUIDE.md) · [PRD](docs/PRD.md) · [Architecture](docs/ARCHITECTURE.md) · [Validation](docs/VALIDATION.md) · [Windows Hardening](docs/WINDOWS_HARDENING.md) · [Sync](docs/SYNC.md) · [Handover](docs/HANDOVER.md)
- **Catalogs & profiles:** [Skill Packs](packs.json) · [Upstream Sources](sources.json) · [Profiles](profiles/default.json) ([learn](profiles/learn.json), [hardware example](profiles/thao.example.json))
- **License & attributions:** Original code and Vietnamese skills are licensed under [MIT](LICENSE); upstream attributions and license boundaries are documented in [NOTICE.md](NOTICE.md).
