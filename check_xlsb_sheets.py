#!/usr/bin/env python3
"""
Check all sheets in the ________.xlsb file
"""

import pandas as pd
import numpy as np

def check_xlsb_sheets():
    """Check all sheets in the .xlsb file"""
    
    print("📖 CHECKING ALL SHEETS IN ________.xlsb")
    print("=" * 50)
    
    file_path = "________.xlsb"
    
    try:
        # Get all sheet names
        print("🔍 Getting sheet names...")
        xl_file = pd.ExcelFile(file_path, engine='pyxlsb')
        sheet_names = xl_file.sheet_names
        print(f"✅ Found {len(sheet_names)} sheets: {sheet_names}")
        
        # Check each sheet
        for i, sheet_name in enumerate(sheet_names):
            print(f"\n📊 SHEET {i+1}: '{sheet_name}'")
            print("-" * 40)
            
            try:
                # Read first few rows to understand structure
                df = pd.read_excel(file_path, sheet_name=sheet_name, engine='pyxlsb', nrows=20)
                print(f"✅ Loaded sample: {len(df)} rows, {len(df.columns)} columns")
                print(f"Columns: {list(df.columns)}")
                
                # Show first few rows
                print(f"\n👀 First 5 rows:")
                print(df.head().to_string())
                
                # Check for cosmetics-related keywords
                cosmetics_keywords = ['Брэнд', 'Барааны нэр', 'Зориулалт', 'Марк', 'Гадаад нэр', 'шампунь', 'саван', 'тос']
                
                # Check in column names
                found_in_columns = [keyword for keyword in cosmetics_keywords if any(keyword.lower() in str(col).lower() for col in df.columns)]
                if found_in_columns:
                    print(f"🎯 Found cosmetics keywords in columns: {found_in_columns}")
                
                # Check in data
                all_text = ' '.join([str(val) for val in df.values.flatten() if pd.notna(val)])
                found_in_data = [keyword for keyword in cosmetics_keywords if keyword.lower() in all_text.lower()]
                if found_in_data:
                    print(f"🎯 Found cosmetics keywords in data: {found_in_data}")
                
                # If this looks like cosmetics data, read the full sheet
                if found_in_columns or found_in_data:
                    print(f"\n🎉 This sheet appears to contain cosmetics data!")
                    
                    # Read full sheet
                    df_full = pd.read_excel(file_path, sheet_name=sheet_name, engine='pyxlsb')
                    print(f"✅ Full sheet: {len(df_full):,} rows, {len(df_full.columns)} columns")
                    
                    # Look for header row if needed
                    if 'Unnamed' in str(df_full.columns[0]):
                        print(f"🔍 Looking for proper headers...")
                        for j in range(min(20, len(df_full))):
                            row_str = ' '.join([str(val) for val in df_full.iloc[j] if pd.notna(val)])
                            if any(keyword in row_str for keyword in ['Брэнд', 'Барааны нэр']):
                                print(f"Found header at row {j}")
                                df_full = pd.read_excel(file_path, sheet_name=sheet_name, engine='pyxlsb', header=j)
                                print(f"New columns: {list(df_full.columns)}")
                                break
                    
                    # Check for Брэнд column
                    if 'Брэнд' in df_full.columns:
                        brand_col = df_full['Брэнд']
                        na_text = (brand_col.astype(str) == '#N/A').sum()
                        na_values = brand_col.isna().sum()
                        filled = len(df_full) - na_text - na_values
                        
                        print(f"\n📊 Brand Analysis:")
                        print(f"  Total: {len(df_full):,}")
                        print(f"  Filled: {filled:,}")
                        print(f"  #N/A: {na_text:,}")
                        print(f"  Missing: {na_values:,}")
                        
                        return df_full, sheet_name
                
            except Exception as e:
                print(f"❌ Error reading sheet '{sheet_name}': {e}")
        
        print(f"\n❌ No cosmetics data found in any sheet")
        return None, None
        
    except Exception as e:
        print(f"❌ Error checking sheets: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    check_xlsb_sheets()
