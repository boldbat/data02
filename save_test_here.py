#!/usr/bin/env python3
"""
Save the test file directly to current directory using different methods
"""

import pandas as pd
import os
import shutil

def save_test_here():
    """Save test file to current directory"""
    
    print("💾 SAVING TEST FILE TO CURRENT DIRECTORY")
    print("=" * 50)
    
    # Source file
    temp_file = r"C:\Users\User\AppData\Local\Temp\data_test_20.xlsx"
    
    # Multiple target approaches
    targets = [
        "data_test_20.xlsx",
        r"C:\Users\User\Documents\Github\sharewallet-main\data_test_20.xlsx",
        "./data_test_20.xlsx",
        os.path.join(os.getcwd(), "data_test_20.xlsx")
    ]
    
    if not os.path.exists(temp_file):
        print(f"❌ Source file not found: {temp_file}")
        return
    
    print(f"📖 Source: {temp_file}")
    
    # Read the data first
    try:
        df = pd.read_excel(temp_file, engine='openpyxl')
        print(f"✅ Loaded data: {len(df):,} records")
    except Exception as e:
        print(f"❌ Error reading source: {e}")
        return
    
    # Try different save methods
    for i, target in enumerate(targets, 1):
        print(f"\n🔄 Method {i}: {target}")
        
        try:
            # Method A: Direct pandas save
            df.to_excel(target, index=False, engine='openpyxl')
            if os.path.exists(target):
                print(f"  ✅ SUCCESS with pandas save")
                file_size = os.path.getsize(target) / (1024 * 1024)
                print(f"  📊 File size: {file_size:.1f} MB")
                print(f"  📍 Location: {os.path.abspath(target)}")
                return target
            else:
                print(f"  ❌ File not created")
        except Exception as e:
            print(f"  ❌ Pandas save failed: {e}")
        
        try:
            # Method B: Copy from temp
            shutil.copy2(temp_file, target)
            if os.path.exists(target):
                print(f"  ✅ SUCCESS with file copy")
                file_size = os.path.getsize(target) / (1024 * 1024)
                print(f"  📊 File size: {file_size:.1f} MB")
                print(f"  📍 Location: {os.path.abspath(target)}")
                return target
            else:
                print(f"  ❌ Copy failed - file not created")
        except Exception as e:
            print(f"  ❌ File copy failed: {e}")
    
    # If all methods fail, try alternative locations
    print(f"\n🔄 Trying alternative locations...")
    
    alt_locations = [
        r"C:\Users\User\Desktop\data_test_20.xlsx",
        r"C:\Users\User\Documents\data_test_20.xlsx",
        r"C:\temp\data_test_20.xlsx"
    ]
    
    for location in alt_locations:
        try:
            # Create directory if needed
            dir_path = os.path.dirname(location)
            if not os.path.exists(dir_path):
                try:
                    os.makedirs(dir_path)
                except:
                    continue
            
            df.to_excel(location, index=False, engine='openpyxl')
            if os.path.exists(location):
                print(f"✅ SUCCESS at alternative location: {location}")
                file_size = os.path.getsize(location) / (1024 * 1024)
                print(f"📊 File size: {file_size:.1f} MB")
                return location
        except Exception as e:
            print(f"❌ Failed at {location}: {e}")
    
    print(f"\n❌ All save methods failed")
    print(f"📍 Original file remains at: {temp_file}")
    return None

if __name__ == "__main__":
    save_test_here()
