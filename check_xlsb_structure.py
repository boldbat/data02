#!/usr/bin/env python3
"""
Check the structure of the .xlsb file
"""

import pandas as pd
import numpy as np

def check_xlsb_structure():
    """Check the structure of the .xlsb file"""
    
    print("📖 Checking ________.xlsb file structure...")
    
    try:
        # Read with header=None to see raw structure
        df_raw = pd.read_excel('________.xlsb', engine='pyxlsb', header=None)
        print(f"✅ Raw data loaded: {len(df_raw):,} rows and {len(df_raw.columns)} columns")
        
        # Show first few rows
        print(f"\n👀 First 10 rows:")
        print(df_raw.head(10).to_string())
        
        # Try to find the header row
        print(f"\n🔍 Looking for header row...")
        for i in range(min(20, len(df_raw))):
            row_values = df_raw.iloc[i].astype(str).tolist()
            if any('Брэнд' in str(val) for val in row_values):
                print(f"Found potential header at row {i}: {row_values}")
                
                # Try reading with this header
                df = pd.read_excel('________.xlsb', engine='pyxlsb', header=i)
                print(f"✅ Data with header at row {i}: {len(df):,} rows and {len(df.columns)} columns")
                print(f"Columns: {list(df.columns)}")
                
                # Check for Брэнд column
                if 'Брэнд' in df.columns:
                    brand_col = df['Брэнд']
                    total_records = len(df)
                    
                    # Count different types of missing values
                    na_values = brand_col.isna().sum()
                    na_text = (brand_col.astype(str) == '#N/A').sum()
                    empty_values = (brand_col.astype(str) == '').sum()
                    filled_values = total_records - na_values - na_text - empty_values
                    
                    print(f"\n📊 Brand Column Analysis:")
                    print(f"  Total records: {total_records:,}")
                    print(f"  #N/A values: {na_text:,}")
                    print(f"  NaN values: {na_values:,}")
                    print(f"  Empty values: {empty_values:,}")
                    print(f"  Filled values: {filled_values:,}")
                    print(f"  Need filling: {na_text + na_values + empty_values:,}")
                    
                    return df, i
                break
        
        print("❌ Could not find Брэнд column in any header row")
        return None, None
        
    except Exception as e:
        print(f"❌ Error checking file structure: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    check_xlsb_structure()
