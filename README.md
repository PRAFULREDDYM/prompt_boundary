<div align="center">

```
  ██████╗ ██████╗  ██████╗ ███╗   ███╗██████╗ ████████╗
  ██╔══██╗██╔══██╗██╔═══██╗████╗ ████║██╔══██╗╚══██╔══╝
  ██████╔╝██████╔╝██║   ██║██╔████╔██║██████╔╝   ██║
  ██╔═══╝ ██╔══██╗██║   ██║██║╚██╔╝██║██╔═══╝    ██║
  ██║     ██║  ██║╚██████╔╝██║ ╚═╝ ██║██║        ██║
  ╚═╝     ╚═╝  ╚═╝ ╚═════╝ ╚═╝     ╚═╝╚═╝        ╚═╝
  ██████╗  ██████╗ ██╗   ██╗███╗   ██╗██████╗  █████╗ ██████╗ ██╗   ██╗
  ██╔══██╗██╔═══██╗██║   ██║████╗  ██║██╔══██╗██╔══██╗██╔══██╗╚██╗ ██╔╝
  ██████╔╝██║   ██║██║   ██║██╔██╗ ██║██║  ██║███████║██████╔╝ ╚████╔╝
  ██╔══██╗██║   ██║██║   ██║██║╚██╗██║██║  ██║██╔══██║██╔══██╗  ╚██╔╝
  ██████╔╝╚██████╔╝╚██████╔╝██║ ╚████║██████╔╝██║  ██║██║  ██║   ██║
  ╚═════╝  ╚═════╝  ╚═════╝ ╚═╝  ╚═══╝╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝
```

**High-fidelity static analysis for LLM application control flows**

[![License: MIT](https://img.shields.io/badge/License-MIT-a6e3a1.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-89b4fa.svg)](https://python.org)
[![LangChain](https://img.shields.io/badge/Framework-LangChain-cba6f7.svg)](#)
[![LlamaIndex](https://img.shields.io/badge/Framework-LlamaIndex-fab387.svg)](#)

</div>

`prompt-boundary` maps the hidden dependencies between your Python code and the natural language logic in your prompts. It scans your AST to find where prompts are defined, where they are used, and which ones carry the weight of your application's logic.

<div align="center">
<img src="screenshots/demo.png" alt="prompt-boundary graph demo" width="700" />
</div>

Traditional static analysis stops at your variable names. `prompt-boundary` looks *inside* your string templates to find implicit branching, dead prompts, and critical control flow hubs.

| | Native Analysis | prompt-boundary |
|---|---|---|
| Focus | Variables & Functions | Prompts & LLM Control Flow |
| Frameworks | General Python | LangChain, LlamaIndex, DSPy |
| Insights | Syntax & Types | **Dead code**, **Implicit branching**, **Load-bearing nodes** |

---

## Installation

```bash
pip install prompt-boundary
```

For framework-specific extraction:

```bash
pip install "prompt-boundary[langchain,llamaindex]"
```

---

## How it works

### Architecture

```
Codebase
    │
    ├── AST Walker (Scanner)
    │     ├── Import Resolver (handles aliases)
    │     ├── Framework Extractors (LangChain, LlamaIndex, DSPy)
    │     └── Raw Extractor (f-strings, templates)
    │
    ├── Graph Engine
    │     ├── Edge Detection (variables, proximity, bindings)
    │     └── Analysis (dead code, load-bearing detection)
    │
    └── Renderers
          ├── Premium HTML (Design System)
          ├── JSON Export
          └── DOT/Mermaid
```

The tool performs deep AST traversal to identify prompt templates even when aliased or nested. It then applies a heuristic-based dependency engine to map how prompts feed into each other or into chains/indices.

### Feature Breakdown

- **Load-Bearing Nodes** — High out-degree prompts that drive major parts of your app.
- **Implicit Branching** — Detects "If/Else" logic hidden inside natural language templates.
- **Dead Code** — Flags prompts that are defined but never hit by your application logic.
- **Zero API Cost** — Runs entirely locally. No LLM tokens consumed for analysis.

---

## Usage

### Interactive Report (Recommended)

Generate a premium, Obsidian-style interactive graph:

```bash
pb scan ./my_project --output report.html
```

### CLI Summary

Get a quick health check in your terminal:

```bash
pb scan ./my_project --summary
```

### Advanced UI Controls

| Shortcut | Action |
|---|---|
| `Cmd + K` | Open Raycast-style Command Palette |
| `Esc` | Clear selection / Close Palette |
| `Click` | Select node and open Inspector |
| `Hover` | Focus neighborhood (dim unrelated nodes) |

---

## Design System

The interactive report implements a strictly defined, premium visual language:

- **Theme**: Deep charcoal-navy base with glassmorphism (`backdrop-filter`).
- **Focus Mode**: Selecting a node dims non-neighbors to **0.2 opacity** for focused exploration.
- **Stability**: Graph physics are locked after stabilization to prevent jitter, with an **"Organic" toggle** for layout shifts.
- **Chrome-free Export**: One-click PNG capture that strips the UI for clean documentation usage.

---

## Compatibility

| Requirement | Version |
|---|---|
| Python | 3.10+ |
| LangChain | v0.1+ |
| LlamaIndex | v0.9+ |
| OS | macOS, Linux, Windows |

---

## Project Structure

```
prompt-boundary/
├── prompt_boundary/
│   ├── scanner/      # AST walking and framework extractors
│   ├── graph/        # Dependency engine and analytics
│   ├── render/       # HTML/JSON/DOT rendering logic
│   └── tracer/       # (Experimental) Runtime observation hooks
├── examples/
│   └── langchain_demo/ # Synthetic "Wow" demo app
├── tests/
├── pyproject.toml
└── README.md
```

---

## Contributing

We value minimal, focused contributions.

1. **Keep it local** — No external API dependencies.
2. **Framework Support** — Follow the `BaseExtractor` pattern in `scanner/framework/`.
3. **UI Fidelity** — Any HTML changes must align with the existing Design System.

---

## License

MIT — see [LICENSE](LICENSE).
