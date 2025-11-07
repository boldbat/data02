#!/usr/bin/env python3
"""
Convert .xlsb file to Excel (.xlsx) format
"""

import pandas as pd
import time
from datetime import datetime

def convert_xlsb_to_excel():
    """Convert .xlsb to .xlsx format"""
    
    print("🔄 CONVERTING .xlsb TO EXCEL FORMAT")
    print("=" * 50)
    
    input_file = "________.xlsb"
    output_file = "data_converted.xlsx"
    
    start_time = time.time()
    
    try:
        print(f"📖 Reading {input_file}...")
        
        # Try reading with different approaches
        df = None
        
        # Method 1: Try with pyxlsb engine
        try:
            print("  Trying with pyxlsb engine...")
            df = pd.read_excel(input_file, engine='pyxlsb')
            print(f"  ✅ Success with pyxlsb: {len(df):,} rows, {len(df.columns)} columns")
        except Exception as e:
            print(f"  ❌ pyxlsb failed: {e}")
        
        # Method 2: Try with openpyxl if pyxlsb failed
        if df is None:
            try:
                print("  Trying with openpyxl engine...")
                df = pd.read_excel(input_file, engine='openpyxl')
                print(f"  ✅ Success with openpyxl: {len(df):,} rows, {len(df.columns)} columns")
            except Exception as e:
                print(f"  ❌ openpyxl failed: {e}")
        
        if df is None:
            print("❌ Could not read the file with any engine")
            return
        
        # Show basic info
        print(f"\n📊 File Information:")
        print(f"  Rows: {len(df):,}")
        print(f"  Columns: {len(df.columns)}")
        print(f"  Column names: {list(df.columns)}")
        
        # Show first few rows to understand structure
        print(f"\n👀 First 5 rows:")
        print(df.head().to_string())
        
        # Check if we need to fix headers
        if 'Unnamed' in str(df.columns[0]):
            print(f"\n🔍 Checking for proper headers...")
            # Look for a row that might contain headers
            for i in range(min(10, len(df))):
                row_values = df.iloc[i].astype(str).tolist()
                if any('Брэнд' in str(val) or 'Барааны нэр' in str(val) for val in row_values):
                    print(f"  Found potential header at row {i}")
                    # Re-read with proper header
                    df = pd.read_excel(input_file, engine='pyxlsb', header=i)
                    print(f"  ✅ Re-loaded with header: {len(df):,} rows, {len(df.columns)} columns")
                    print(f"  New columns: {list(df.columns)}")
                    break
        
        # Convert to Excel
        print(f"\n💾 Converting to Excel format: {output_file}")
        
        # Save with progress indication for large files
        if len(df) > 100000:
            print(f"  Large file detected ({len(df):,} rows), this may take a few minutes...")
        
        df.to_excel(output_file, index=False, engine='openpyxl')
        
        # Calculate time and file sizes
        elapsed_time = time.time() - start_time
        
        import os
        input_size = os.path.getsize(input_file) / (1024 * 1024)  # MB
        output_size = os.path.getsize(output_file) / (1024 * 1024)  # MB
        
        print(f"\n🎉 CONVERSION COMPLETE!")
        print("=" * 40)
        print(f"📊 Records: {len(df):,}")
        print(f"📊 Columns: {len(df.columns)}")
        print(f"⏱️  Time: {elapsed_time:.1f} seconds")
        print(f"📁 Input size: {input_size:.1f} MB")
        print(f"📁 Output size: {output_size:.1f} MB")
        print(f"💾 Output file: {output_file}")
        
        # Show column info if Брэнд column exists
        if 'Брэнд' in df.columns:
            brand_col = df['Брэнд']
            na_values = brand_col.isna().sum()
            na_text = (brand_col.astype(str) == '#N/A').sum()
            filled = len(df) - na_values - na_text
            
            print(f"\n📈 Brand Column Status:")
            print(f"  Total records: {len(df):,}")
            print(f"  Filled brands: {filled:,}")
            print(f"  #N/A values: {na_text:,}")
            print(f"  Missing values: {na_values:,}")
            print(f"  Need filling: {na_text + na_values:,}")
        
        return output_file
        
    except Exception as e:
        print(f"❌ Error during conversion: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    convert_xlsb_to_excel()
