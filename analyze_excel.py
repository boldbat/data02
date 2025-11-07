#!/usr/bin/env python3
"""
Excel Data Analysis Script
Analyzes two Excel files: 2023.xlsx and Import 202201_03.xlsx
"""

import pandas as pd
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

def get_excel_info(filepath):
    """Get basic info about Excel file without loading all data"""
    try:
        excel_file = pd.ExcelFile(filepath)
        print(f"\n=== {filepath} ===")
        print(f"Available sheets: {excel_file.sheet_names}")

        sheet_info = {}
        for sheet_name in excel_file.sheet_names:
            try:
                # Read just first few rows to get structure
                df_sample = pd.read_excel(filepath, sheet_name=sheet_name, nrows=5)
                sheet_info[sheet_name] = {
                    'columns': list(df_sample.columns),
                    'column_count': len(df_sample.columns)
                }
                print(f"\nSheet '{sheet_name}':")
                print(f"  Columns ({len(df_sample.columns)}): {list(df_sample.columns)[:10]}{'...' if len(df_sample.columns) > 10 else ''}")
            except Exception as e:
                print(f"  Error reading sheet '{sheet_name}': {e}")
                sheet_info[sheet_name] = {'error': str(e)}

        return sheet_info
    except Exception as e:
        print(f"Error loading {filepath}: {e}")
        return None

def load_sheet_sample(filepath, sheet_name, nrows=10):
    """Load a sample of data from a specific sheet"""
    try:
        df = pd.read_excel(filepath, sheet_name=sheet_name, nrows=nrows)
        return df
    except Exception as e:
        print(f"Error loading sheet {sheet_name} from {filepath}: {e}")
        return None

def analyze_dataframe(df, name):
    """Perform basic analysis on a dataframe"""
    print(f"\n=== Analysis for {name} ===")
    
    # Basic info
    print(f"Shape: {df.shape}")
    print(f"Data types:\n{df.dtypes}")
    
    # Missing values
    missing = df.isnull().sum()
    if missing.sum() > 0:
        print(f"\nMissing values:\n{missing[missing > 0]}")
    else:
        print("\nNo missing values found")
    
    # Numeric columns summary
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        print(f"\nNumeric columns summary:")
        print(df[numeric_cols].describe())
    
    # First few rows
    print(f"\nFirst 5 rows:")
    print(df.head())
    
    return {
        'shape': df.shape,
        'columns': list(df.columns),
        'dtypes': df.dtypes.to_dict(),
        'missing_values': missing.to_dict(),
        'numeric_summary': df[numeric_cols].describe().to_dict() if len(numeric_cols) > 0 else None
    }

def compare_datasets():
    """Compare the two main datasets"""
    print("\n" + "="*80)
    print("DETAILED COMPARISON ANALYSIS")
    print("="*80)

    # Load main data sheets
    df_2023 = load_sheet_sample("2023.xlsx", "Data", nrows=1000)  # Load more rows for analysis
    df_2022 = load_sheet_sample("Import 202201_03.xlsx", "2022.01-03", nrows=1000)

    if df_2023 is None or df_2022 is None:
        print("Could not load main data sheets for comparison")
        return

    print(f"\n2023 Data Shape: {df_2023.shape}")
    print(f"2022 Data Shape: {df_2022.shape}")

    # Compare columns
    cols_2023 = set(df_2023.columns)
    cols_2022 = set(df_2022.columns)

    common_cols = cols_2023.intersection(cols_2022)
    only_2023 = cols_2023 - cols_2022
    only_2022 = cols_2022 - cols_2023

    print(f"\nColumn Comparison:")
    print(f"  Common columns: {len(common_cols)}")
    print(f"  Only in 2023: {len(only_2023)}")
    print(f"  Only in 2022: {len(only_2022)}")

    if only_2023:
        print(f"\n  Columns only in 2023: {list(only_2023)[:10]}{'...' if len(only_2023) > 10 else ''}")
    if only_2022:
        print(f"  Columns only in 2022: {list(only_2022)[:10]}{'...' if len(only_2022) > 10 else ''}")

    # Analyze key fields
    key_fields = ['Экспорт/Импорт', 'Хүлээн авагч', 'Он', 'Сар', 'Country']

    print(f"\nKey Field Analysis:")
    for field in key_fields:
        if field in df_2023.columns and field in df_2022.columns:
            print(f"\n  {field}:")
            print(f"    2023 unique values: {df_2023[field].nunique()}")
            print(f"    2022 unique values: {df_2022[field].nunique()}")

            # Show top values
            if df_2023[field].dtype == 'object':
                print(f"    2023 top values: {df_2023[field].value_counts().head(3).to_dict()}")
                print(f"    2022 top values: {df_2022[field].value_counts().head(3).to_dict()}")

def main():
    """Main analysis function"""
    print("Excel Data Analysis")
    print("=" * 50)

    # File paths
    file1 = "2023.xlsx"
    file2 = "Import 202201_03.xlsx"

    # Get basic info about both files
    print("\n" + "="*80)
    print("BASIC FILE INFORMATION")
    print("="*80)

    info1 = get_excel_info(file1)
    info2 = get_excel_info(file2)

    if info1 is None or info2 is None:
        print("Failed to load one or both Excel files")
        return

    # Show sample data from key sheets
    print("\n" + "="*80)
    print("SAMPLE DATA FROM KEY SHEETS")
    print("="*80)

    # Sample from 2023.xlsx - Data sheet (seems to be the main data)
    if 'Data' in info1:
        print(f"\n--- Sample from 2023.xlsx - Data sheet ---")
        sample_data = load_sheet_sample(file1, 'Data', nrows=3)
        if sample_data is not None:
            print(f"Shape: {sample_data.shape}")
            print("Sample data:")
            print(sample_data.head())

    # Sample from Import 202201_03.xlsx
    for sheet_name in info2.keys():
        if 'error' not in info2[sheet_name]:
            print(f"\n--- Sample from Import 202201_03.xlsx - {sheet_name} sheet ---")
            sample_data = load_sheet_sample(file2, sheet_name, nrows=3)
            if sample_data is not None:
                print(f"Shape: {sample_data.shape}")
                print("Sample data:")
                print(sample_data.head())
            break  # Just show first valid sheet

    # Detailed comparison
    compare_datasets()

    return info1, info2

if __name__ == "__main__":
    info1, info2 = main()
