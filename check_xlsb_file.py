#!/usr/bin/env python3
"""
Check the ________.xlsb file structure and contents
"""

import pandas as pd
import numpy as np

def check_xlsb_file():
    """Check the .xlsb file"""
    
    print("📖 CHECKING ________.xlsb FILE")
    print("=" * 50)
    
    file_path = "________.xlsb"
    
    try:
        # First, read without headers to see raw structure
        print("🔍 Reading raw structure...")
        df_raw = pd.read_excel(file_path, engine='pyxlsb', header=None)
        print(f"✅ Raw data: {len(df_raw):,} rows, {len(df_raw.columns)} columns")
        
        # Show first 20 rows to understand structure
        print(f"\n👀 First 20 rows (raw):")
        for i in range(min(20, len(df_raw))):
            row_values = [str(val) if pd.notna(val) else 'NaN' for val in df_raw.iloc[i]]
            non_nan_values = [val for val in row_values if val != 'NaN']
            if non_nan_values:  # Only show rows with data
                print(f"Row {i:2d}: {non_nan_values}")
        
        # Look for potential header rows
        print(f"\n🔍 Searching for header rows...")
        header_keywords = ['Брэнд', 'Барааны нэр', 'Зориулалт', 'Марк', 'Гадаад нэр', 'Brand', 'Product']
        
        header_row = None
        for i in range(min(50, len(df_raw))):
            row_str = ' '.join([str(val) for val in df_raw.iloc[i] if pd.notna(val)])
            
            # Check if this row contains header keywords
            found_keywords = [keyword for keyword in header_keywords if keyword in row_str]
            if found_keywords:
                print(f"🎯 Potential header at row {i}: {found_keywords}")
                print(f"    Full row: {[str(val) for val in df_raw.iloc[i] if pd.notna(val)]}")
                header_row = i
                break
        
        # If header found, read with proper header
        if header_row is not None:
            print(f"\n📊 Reading with header at row {header_row}...")
            df = pd.read_excel(file_path, engine='pyxlsb', header=header_row)
            print(f"✅ Data with headers: {len(df):,} rows, {len(df.columns)} columns")
            print(f"Columns: {list(df.columns)}")
            
            # Show sample data
            print(f"\n👀 Sample data (first 5 rows):")
            print(df.head().to_string())
            
            # Check for Брэнд column specifically
            if 'Брэнд' in df.columns:
                print(f"\n🎉 Found 'Брэнд' column!")
                brand_col = df['Брэнд']
                
                # Analyze brand column
                total_records = len(df)
                na_values = brand_col.isna().sum()
                na_text = (brand_col.astype(str) == '#N/A').sum()
                empty_values = (brand_col.astype(str) == '').sum()
                filled_values = total_records - na_values - na_text - empty_values
                
                print(f"\n📊 Brand Column Analysis:")
                print(f"  Total records: {total_records:,}")
                print(f"  Filled brands: {filled_values:,}")
                print(f"  #N/A values: {na_text:,}")
                print(f"  NaN values: {na_values:,}")
                print(f"  Empty values: {empty_values:,}")
                print(f"  Need filling: {na_text + na_values + empty_values:,}")
                
                # Show sample of records needing filling
                if na_text + na_values + empty_values > 0:
                    needs_filling_mask = (brand_col.isna()) | (brand_col.astype(str) == '#N/A') | (brand_col.astype(str) == '')
                    sample_na = df[needs_filling_mask].head(10)
                    
                    print(f"\n👀 Sample records needing brand filling:")
                    for i, (_, row) in enumerate(sample_na.iterrows(), 1):
                        product = str(row.get('Барааны нэр', 'N/A'))[:50]
                        foreign = str(row.get('Гадаад нэр', 'N/A'))[:40]
                        current_brand = str(row.get('Брэнд', 'N/A'))
                        print(f"  {i:2d}. Product: {product}")
                        print(f"      Foreign: {foreign}")
                        print(f"      Brand: {current_brand}")
                        print()
                
                # Show existing brands
                filled_brands = df[~(brand_col.isna() | (brand_col.astype(str) == '#N/A') | (brand_col.astype(str) == ''))]['Брэнд'].value_counts().head(10)
                if len(filled_brands) > 0:
                    print(f"\n📈 Existing brands (top 10):")
                    for brand, count in filled_brands.items():
                        print(f"  {brand}: {count:,} records")
                
                return df
            else:
                print(f"\n❌ 'Брэнд' column not found in headers")
                print(f"Available columns: {list(df.columns)}")
                return df
        else:
            print(f"\n❌ No header row found with expected keywords")
            print(f"File appears to contain {len(df_raw):,} rows of data")
            return df_raw
            
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    check_xlsb_file()
