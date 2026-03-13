# Binscatter Methodology Reference

## Theoretical Foundation

Based on two key papers:

### Cattaneo, Crump, Farrell, and Feng (2024) "On Binscatter"
- Formalizes binscatter as a nonparametric partition-based estimator
- Provides optimal bin selection (IMSE-optimal)
- Introduces correct covariate adjustment via partially linear model
- Delivers uniform confidence bands and formal shape tests
- Python/R/Stata package: `binsreg` at https://nppackages.github.io/binsreg/

### Starr and Goldfarb (2020) "Binned Scatterplots" (SMJ)
- Advocates for binscatter adoption in strategic management research
- Shows only 4% of top management papers use scatterplots
- Demonstrates value for: nonlinearity detection, outlier identification, subgroup analysis, time trends
- Uses `binsreg` (Cattaneo et al.) as recommended implementation

## The Covariate Adjustment Problem

### WRONG approach (residualization):
```
1. Regress Y on W, get residuals e_Y
2. Regress X on W, get residuals e_X
3. Plot binscatter of e_Y vs e_X
```
This is incorrect because:
- It can distort both the **shape** and **support** of the conditional mean
- Only valid when the true function is exactly linear
- Common in older `binscatter` Stata command (Stepner, 2014)

### CORRECT approach (binsreg's w= parameter):
```python
est = binsreg(y=df['Y'], x=df['X'], w=df[['W1','W2']].values)
```
This:
- Partitions X into bins
- Within each bin, estimates a regression of Y on X and W
- Uses the resulting bin-specific coefficients to compute the conditional mean
- Properly handles the partially linear model: Y = mu(X) + W'gamma + epsilon

## binsreg Python API

### Main Function: `binsreg()`

#### Required Parameters
| Parameter | Type | Description |
|---|---|---|
| `y` | array-like | Dependent variable (outcome) |
| `x` | array-like | Independent variable of interest (running variable) |

#### Key Optional Parameters
| Parameter | Type | Default | Description |
|---|---|---|---|
| `w` | array-like | None | Control variables (covariates). Must be numpy array or DataFrame |
| `by` | array-like | None | Grouping variable for separate binscatters by subgroup |
| `ci` | tuple | None | Pointwise confidence intervals. Use `(3,3)` for cubic B-spline |
| `cb` | tuple | None | Uniform confidence bands. Use `(3,3)` for cubic B-spline |
| `nbins` | int | None | Number of bins (overrides IMSE-optimal selection) |
| `binspos` | str | 'qs' | Bin positions: 'qs' (quantile-spaced) or 'es' (evenly-spaced) |
| `testshapel` | bool/int | False | Test for linearity. True or degree of polynomial |
| `testshapeq` | bool/int | False | Test for quadratic shape |
| `testshaper` | tuple | None | Test against a specific parametric shape |
| `cluster` | array-like | None | Cluster variable for clustered standard errors |
| `weights` | array-like | None | Observation weights |
| `polyreg` | int | None | Add polynomial regression line of specified degree |
| `line` | tuple | None | Parametric line specification |
| `at` | str | 'mean' | Evaluation point for covariates: 'mean', 'median', or 'zero' |

#### Return Object
The `binsreg()` function returns an object with attributes:
- `.bins_plot` - The matplotlib figure object
- `.data_plot` - DataFrame with binned scatter data (bin means)
- `.cval_plot` - Critical values for CI/CB
- `.options` - Options used in estimation

### Common Usage Patterns

#### 1. Basic unconditional binscatter
```python
from binsreg import binsreg
est = binsreg(y=df['Y'], x=df['X'])
```

#### 2. With confidence intervals and bands
```python
est = binsreg(y=df['Y'], x=df['X'],
              ci=(3,3), cb=(3,3))
```

#### 3. With controls (CORRECT covariate adjustment)
```python
import numpy as np
W = df[['w1', 'w2', 'w3']].values
est = binsreg(y=df['Y'], x=df['X'], w=W,
              ci=(3,3), cb=(3,3))
```

#### 4. With fixed effects
```python
# Include FE dummies in W matrix
fe = pd.get_dummies(df['firm_id'], drop_first=True, dtype=float)
W_total = np.column_stack([W, fe.values])
est = binsreg(y=df['Y'], x=df['X'], w=W_total)
```

#### 5. By subgroup
```python
est = binsreg(y=df['Y'], x=df['X'],
              by=df['industry'],
              ci=(3,3))
```

#### 6. With linearity test
```python
est = binsreg(y=df['Y'], x=df['X'],
              testshapel=True)
# Check output for test results
```

#### 7. With clustering
```python
est = binsreg(y=df['Y'], x=df['X'], w=W,
              cluster=df['firm_id'],
              ci=(3,3), cb=(3,3))
```

#### 8. Fixed number of bins (e.g., deciles)
```python
est = binsreg(y=df['Y'], x=df['X'],
              nbins=10, binspos='qs')
```

#### 9. Evenly-spaced bins (e.g., for time variables)
```python
est = binsreg(y=df['Y'], x=df['X'],
              binspos='es')
```

### Saving Figures
```python
import matplotlib.pyplot as plt

# After binsreg call
fig = plt.gcf()
fig.set_size_inches(8, 6)
plt.title('Relationship between Y and X')
plt.xlabel('X variable label')
plt.ylabel('Y variable label')
plt.savefig('output.png', dpi=150, bbox_inches='tight')
plt.close()
```

## Interpretation Guide

### Reading a Binscatter

1. **Each dot** = average Y for observations in that X-bin
2. **Flat pattern** = no relationship (or controlled away)
3. **Linear pattern** = consistent with linear specification
4. **Curved pattern** = nonlinearity present, linear models may be misspecified
5. **Threshold/kink** = relationship changes at a specific X value
6. **Widening CIs** = fewer observations or more variance in those bins

### Shape Test Interpretation

| Test Result | Implication |
|---|---|
| Linearity not rejected (p > 0.10) | Linear specification is adequate |
| Linearity rejected (p < 0.10) | Consider nonlinear specifications |
| Quadratic not rejected | Quadratic or polynomial may suffice |
| Both rejected | Complex functional form, consider splines or nonparametric methods |

### Confidence Bands

- If a straight line can be drawn entirely within the CB: linearity is consistent with the data
- If CIs are very wide: insufficient data in those regions, interpret cautiously
- Bands that widen at extremes: typical, fewer observations in tails

## Number of Bins

- **IMSE-optimal** (default): Balances bias and variance, proportional to n^(1/3)
- **Fixed J=10**: Decile interpretation, good for presentations
- **Fixed J=20**: More detail, standard in many applied papers
- **Too many bins**: Noisy, wide CIs, defeats the purpose
- **Too few bins**: Hides nonlinearity, over-smooths

## Common Pitfalls

1. **Residualizing before plotting** - Distorts shape and support
2. **Ignoring confidence bands** - Pattern may not be statistically significant
3. **Over-interpreting sparse regions** - Few observations = unreliable bins
4. **Connecting dots smoothly by eye** - The actual estimator is piecewise constant
5. **Using old `binscatter` package** - Use `binsreg` instead
6. **Not clustering when needed** - Panel data typically requires clustering
7. **Including too many FE dummies** - Can cause computational issues; consider absorbing
