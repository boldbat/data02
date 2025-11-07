#!/usr/bin/env python3
"""
Check why NaN values are being saved as 0x2a
"""

import pandas as pd
import numpy as np

def check_nan_issue():
    """Check the NaN issue in the data"""
    
    print("🔍 CHECKING NaN ISSUE")
    print("=" * 40)
    
    # Check the original data
    original_file = r"C:\Users\User\AppData\Local\Temp\data_sheet.xlsx"
    
    try:
        df = pd.read_excel(original_file, engine='openpyxl')
        print(f"✅ Loaded original data: {len(df):,} records")
        
        # Check the brand column
        brand_col = df['Брэнд']
        
        print(f"\n📊 Brand Column Analysis:")
        print(f"  Total records: {len(df):,}")
        
        # Check different types of values
        na_values = brand_col.isna().sum()
        print(f"  NaN values: {na_values:,}")
        
        # Check for 0x2a values
        ox2a_values = (brand_col == '0x2a').sum()
        print(f"  0x2a values: {ox2a_values:,}")
        
        # Check unique values in brand column
        unique_brands = brand_col.value_counts()
        print(f"\n📈 Top 10 brand values:")
        for brand, count in unique_brands.head(10).items():
            print(f"  {brand}: {count:,} records")
        
        # Check what 0x2a represents
        if ox2a_values > 0:
            print(f"\n🔍 Sample records with 0x2a:")
            ox2a_records = df[brand_col == '0x2a'].head(5)
            for i, (_, row) in enumerate(ox2a_records.iterrows(), 1):
                product = str(row['Барааны нэр'])[:40]
                foreign = str(row['Гадаад нэр'])[:30]
                print(f"  {i}. {product} | {foreign}")
        
        # Check what the actual NaN values look like
        if na_values > 0:
            print(f"\n🔍 Sample records with NaN:")
            nan_records = df[brand_col.isna()].head(5)
            for i, (_, row) in enumerate(nan_records.iterrows(), 1):
                product = str(row['Барааны нэр'])[:40]
                foreign = str(row['Гадаад нэр'])[:30]
                print(f"  {i}. {product} | {foreign}")
        
        # Check the data types
        print(f"\n📋 Data type info:")
        print(f"  Brand column dtype: {brand_col.dtype}")
        print(f"  Brand column type: {type(brand_col.iloc[0])}")
        
        # Check if 0x2a is a hex representation
        try:
            hex_value = int('0x2a', 16)
            print(f"  0x2a as decimal: {hex_value}")
            print(f"  0x2a as ASCII: {chr(hex_value)}")
        except:
            print(f"  0x2a is not a valid hex")
        
        return df
        
    except Exception as e:
        print(f"❌ Error checking data: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    check_nan_issue()
