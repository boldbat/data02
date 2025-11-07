#!/usr/bin/env python3
"""
Check file permissions and try to save a file
"""

import os
import pandas as pd

def check_permissions():
    """Check permissions and try to save files"""
    
    print("🔍 CHECKING FILE PERMISSIONS")
    print("=" * 40)
    
    # Get current directory
    current_dir = os.getcwd()
    print(f"Current directory: {current_dir}")
    
    # Try to create a text file
    try:
        test_file = "test_permission.txt"
        with open(test_file, "w") as f:
            f.write("test")
        print(f"✅ Successfully created text file: {test_file}")
        
        # Check if file exists
        if os.path.exists(test_file):
            print(f"  File exists: {os.path.abspath(test_file)}")
            os.remove(test_file)
            print(f"  File removed")
    except Exception as e:
        print(f"❌ Cannot create text file: {e}")
    
    # Try to create an Excel file
    try:
        test_excel = "test_excel.xlsx"
        df = pd.DataFrame({"test": [1, 2, 3]})
        df.to_excel(test_excel, index=False, engine="openpyxl")
        print(f"✅ Successfully created Excel file: {test_excel}")
        
        # Check if file exists
        if os.path.exists(test_excel):
            print(f"  File exists: {os.path.abspath(test_excel)}")
            os.remove(test_excel)
            print(f"  File removed")
    except Exception as e:
        print(f"❌ Cannot create Excel file: {e}")
    
    # Try to copy a file from temp
    try:
        import tempfile
        import shutil
        
        # Create a temp file
        temp_dir = tempfile.gettempdir()
        temp_file = os.path.join(temp_dir, "temp_test.txt")
        with open(temp_file, "w") as f:
            f.write("test from temp")
        
        # Try to copy to current directory
        target_file = "copied_from_temp.txt"
        shutil.copy2(temp_file, target_file)
        print(f"✅ Successfully copied file from temp: {target_file}")
        
        # Check if file exists
        if os.path.exists(target_file):
            print(f"  File exists: {os.path.abspath(target_file)}")
            os.remove(target_file)
            print(f"  File removed")
            
        # Clean up temp file
        os.remove(temp_file)
    except Exception as e:
        print(f"❌ Cannot copy from temp: {e}")
    
    print("\n🔍 CHECKING EXISTING FILES")
    try:
        # List Excel files
        excel_files = [f for f in os.listdir(current_dir) if f.endswith(".xlsx") or f.endswith(".xlsb")]
        print(f"Excel files in directory: {len(excel_files)}")
        for i, file in enumerate(excel_files[:5], 1):
            file_path = os.path.join(current_dir, file)
            file_size = os.path.getsize(file_path) / 1024  # KB
            print(f"  {i}. {file} ({file_size:.1f} KB)")
            
        # Check if we can read one of them
        if excel_files:
            test_read = os.path.join(current_dir, excel_files[0])
            try:
                df = pd.read_excel(test_read, engine="openpyxl", nrows=5)
                print(f"✅ Can read Excel file: {excel_files[0]}")
                print(f"  Columns: {list(df.columns)}")
            except Exception as e:
                print(f"❌ Cannot read Excel file: {e}")
    except Exception as e:
        print(f"❌ Error checking existing files: {e}")
    
    print("\n📍 CONCLUSION")
    print("=" * 40)

if __name__ == "__main__":
    check_permissions()
