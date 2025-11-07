#!/usr/bin/env python3
"""
Simple CSV to Excel converter
"""

import pandas as pd
import tempfile
import os

def convert_csv_to_excel():
    """Convert CSV to Excel"""
    
    print("🔄 Converting CSV to Excel...")
    
    try:
        # Read the CSV file
        print("📖 Reading CSV file...")
        df = pd.read_csv('cos_AI_brands_filled.csv', encoding='utf-8')
        print(f"✅ Loaded {len(df)} rows and {len(df.columns)} columns")
        
        # Show brand statistics
        brand_col = 'Брэнд'
        if brand_col in df.columns:
            filled_brands = df[brand_col].notna().sum()
            print(f"📊 Brands filled: {filled_brands}/{len(df)} ({(filled_brands/len(df))*100:.1f}%)")
        
        # Try to save to temp directory first
        temp_dir = tempfile.gettempdir()
        temp_excel = os.path.join(temp_dir, 'cos_AI_brands_filled.xlsx')
        
        print(f"💾 Saving to temp directory: {temp_excel}")
        df.to_excel(temp_excel, index=False, engine='openpyxl')
        print("✅ Successfully saved to temp directory")
        
        # Try to copy to current directory
        try:
            import shutil
            current_excel = 'cos_AI_brands_filled.xlsx'
            shutil.copy2(temp_excel, current_excel)
            print(f"✅ Successfully copied to current directory: {current_excel}")
            
            # Verify the file
            df_verify = pd.read_excel(current_excel, engine='openpyxl')
            print(f"✅ Verified Excel file: {len(df_verify)} rows")
            
        except Exception as copy_error:
            print(f"❌ Could not copy to current directory: {copy_error}")
            print(f"📍 Excel file is available at: {temp_excel}")
        
        print("🎉 Conversion complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    convert_csv_to_excel()
