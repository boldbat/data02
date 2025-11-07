#!/usr/bin/env python3
"""
Copy the test data file to current directory
"""

import pandas as pd
import tempfile
import os

def copy_test_data():
    """Copy test data to current directory"""
    
    print("📁 COPYING TEST DATA TO CURRENT DIRECTORY")
    print("=" * 50)
    
    # Source file in temp directory
    temp_file = r"C:\Users\User\AppData\Local\Temp\data_test_20.xlsx"
    
    # Target file with absolute path
    current_dir = r"C:\Users\User\Documents\Github\sharewallet-main"
    target_file = os.path.join(current_dir, "data_test_20.xlsx")
    
    try:
        # Check if source exists
        if not os.path.exists(temp_file):
            print(f"❌ Source file not found: {temp_file}")
            return
        
        print(f"📖 Source: {temp_file}")
        print(f"📝 Target: {target_file}")
        
        # Read and save to current directory
        df = pd.read_excel(temp_file, engine='openpyxl')
        print(f"✅ Loaded: {len(df):,} records")
        
        # Save to current directory
        df.to_excel(target_file, index=False, engine='openpyxl')
        print(f"✅ Saved to current directory: {target_file}")
        
        # Verify the file
        if os.path.exists(target_file):
            file_size = os.path.getsize(target_file) / (1024 * 1024)  # MB
            print(f"📊 File size: {file_size:.1f} MB")
            print(f"📍 Location: {os.path.abspath(target_file)}")
        
        # Also copy the original data sheet
        original_data = r"C:\Users\User\AppData\Local\Temp\data_sheet.xlsx"
        if os.path.exists(original_data):
            print(f"\n📋 Also copying original data sheet...")
            df_original = pd.read_excel(original_data, engine='openpyxl')
            original_target = os.path.join(current_dir, "data_sheet.xlsx")
            df_original.to_excel(original_target, index=False, engine='openpyxl')
            print(f"✅ Original data saved as: {original_target}")
            print(f"📊 Original records: {len(df_original):,}")
        
        print(f"\n🎉 Files copied successfully!")
        
    except Exception as e:
        print(f"❌ Error copying files: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    copy_test_data()
