#!/usr/bin/env python3
"""
Convert .xlsb file to Excel format via temp directory
"""

import pandas as pd
import time
import tempfile
import os
from datetime import datetime

def convert_xlsb_to_excel():
    """Convert .xlsb to .xlsx format via temp directory"""
    
    print("🔄 CONVERTING .xlsb TO EXCEL FORMAT")
    print("=" * 50)
    
    input_file = "________.xlsb"
    
    start_time = time.time()
    
    try:
        print(f"📖 Reading {input_file}...")
        
        # Read the .xlsb file
        df = pd.read_excel(input_file, engine='pyxlsb')
        print(f"✅ Loaded: {len(df):,} rows, {len(df.columns)} columns")
        
        # Show basic info
        print(f"\n📊 File Information:")
        print(f"  Rows: {len(df):,}")
        print(f"  Columns: {len(df.columns)}")
        print(f"  Column names: {list(df.columns)}")
        
        # Check if we need to find proper headers
        if 'Unnamed' in str(df.columns[0]):
            print(f"\n🔍 Looking for proper headers...")
            # Check first 20 rows for headers
            for i in range(min(20, len(df))):
                row_values = df.iloc[i].astype(str).tolist()
                if any('Брэнд' in str(val) or 'Барааны нэр' in str(val) for val in row_values):
                    print(f"  Found header at row {i}: {row_values}")
                    # Re-read with proper header
                    df = pd.read_excel(input_file, engine='pyxlsb', header=i)
                    print(f"  ✅ Re-loaded: {len(df):,} rows, {len(df.columns)} columns")
                    print(f"  New columns: {list(df.columns)}")
                    break
        
        # Save to temp directory first
        temp_dir = tempfile.gettempdir()
        temp_file = os.path.join(temp_dir, 'data_converted.xlsx')
        
        print(f"\n💾 Converting to Excel format...")
        print(f"  Temp location: {temp_file}")
        
        if len(df) > 100000:
            print(f"  Large file ({len(df):,} rows), this may take several minutes...")
        
        # Save to temp
        df.to_excel(temp_file, index=False, engine='openpyxl')
        
        # Calculate time and sizes
        elapsed_time = time.time() - start_time
        
        input_size = os.path.getsize(input_file) / (1024 * 1024)  # MB
        output_size = os.path.getsize(temp_file) / (1024 * 1024)  # MB
        
        print(f"\n🎉 CONVERSION COMPLETE!")
        print("=" * 40)
        print(f"📊 Records: {len(df):,}")
        print(f"📊 Columns: {len(df.columns)}")
        print(f"⏱️  Time: {elapsed_time:.1f} seconds ({elapsed_time/60:.1f} minutes)")
        print(f"📁 Input size: {input_size:.1f} MB")
        print(f"📁 Output size: {output_size:.1f} MB")
        print(f"📍 Excel file location: {temp_file}")
        
        # Show column info if Брэнд column exists
        if 'Брэнд' in df.columns:
            brand_col = df['Брэнд']
            na_values = brand_col.isna().sum()
            na_text = (brand_col.astype(str) == '#N/A').sum()
            empty_values = (brand_col.astype(str) == '').sum()
            filled = len(df) - na_values - na_text - empty_values
            
            print(f"\n📈 Brand Column Analysis:")
            print(f"  Total records: {len(df):,}")
            print(f"  Filled brands: {filled:,}")
            print(f"  #N/A values: {na_text:,}")
            print(f"  NaN values: {na_values:,}")
            print(f"  Empty values: {empty_values:,}")
            print(f"  Need filling: {na_text + na_values + empty_values:,}")
            
            if na_text + na_values + empty_values > 0:
                print(f"\n✅ Ready for brand filling process!")
        else:
            print(f"\n⚠️  No 'Брэнд' column found. Available columns:")
            for i, col in enumerate(df.columns, 1):
                print(f"    {i}. {col}")
        
        return temp_file, df
        
    except Exception as e:
        print(f"❌ Error during conversion: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    convert_xlsb_to_excel()
