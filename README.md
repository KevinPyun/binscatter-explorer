# Binscatter Explorer

A Claude Code plugin that automates nonparametric data exploration using binned scatterplots (`binsreg`).

Give it a dataset and a research question — three AI agents will systematically explore variable relationships, discover unexpected patterns, and produce an integrated research report.

## Why Binscatter?

Regression analysis assumes functional forms (linear, quadratic, etc.). Binned scatterplots show you the **actual** nonparametric relationship between variables — no assumptions needed. This plugin automates that exploration at scale.

Based on:
- Cattaneo, Crump, Farrell & Feng (2024) ["On Binscatter"](https://nppackages.github.io/binsreg/)
- Starr & Goldfarb (2020) ["Binned Scatterplots: A Simple Tool to Make Research Easier and Better"](https://doi.org/10.1002/smj.3199) (*Strategic Management Journal*)

## Quick Start

### Installation

```bash
# Clone to your Claude Code plugins directory
git clone https://github.com/KevinPian777/binscatter-explorer.git ~/.claude/plugins/binscatter-explorer

# Run the installer (installs Python deps + enables plugin)
cd ~/.claude/plugins/binscatter-explorer
bash install.sh
```

**Windows (Git Bash):**
```bash
git clone https://github.com/KevinPian777/binscatter-explorer.git "$USERPROFILE/.claude/plugins/binscatter-explorer"
cd "$USERPROFILE/.claude/plugins/binscatter-explorer"
bash install.sh
```

Then restart Claude Code.

### Usage

**Slash command:**
```
/binscatter C:\path\to\data.csv "How does firm size affect R&D investment?"
```

**Natural language (auto-triggers):**
> "Run binsreg on this dataset. Y is ROA, X is firm_size, controls are leverage and age."

## How It Works

Three agents run in parallel:

| Agent | Role | What it does |
|---|---|---|
| **Explorer: Hypothesis** | Test stated hypotheses | Runs binsreg for each Y-X pair with/without controls, linearity tests, confidence bands |
| **Explorer: Discovery** | Find unexpected patterns | Scans all variable combinations, detects nonlinearities, subgroup heterogeneity, threshold effects |
| **Synthesizer** | Integrate findings | Combines both explorers' results into a coherent report with next steps |

### Output

All results are saved to `binscatter_output/` in your data directory:
- Individual PNG figures (150+ DPI)
- Summary figure of key findings
- `REPORT_binscatter_exploration.md` — full research report

## Key Methodological Principle

> **Never residualize, then plot.**

The common practice of regressing Y and X on controls, then plotting residuals, produces **incorrect** estimates of the conditional mean (Cattaneo et al., 2024). This plugin always uses `binsreg`'s built-in `w=` parameter for proper covariate adjustment.

## Plugin Structure

```
binscatter-explorer/
├── .claude-plugin/plugin.json       # Plugin manifest
├── commands/binscatter.md           # /binscatter slash command
├── agents/
│   ├── explorer-hypothesis.md       # Agent 1: Hypothesis testing
│   ├── explorer-discovery.md        # Agent 2: Pattern discovery
│   └── synthesizer.md               # Agent 3: Synthesis
├── skills/binscatter-analysis/
│   ├── SKILL.md                     # Auto-trigger skill
│   ├── references/methodology.md    # binsreg API reference
│   └── scripts/
│       ├── profile_data.py          # Data profiling utility
│       └── run_binsreg.py           # Standalone binsreg runner
└── install.sh                       # Cross-platform installer
```

## Requirements

- [Claude Code](https://claude.ai/claude-code) CLI
- Python 3.10+ with: `binsreg`, `pandas`, `numpy`, `matplotlib`

## Manual Installation

If you prefer not to use the install script:

1. Copy this folder to `~/.claude/plugins/binscatter-explorer/`
2. Run `pip install binsreg pandas numpy matplotlib`
3. Add `"binscatter-explorer": true` to `enabledPlugins` in `~/.claude/settings.json`
4. Restart Claude Code

## License

MIT

## Author

Kevin Pyun (kisik.pyun@tamu.edu)
