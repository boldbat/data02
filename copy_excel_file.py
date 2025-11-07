#!/usr/bin/env python3
"""
Copy Excel file from temp directory to current directory
"""

import pandas as pd
import os
import shutil

def copy_excel_file():
    """Copy Excel file from temp to current directory"""
    
    print("📁 Copying Excel file to current directory...")
    
    # Source file in temp directory
    temp_file = r"C:\Users\User\AppData\Local\Temp\cos_AI_brands_filled.xlsx"
    
    # Target file in current directory
    target_file = "cos_AI_brands_filled.xlsx"
    
    try:
        # Check if source file exists
        if not os.path.exists(temp_file):
            print(f"❌ Source file not found: {temp_file}")
            return
        
        print(f"📖 Source: {temp_file}")
        print(f"📝 Target: {target_file}")
        
        # Read the Excel file to verify it's valid
        print("🔍 Verifying source file...")
        df = pd.read_excel(temp_file, engine='openpyxl')
        print(f"✅ Source file verified: {len(df)} rows, {len(df.columns)} columns")
        
        # Try different copy methods
        print("🔄 Attempting to copy file...")
        
        # Method 1: Read and write bytes
        try:
            with open(temp_file, 'rb') as src:
                content = src.read()
            
            with open(target_file, 'wb') as dst:
                dst.write(content)
            
            print(f"✅ Successfully copied using byte method")
            
            # Verify the copied file
            df_verify = pd.read_excel(target_file, engine='openpyxl')
            print(f"✅ Target file verified: {len(df_verify)} rows")
            
        except Exception as byte_error:
            print(f"❌ Byte copy failed: {byte_error}")
            
            # Method 2: Use pandas to recreate
            print("🔄 Trying pandas recreation method...")
            df.to_excel(target_file, index=False, engine='openpyxl')
            print(f"✅ Successfully created using pandas")
        
        # Show file info
        if os.path.exists(target_file):
            file_size = os.path.getsize(target_file)
            print(f"📊 File size: {file_size:,} bytes")
            print(f"📍 Location: {os.path.abspath(target_file)}")
        
        print("🎉 Excel file copy complete!")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print(f"📍 Original file remains at: {temp_file}")

if __name__ == "__main__":
    copy_excel_file()
