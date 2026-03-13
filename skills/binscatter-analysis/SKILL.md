---
name: binscatter-analysis
description: This skill should be used when users want to explore data relationships using binscatter or binsreg, when they mention binned scatterplots, nonparametric visualization of variable relationships, or when they provide a dataset with research questions about bivariate relationships. Triggers on keywords like "binscatter", "binsreg", "binned scatterplot", "nonparametric relationship", "explore the data", "data exploration with visualization".
version: 1.0.0
---

# Binscatter Analysis Skill

Automated nonparametric data exploration using binned scatterplots (binsreg) with a 3-agent parallel system.

## When to Use

This skill activates when:
- A user provides a dataset and wants to explore variable relationships visually
- The user mentions binscatter, binsreg, or binned scatterplots
- The user asks to "explore the data" or "visualize relationships" with panel or cross-section data
- The user has research questions about how Y relates to X

## Prerequisites

- Python with `binsreg`, `pandas`, `numpy`, `matplotlib` installed
- `pip install binsreg` if not available
- Set `PYTHONUTF8=1` on Windows

## Core Methodology

Based on Cattaneo, Crump, Farrell, and Feng (2024) "On Binscatter" and Starr and Goldfarb (2020) "Binned Scatterplots" in SMJ. Key methodological principles from references/methodology.md.

### Critical Rule: Correct Covariate Adjustment

**NEVER** residualize Y and X on controls before plotting. This common practice produces incorrect estimates of the conditional mean function shape and support (Cattaneo et al., 2024, Section I). Instead, use binsreg's built-in `w=` parameter which implements the correct partially linear model approach.

## Workflow

### 1. Gather Context

Collect from the user:
- **Data path**: Location of dataset file
- **Y variable(s)**: Dependent/outcome variables
- **X variable(s)**: Independent variables of interest
- **W variable(s)**: Control covariates (optional)
- **Fixed effects**: Panel fixed effects variables (optional)
- **Cluster variable**: For clustered standard errors (optional)
- **Research questions**: What relationships to test

### 2. Profile Data

Run `scripts/profile_data.py` to generate a quick data summary:
```bash
python scripts/profile_data.py <data_path>
```

### 3. Launch Three Agents

Use the `/binscatter` command or manually launch:

**Agent 1: explorer-hypothesis** (foreground)
- Tests each stated hypothesis with unconditional and conditional binsreg
- Runs linearity tests, confidence bands
- Compares across subgroups

**Agent 2: explorer-discovery** (foreground)
- Scans all variable combinations
- Detects nonlinearities, threshold effects
- Finds heterogeneous patterns across subgroups
- Tests variable transformations (log, squared)

**Agent 3: synthesizer** (background, resumed after 1 & 2)
- Integrates findings from both explorers
- Generates summary report with narrative
- Recommends next steps for formal analysis

### 4. Output

All results saved to `binscatter_output/` directory:
- Individual PNG figures (150+ DPI)
- Summary figure combining key findings
- Markdown report: `REPORT_binscatter_exploration.md`

## Python API Quick Reference

For detailed binsreg API usage, see references/methodology.md.

### Basic Usage
```python
from binsreg import binsreg
est = binsreg(y=df['Y'], x=df['X'])
```

### With Controls (CORRECT way)
```python
W = df[['control1', 'control2']].values
est = binsreg(y=df['Y'], x=df['X'], w=W)
```

### With Everything
```python
est = binsreg(y=df['Y'], x=df['X'], w=W,
              ci=(3,3),           # pointwise CIs
              cb=(3,3),           # uniform confidence bands
              testshapel=True,    # linearity test
              cluster=df['cluster_var'],
              by=df['group_var'])
```

### Saving Figures
```python
import matplotlib.pyplot as plt
fig = plt.gcf()
fig.savefig('output.png', dpi=150, bbox_inches='tight')
plt.close()
```
