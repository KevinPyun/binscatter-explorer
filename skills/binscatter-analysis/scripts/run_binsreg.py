#!/usr/bin/env python3
"""
Binsreg execution template for binscatter exploration.
Generates binned scatterplots with correct covariate adjustment.

Usage:
    python run_binsreg.py <data_path> <y_var> <x_var> [options]

Options:
    --controls VAR1,VAR2,...     Control variables
    --fe VAR                     Fixed effects variable
    --cluster VAR                Cluster variable
    --by VAR                     Subgroup variable
    --nbins N                    Number of bins (default: IMSE-optimal)
    --output-dir DIR             Output directory
    --ci                         Include pointwise CIs
    --cb                         Include confidence bands
    --test-linear                Test linearity
    --title TITLE                Plot title
"""

import sys
import os
import argparse
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

os.environ['PYTHONUTF8'] = '1'

def load_data(path):
    ext = os.path.splitext(path)[1].lower()
    loaders = {
        '.csv': pd.read_csv,
        '.xlsx': pd.read_excel,
        '.xls': pd.read_excel,
        '.dta': pd.read_stata,
        '.parquet': pd.read_parquet,
        '.feather': pd.read_feather,
    }
    loader = loaders.get(ext)
    if loader is None:
        raise ValueError(f"Unsupported format: {ext}")
    return loader(path)

def run(args):
    from binsreg import binsreg

    df = load_data(args.data_path)
    print(f"Loaded: {df.shape[0]} rows x {df.shape[1]} columns")

    # Prepare variables
    y = df[args.y_var].values
    x = df[args.x_var].values

    # Build W matrix (controls + fixed effects)
    W = None
    control_names = []
    if args.controls:
        control_vars = [v.strip() for v in args.controls.split(',')]
        W = df[control_vars].values.astype(float)
        control_names = control_vars

    if args.fe:
        fe_dummies = pd.get_dummies(df[args.fe], drop_first=True, dtype=float)
        if W is not None:
            W = np.column_stack([W, fe_dummies.values])
        else:
            W = fe_dummies.values
        control_names.append(f"FE({args.fe})")

    # Prepare optional parameters
    kwargs = {}
    if W is not None:
        kwargs['w'] = W
    if args.ci:
        kwargs['ci'] = (3, 3)
    if args.cb:
        kwargs['cb'] = (3, 3)
    if args.nbins:
        kwargs['nbins'] = args.nbins
    if args.test_linear:
        kwargs['testshapel'] = True
    if args.cluster:
        kwargs['cluster'] = df[args.cluster]

    # Handle by-group
    if args.by:
        kwargs['by'] = df[args.by]

    # Drop missing
    mask = ~(np.isnan(y) | np.isnan(x))
    if W is not None:
        mask = mask & ~np.any(np.isnan(W), axis=1)
    y = y[mask]
    x = x[mask]
    if W is not None:
        kwargs['w'] = W[mask]
    if args.cluster:
        kwargs['cluster'] = df[args.cluster][mask]
    if args.by:
        kwargs['by'] = df[args.by][mask]

    print(f"Valid observations: {mask.sum()}")
    print(f"Running binsreg: {args.y_var} ~ {args.x_var}", end="")
    if control_names:
        print(f" | controls: {', '.join(control_names)}", end="")
    if args.by:
        print(f" | by: {args.by}", end="")
    print()

    # Run binsreg
    est = binsreg(y=y, x=x, **kwargs)

    # Save figure
    output_dir = args.output_dir or os.path.join(os.path.dirname(args.data_path), 'binscatter_output')
    os.makedirs(output_dir, exist_ok=True)

    fig = plt.gcf()
    fig.set_size_inches(8, 6)

    title = args.title or f"{args.y_var} vs {args.x_var}"
    if control_names:
        title += f"\n(controls: {', '.join(control_names)})"
    plt.title(title, fontsize=11)
    plt.xlabel(args.x_var, fontsize=10)
    plt.ylabel(args.y_var, fontsize=10)

    # Build filename
    suffix = ''
    if control_names:
        suffix += '_controlled'
    if args.by:
        suffix += f'_by_{args.by}'

    filename = f"binsreg_{args.y_var}_{args.x_var}{suffix}.png"
    filepath = os.path.join(output_dir, filename)
    fig.savefig(filepath, dpi=150, bbox_inches='tight')
    plt.close()

    print(f"Figure saved: {filepath}")
    return est

def main():
    parser = argparse.ArgumentParser(description='Run binsreg binned scatterplot')
    parser.add_argument('data_path', help='Path to dataset')
    parser.add_argument('y_var', help='Dependent variable name')
    parser.add_argument('x_var', help='Independent variable name')
    parser.add_argument('--controls', help='Comma-separated control variable names')
    parser.add_argument('--fe', help='Fixed effects variable name')
    parser.add_argument('--cluster', help='Cluster variable name')
    parser.add_argument('--by', help='Subgroup variable name')
    parser.add_argument('--nbins', type=int, help='Number of bins')
    parser.add_argument('--output-dir', help='Output directory for figures')
    parser.add_argument('--ci', action='store_true', help='Include pointwise CIs')
    parser.add_argument('--cb', action='store_true', help='Include confidence bands')
    parser.add_argument('--test-linear', action='store_true', help='Test linearity')
    parser.add_argument('--title', help='Plot title')

    args = parser.parse_args()
    run(args)

if __name__ == '__main__':
    main()
