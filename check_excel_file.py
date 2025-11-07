#!/usr/bin/env python3
"""
Check the converted Excel file structure
"""

import pandas as pd
import os

def check_excel_file():
    """Check the converted Excel file"""
    
    print("📖 CHECKING CONVERTED EXCEL FILE")
    print("=" * 50)
    
    # Check the temp file
    temp_file = r"C:\Users\User\AppData\Local\Temp\data_converted.xlsx"
    
    if os.path.exists(temp_file):
        print(f"✅ Found file: {temp_file}")
        
        try:
            df = pd.read_excel(temp_file, engine='openpyxl')
            print(f"✅ Loaded: {len(df):,} rows, {len(df.columns)} columns")
            print(f"Columns: {list(df.columns)}")
            
            # Show first few rows
            print(f"\n👀 First 5 rows:")
            print(df.head().to_string())
            
            # Look for meaningful data patterns
            print(f"\n🔍 Looking for data patterns...")
            for i in range(min(50, len(df))):
                row = df.iloc[i]
                non_null_count = row.notna().sum()
                if non_null_count > 3:  # Row with substantial data
                    print(f"Row {i} has {non_null_count} non-null values:")
                    for j, val in enumerate(row):
                        if pd.notna(val):
                            print(f"  Column {j} ({df.columns[j]}): {val}")
                    break
            
            # Check for specific patterns that might indicate headers
            print(f"\n🔍 Searching for potential headers...")
            search_terms = ['Брэнд', 'Барааны нэр', 'Зориулалт', 'Марк', 'Гадаад нэр']
            
            for i in range(min(100, len(df))):
                row_str = ' '.join([str(val) for val in df.iloc[i] if pd.notna(val)])
                for term in search_terms:
                    if term in row_str:
                        print(f"Found '{term}' in row {i}")
                        print(f"Row {i} content: {[str(val) for val in df.iloc[i] if pd.notna(val)]}")
                        
                        # Try reading with this as header
                        try:
                            df_with_header = pd.read_excel(temp_file, engine='openpyxl', header=i)
                            print(f"✅ Successfully read with header at row {i}")
                            print(f"New columns: {list(df_with_header.columns)}")
                            
                            if 'Брэнд' in df_with_header.columns:
                                print(f"🎉 Found 'Брэнд' column!")
                                return df_with_header, i
                        except Exception as e:
                            print(f"❌ Error reading with header at row {i}: {e}")
                        break
            
            print("❌ Could not find proper headers")
            return df, None
            
        except Exception as e:
            print(f"❌ Error reading Excel file: {e}")
            return None, None
    else:
        print(f"❌ File not found: {temp_file}")
        return None, None

if __name__ == "__main__":
    check_excel_file()
