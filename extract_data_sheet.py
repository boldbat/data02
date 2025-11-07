#!/usr/bin/env python3
"""
Extract only the 'data' sheet from ________.xlsb and convert to Excel
"""

import pandas as pd
import time
import tempfile
import os

def extract_data_sheet():
    """Extract only the data sheet"""
    
    print("📊 EXTRACTING 'data' SHEET TO EXCEL")
    print("=" * 50)
    
    input_file = "________.xlsb"
    
    start_time = time.time()
    
    try:
        # Read only the 'data' sheet
        print("📖 Reading 'data' sheet...")
        df = pd.read_excel(input_file, sheet_name='data', engine='pyxlsb')
        print(f"✅ Loaded: {len(df):,} rows, {len(df.columns)} columns")
        
        # Show basic info
        print(f"\n📊 Data Sheet Information:")
        print(f"  Rows: {len(df):,}")
        print(f"  Columns: {len(df.columns)}")
        print(f"  Column names: {list(df.columns)}")
        
        # Show first few rows
        print(f"\n👀 First 5 rows:")
        print(df.head().to_string())
        
        # Check for cosmetics-related columns
        cosmetics_keywords = ['Брэнд', 'Барааны нэр', 'Зориулалт', 'Марк', 'Гадаад нэр']
        found_columns = [col for col in cosmetics_keywords if col in df.columns]
        
        if found_columns:
            print(f"\n🎯 Found cosmetics columns: {found_columns}")
            
            # Analyze brand column if it exists
            if 'Брэнд' in df.columns:
                brand_col = df['Брэнд']
                total_records = len(df)
                
                # Count different types of missing values
                na_values = brand_col.isna().sum()
                na_text = (brand_col.astype(str) == '#N/A').sum()
                empty_values = (brand_col.astype(str) == '').sum()
                filled_values = total_records - na_values - na_text - empty_values
                
                print(f"\n📈 Brand Column Analysis:")
                print(f"  Total records: {total_records:,}")
                print(f"  Filled brands: {filled_values:,}")
                print(f"  #N/A values: {na_text:,}")
                print(f"  NaN values: {na_values:,}")
                print(f"  Empty values: {empty_values:,}")
                print(f"  Need filling: {na_text + na_values + empty_values:,}")
        
        # Save to temp directory
        temp_dir = tempfile.gettempdir()
        temp_file = os.path.join(temp_dir, 'data_sheet.xlsx')
        
        print(f"\n💾 Converting to Excel format...")
        print(f"  Saving to: {temp_file}")
        
        # Estimate time for large files
        if len(df) > 100000:
            estimated_minutes = len(df) / 50000
            print(f"  Large dataset ({len(df):,} rows)")
            print(f"  Estimated time: {estimated_minutes:.1f} minutes")
        
        # Save to Excel
        df.to_excel(temp_file, index=False, engine='openpyxl')
        
        # Calculate time and file sizes
        elapsed_time = time.time() - start_time
        
        input_size = os.path.getsize(input_file) / (1024 * 1024)  # MB
        output_size = os.path.getsize(temp_file) / (1024 * 1024)  # MB
        
        print(f"\n🎉 CONVERSION COMPLETE!")
        print("=" * 40)
        print(f"📊 Records: {len(df):,}")
        print(f"📊 Columns: {len(df.columns)}")
        print(f"⏱️  Time: {elapsed_time:.1f} seconds")
        print(f"📁 Input size: {input_size:.1f} MB")
        print(f"📁 Output size: {output_size:.1f} MB")
        print(f"📍 Excel file: {temp_file}")
        
        # Try to copy to current directory
        try:
            current_file = "data_sheet.xlsx"
            import shutil
            shutil.copy2(temp_file, current_file)
            print(f"✅ Also saved to: {current_file}")
        except Exception as copy_error:
            print(f"⚠️  Could not copy to current directory: {copy_error}")
        
        return temp_file, df
        
    except Exception as e:
        print(f"❌ Error extracting data sheet: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    extract_data_sheet()
