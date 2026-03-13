#!/usr/bin/env python3
"""Quick data profiling script for binscatter exploration."""

import sys
import os
import pandas as pd
import numpy as np

def load_data(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == '.csv':
        return pd.read_csv(path)
    elif ext in ('.xlsx', '.xls'):
        return pd.read_excel(path)
    elif ext == '.dta':
        return pd.read_stata(path)
    elif ext == '.parquet':
        return pd.read_parquet(path)
    elif ext == '.feather':
        return pd.read_feather(path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")

def profile(df):
    print("=" * 60)
    print("DATA PROFILE")
    print("=" * 60)
    print(f"\nShape: {df.shape[0]} rows x {df.shape[1]} columns")

    # Variable types
    numeric = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical = df.select_dtypes(include=['object', 'category']).columns.tolist()
    datetime = df.select_dtypes(include=['datetime']).columns.tolist()
    boolean = df.select_dtypes(include=['bool']).columns.tolist()

    print(f"\nNumeric variables ({len(numeric)}): {numeric}")
    print(f"Categorical variables ({len(categorical)}): {categorical}")
    if datetime:
        print(f"Datetime variables ({len(datetime)}): {datetime}")
    if boolean:
        print(f"Boolean variables ({len(boolean)}): {boolean}")

    # Missing values
    missing = df.isnull().sum()
    if missing.any():
        print(f"\nMissing values:")
        for col in missing[missing > 0].index:
            pct = missing[col] / len(df) * 100
            print(f"  {col}: {missing[col]} ({pct:.1f}%)")

    # Numeric summary
    if numeric:
        print(f"\nNumeric Summary:")
        desc = df[numeric].describe().T
        desc['nunique'] = df[numeric].nunique()
        desc['pct_zero'] = (df[numeric] == 0).mean() * 100
        print(desc[['count', 'mean', 'std', 'min', '25%', '50%', '75%', 'max', 'nunique', 'pct_zero']].to_string())

    # Categorical summary
    if categorical:
        print(f"\nCategorical Summary:")
        for col in categorical:
            n_unique = df[col].nunique()
            print(f"  {col}: {n_unique} unique values", end="")
            if n_unique <= 10:
                print(f" - {dict(df[col].value_counts().head(10))}")
            else:
                print(f" (top 5: {dict(df[col].value_counts().head(5))})")

    # Potential panel structure
    print(f"\nPotential Panel Structure:")
    time_candidates = [c for c in df.columns if any(t in c.lower() for t in ['year', 'date', 'time', 'quarter', 'month', 'period'])]
    id_candidates = [c for c in df.columns if any(t in c.lower() for t in ['id', 'firm', 'company', 'entity', 'person', 'country', 'state'])]
    if time_candidates:
        print(f"  Time variables: {time_candidates}")
    if id_candidates:
        print(f"  ID variables: {id_candidates}")

    # Top correlations among numeric variables
    if len(numeric) >= 2:
        print(f"\nTop Absolute Correlations (|r| > 0.3):")
        corr = df[numeric].corr()
        pairs = []
        for i, c1 in enumerate(numeric):
            for c2 in numeric[i+1:]:
                r = corr.loc[c1, c2]
                if not np.isnan(r) and abs(r) > 0.3:
                    pairs.append((c1, c2, r))
        pairs.sort(key=lambda x: abs(x[2]), reverse=True)
        for c1, c2, r in pairs[:30]:
            print(f"  {c1} ~ {c2}: r = {r:.3f}")
        if not pairs:
            print("  (None found)")

    # Suggestions for binscatter
    print(f"\n{'=' * 60}")
    print("BINSCATTER SUGGESTIONS")
    print("=" * 60)
    print(f"\nCandidate Y variables (continuous numeric with high variance):")
    for col in numeric:
        cv = df[col].std() / abs(df[col].mean()) if df[col].mean() != 0 else float('inf')
        nunique = df[col].nunique()
        if nunique > 20:
            print(f"  {col} (CV={cv:.2f}, unique={nunique})")

    print(f"\nCandidate X variables (continuous with sufficient variation):")
    for col in numeric:
        nunique = df[col].nunique()
        if nunique > 10:
            print(f"  {col} (unique={nunique})")

    print(f"\nCandidate subgroup variables (categorical with 2-5 groups):")
    for col in categorical + [c for c in numeric if df[c].nunique() <= 5]:
        n = df[col].nunique()
        if 2 <= n <= 5:
            print(f"  {col} ({n} groups)")

    if id_candidates and time_candidates:
        print(f"\nPanel data detected - consider clustering on: {id_candidates}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python profile_data.py <data_path>")
        sys.exit(1)

    path = sys.argv[1]
    if not os.path.exists(path):
        print(f"Error: File not found: {path}")
        sys.exit(1)

    os.environ['PYTHONUTF8'] = '1'
    df = load_data(path)
    profile(df)
