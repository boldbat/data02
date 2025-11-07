#!/usr/bin/env python3
"""
Analyze the .xlsb file structure and #N/A values
"""

import pandas as pd
import numpy as np

def analyze_xlsb_file():
    """Analyze the .xlsb file"""
    
    print("📖 Analyzing ________.xlsb file...")
    
    try:
        # Try different engines
        engines = ['pyxlsb', 'openpyxl']
        df = None
        
        for engine in engines:
            try:
                print(f"Trying engine: {engine}")
                df = pd.read_excel('________.xlsb', engine=engine)
                print(f"✅ Successfully read with {engine}")
                break
            except Exception as e:
                print(f"❌ Failed with {engine}: {e}")
                continue
        
        if df is None:
            print("❌ Could not read the file with any engine")
            return
        
        print(f"✅ Loaded {len(df):,} rows and {len(df.columns)} columns")
        print(f"Columns: {list(df.columns)}")
        
        # Check for Брэнд column and #N/A values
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
            
            # Show sample of records needing filling
            needs_filling_mask = (brand_col.isna()) | (brand_col.astype(str) == '#N/A') | (brand_col.astype(str) == '')
            sample_na = df[needs_filling_mask].head(10)
            
            print(f"\n👀 Sample records needing brand filling:")
            for i, (_, row) in enumerate(sample_na.iterrows(), 1):
                product = str(row.get('Барааны нэр', 'N/A'))[:40]
                foreign = str(row.get('Гадаад нэр', 'N/A'))[:30]
                current_brand = str(row.get('Брэнд', 'N/A'))
                print(f"  {i:2d}. {product:<42} | {foreign:<32} | {current_brand}")
            
            # Show existing brands
            filled_brands = df[~needs_filling_mask]['Брэнд'].value_counts().head(10)
            if len(filled_brands) > 0:
                print(f"\n📈 Existing brands (top 10):")
                for brand, count in filled_brands.items():
                    print(f"  {brand}: {count} records")
            
        else:
            print("❌ Брэнд column not found")
            print(f"Available columns: {list(df.columns)}")
        
        return df
        
    except Exception as e:
        print(f"❌ Error analyzing file: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    analyze_xlsb_file()
