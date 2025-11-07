#!/usr/bin/env python3
"""
Examine the first rows of the .xlsb file to find headers
"""

import pandas as pd
import numpy as np

def examine_xlsb_rows():
    """Examine the first rows of the .xlsb file"""
    
    print("🔍 EXAMINING .xlsb FILE STRUCTURE")
    print("=" * 50)
    
    input_file = "________.xlsb"
    
    try:
        # Read raw data without headers
        print(f"📖 Reading {input_file} without headers...")
        df_raw = pd.read_excel(input_file, engine='pyxlsb', header=None)
        print(f"✅ Loaded: {len(df_raw):,} rows, {len(df_raw.columns)} columns")
        
        # Examine first 30 rows in detail
        print(f"\n👀 Examining first 30 rows for potential headers:")
        for i in range(min(30, len(df_raw))):
            row = df_raw.iloc[i].astype(str)
            
            # Check if this row has potential header values
            potential_headers = ['Брэнд', 'Барааны нэр', 'Зориулалт', 'Марк', 'Гадаад нэр']
            has_potential = any(any(header in val for val in row) for header in potential_headers)
            
            # Print row with indicator if it might be a header
            header_indicator = "⭐ POTENTIAL HEADER" if has_potential else ""
            print(f"\nRow {i}: {header_indicator}")
            for j, val in enumerate(row):
                if val != 'nan':
                    print(f"  Column {j}: {val}")
            
            # If potential header found, try reading with this header
            if has_potential:
                print(f"\n✅ Found potential header at row {i}")
                print(f"Trying to read with header at row {i}...")
                
                try:
                    df = pd.read_excel(input_file, engine='pyxlsb', header=i)
                    print(f"  Columns: {list(df.columns)}")
                    
                    # Check if Брэнд column exists
                    if 'Брэнд' in df.columns:
                        print(f"  ✅ 'Брэнд' column found!")
                        
                        # Check for #N/A values
                        brand_col = df['Брэнд']
                        na_values = brand_col.isna().sum()
                        na_text = (brand_col.astype(str) == '#N/A').sum()
                        empty_values = (brand_col.astype(str) == '').sum()
                        filled = len(df) - na_values - na_text - empty_values
                        
                        print(f"\n📊 Brand Column Analysis:")
                        print(f"  Total records: {len(df):,}")
                        print(f"  Filled brands: {filled:,}")
                        print(f"  #N/A values: {na_text:,}")
                        print(f"  NaN values: {na_values:,}")
                        print(f"  Empty values: {empty_values:,}")
                        print(f"  Need filling: {na_text + na_values + empty_values:,}")
                        
                        # Show sample of records needing filling
                        needs_filling_mask = (brand_col.isna()) | (brand_col.astype(str) == '#N/A') | (brand_col.astype(str) == '')
                        sample_na = df[needs_filling_mask].head(5)
                        
                        print(f"\n👀 Sample records needing brand filling:")
                        for i, (_, row) in enumerate(sample_na.iterrows(), 1):
                            product = str(row.get('Барааны нэр', 'N/A'))[:40]
                            foreign = str(row.get('Гадаад нэр', 'N/A'))[:30]
                            current_brand = str(row.get('Брэнд', 'N/A'))
                            print(f"  {i}. {product} | {foreign} | {current_brand}")
                        
                        return df, i
                except Exception as e:
                    print(f"  ❌ Error reading with header at row {i}: {e}")
        
        print("\n❌ Could not find a proper header row with 'Брэнд' column")
        return None, None
        
    except Exception as e:
        print(f"❌ Error examining file: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    examine_xlsb_rows()
