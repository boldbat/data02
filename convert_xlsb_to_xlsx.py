#!/usr/bin/env python3
"""
Convert ________.xlsb to Excel .xlsx format
Focus on the cosmetics data in Sheet2
"""

import pandas as pd
import time
import tempfile
import os
from datetime import datetime

def convert_xlsb_to_xlsx():
    """Convert .xlsb to .xlsx format"""
    
    print("🔄 CONVERTING .xlsb TO .xlsx FORMAT")
    print("=" * 50)
    
    input_file = "________.xlsb"
    
    start_time = time.time()
    
    try:
        # First, check all sheets
        print("📖 Reading sheet information...")
        xl_file = pd.ExcelFile(input_file, engine='pyxlsb')
        sheet_names = xl_file.sheet_names
        print(f"✅ Found {len(sheet_names)} sheets: {sheet_names}")
        
        # Focus on Sheet2 which contains cosmetics data
        target_sheet = 'Sheet2'
        print(f"\n📊 Reading {target_sheet} (cosmetics data)...")
        
        # Read the cosmetics data sheet
        df = pd.read_excel(input_file, sheet_name=target_sheet, engine='pyxlsb')
        print(f"✅ Loaded: {len(df):,} rows, {len(df.columns)} columns")
        
        # Show basic info
        print(f"\n📊 Data Information:")
        print(f"  Rows: {len(df):,}")
        print(f"  Columns: {len(df.columns)}")
        
        # Check for key cosmetics columns
        key_columns = ['Брэнд', 'Барааны нэр', 'Зориулалт', 'Марк', 'Гадаад нэр']
        found_columns = [col for col in key_columns if col in df.columns]
        print(f"  Key columns found: {found_columns}")
        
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
            
            # Show sample of records needing filling
            if na_text + na_values + empty_values > 0:
                needs_filling_mask = (brand_col.isna()) | (brand_col.astype(str) == '#N/A') | (brand_col.astype(str) == '')
                sample_count = min(5, (needs_filling_mask).sum())
                sample_na = df[needs_filling_mask].head(sample_count)
                
                print(f"\n👀 Sample records needing brand filling:")
                for i, (_, row) in enumerate(sample_na.iterrows(), 1):
                    product = str(row.get('Барааны нэр', 'N/A'))[:50]
                    foreign = str(row.get('Гадаад нэр', 'N/A'))[:40]
                    current_brand = str(row.get('Брэнд', 'N/A'))
                    print(f"  {i}. Product: {product}")
                    print(f"     Foreign: {foreign}")
                    print(f"     Brand: {current_brand}")
        
        # Save to temp directory first (due to permission issues)
        temp_dir = tempfile.gettempdir()
        temp_file = os.path.join(temp_dir, 'cosmetics_data.xlsx')
        
        print(f"\n💾 Converting to Excel format...")
        print(f"  Saving to: {temp_file}")
        
        # Estimate time for large files
        if len(df) > 100000:
            estimated_minutes = len(df) / 50000  # Rough estimate
            print(f"  Large dataset ({len(df):,} rows)")
            print(f"  Estimated time: {estimated_minutes:.1f} minutes")
        
        # Save to Excel with multiple sheets if needed
        with pd.ExcelWriter(temp_file, engine='openpyxl') as writer:
            # Save the main cosmetics data
            df.to_excel(writer, sheet_name='Cosmetics_Data', index=False)
            
            # If there are other interesting sheets, save them too
            for sheet_name in sheet_names:
                if sheet_name != target_sheet:
                    try:
                        # Read a sample to check if it's worth including
                        sample_df = pd.read_excel(input_file, sheet_name=sheet_name, engine='pyxlsb', nrows=100)
                        if len(sample_df.columns) > 1 and len(sample_df) > 0:
                            # Read full sheet if it looks useful
                            full_df = pd.read_excel(input_file, sheet_name=sheet_name, engine='pyxlsb')
                            if len(full_df) < 1000000:  # Don't include massive sheets
                                sheet_name_clean = sheet_name.replace('/', '_').replace('\\', '_')[:31]  # Excel sheet name limits
                                full_df.to_excel(writer, sheet_name=sheet_name_clean, index=False)
                                print(f"  Added sheet: {sheet_name_clean} ({len(full_df):,} rows)")
                    except Exception as e:
                        print(f"  Skipped sheet {sheet_name}: {e}")
        
        # Calculate conversion time and file sizes
        elapsed_time = time.time() - start_time
        
        input_size = os.path.getsize(input_file) / (1024 * 1024)  # MB
        output_size = os.path.getsize(temp_file) / (1024 * 1024)  # MB
        
        print(f"\n🎉 CONVERSION COMPLETE!")
        print("=" * 40)
        print(f"📊 Main data: {len(df):,} rows, {len(df.columns)} columns")
        print(f"⏱️  Time: {elapsed_time:.1f} seconds ({elapsed_time/60:.1f} minutes)")
        print(f"📁 Input size: {input_size:.1f} MB")
        print(f"📁 Output size: {output_size:.1f} MB")
        print(f"📍 Excel file location: {temp_file}")
        
        # Try to copy to current directory
        try:
            current_file = "cosmetics_data.xlsx"
            import shutil
            shutil.copy2(temp_file, current_file)
            print(f"✅ Also saved to current directory: {current_file}")
        except Exception as copy_error:
            print(f"⚠️  Could not copy to current directory: {copy_error}")
            print(f"📍 File available at: {temp_file}")
        
        if 'Брэнд' in df.columns and na_text + na_values + empty_values > 0:
            print(f"\n🚀 Ready for brand filling process!")
            print(f"   Use this file with your brand filling script")
        
        return temp_file, df
        
    except Exception as e:
        print(f"❌ Error during conversion: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    convert_xlsb_to_xlsx()
