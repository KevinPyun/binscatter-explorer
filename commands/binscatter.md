---
description: Run automated binscatter/binsreg exploration on a dataset with parallel agents
argument-hint: <data_path> [research_context]
allowed-tools: [Read, Glob, Grep, Bash, Agent, Write]
---

# Binscatter Explorer

Automated binscatter/binsreg data exploration using a 3-agent system.

## Arguments

The user invoked this command with: $ARGUMENTS

## Instructions

When this command is invoked:

### 1. Parse Input

Extract the following from user arguments and conversation context:
- **Data path**: Path to the dataset (CSV, Excel, Stata .dta, Parquet)
- **Research context**: Description of the data, key variables, and tentative research questions
- If arguments are incomplete, ask the user to provide:
  - Path to the dataset
  - Brief description of what the data contains
  - Key dependent variable(s) (Y)
  - Key independent variable(s) of interest (X)
  - Control variables (W), if any
  - Any fixed effects or clustering variables
  - Tentative research question(s)

### 2. Data Profiling

Before launching agents, do a quick data profile:

```python
import pandas as pd
df = pd.read_csv(data_path)  # or appropriate reader
print(f"Shape: {df.shape}")
print(f"Columns: {list(df.columns)}")
print(df.describe())
print(df.dtypes)
print(df.isnull().sum())
```

Share the profiling results when launching agents.

### 3. Launch Three Agents in Parallel

Launch all three agents simultaneously using a single message with three Agent tool calls:

**Agent 1 - Hypothesis Explorer** (`explorer-hypothesis`):
- Provide: data path, variable descriptions, research questions, data profile
- Task: Test the user's hypothesized relationships using binsreg

**Agent 2 - Discovery Explorer** (`explorer-discovery`):
- Provide: data path, variable descriptions, data profile
- Task: Explore unexpected patterns, subgroups, nonlinearities, interactions

**Agent 3 - Synthesizer** (`synthesizer`):
- Set `run_in_background: true`
- Provide: same context as above
- Task: Will be resumed after Agents 1 and 2 complete

### 4. Synthesize Results

After Agents 1 and 2 return their findings:
- Resume Agent 3 (synthesizer) with the combined findings from both explorers
- The synthesizer will produce the final integrated report

### 5. Present Final Report

Show the user the synthesizer's report, which includes:
- Summary of confirmed hypotheses
- Newly discovered patterns
- Recommended next steps for formal analysis
- All generated figures with interpretation

## Important Notes

- Always use `binsreg` (Cattaneo et al.) not the old `binscatter` package
- When controls exist, use binsreg's built-in covariate adjustment (w= parameter), NOT residualization
- Save all figures to a `binscatter_output/` folder in the data's directory
- Use `plotnine` or `matplotlib` for additional custom visualizations
