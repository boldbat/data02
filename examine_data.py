#!/usr/bin/env python3
"""
Examine the structure of Import 202201_03.xlsx
"""

import pandas as pd
import warnings
warnings.filterwarnings('ignore')

def examine_data():
    try:
        print("Loading Excel file...")
        # First, just get column names
        excel_file = pd.ExcelFile('Import 202201_03.xlsx')
        print(f"Available sheets: {excel_file.sheet_names}")

        # Load just the header to see columns
        df_header = pd.read_excel('Import 202201_03.xlsx', sheet_name='2022.01-03', nrows=0)
        print(f'\nTotal columns: {len(df_header.columns)}')

        print('\nAll columns in the dataset:')
        for i, col in enumerate(df_header.columns):
            print(f'{i+1:2d}. {col}')

        print('\nLooking for key columns:')
        key_cols = ['Код4', 'Ангилал', 'Брэнд', 'Марк']
        available_cols = []

        for col in key_cols:
            if col in df_header.columns:
                available_cols.append(col)
                print(f'✓ Found: {col}')
            else:
                print(f'✗ Missing: {col}')

        # Look for similar column names
        print('\nColumns containing "код", "марк", "брэнд", or "ангилал":')
        for col in df_header.columns:
            col_lower = col.lower()
            if any(keyword in col_lower for keyword in ['код', 'марк', 'брэнд', 'ангилал']):
                print(f'  - {col}')

        # Now load a small sample of actual data
        print("\nLoading sample data...")
        df_sample = pd.read_excel('Import 202201_03.xlsx', sheet_name='2022.01-03', nrows=5)
        print(f'Sample dataset shape: {df_sample.shape}')

        if available_cols:
            print(f'\nSample data from available key columns:')
            sample_df = df_sample[available_cols]
            print(sample_df.to_string())

    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    examine_data()
