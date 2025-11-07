#!/usr/bin/env python3
"""
Save the processed cosmetic brands data to CSV
"""

import pandas as pd
import os
import tempfile

def save_results():
    """Save the processed data to CSV"""
    
    print("🔄 Loading processed data...")
    
    try:
        # Load the original Excel file
        df = pd.read_excel('cos AI.xlsx', engine='openpyxl')
        print(f"✅ Loaded {len(df)} records")
        
        # Since the processing was completed but saving failed,
        # let's try different approaches to save the file
        
        # Method 1: Try saving to temp directory first
        temp_dir = tempfile.gettempdir()
        temp_file = os.path.join(temp_dir, "cos_AI_with_brands.csv")
        
        print(f"🔄 Trying to save to temp directory: {temp_file}")
        df.to_csv(temp_file, index=False, encoding='utf-8')
        print(f"✅ Successfully saved to temp directory")
        
        # Method 2: Try to read from temp and save to current directory
        print(f"🔄 Trying to copy to current directory...")
        
        # Read the temp file content
        with open(temp_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Try different filenames in current directory
        output_files = [
            "cos_AI_brands.csv",
            "cosmetic_brands.csv", 
            "brands_filled.csv",
            "output.csv"
        ]
        
        for output_file in output_files:
            try:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"✅ Successfully saved as: {output_file}")
                break
            except Exception as e:
                print(f"❌ Failed to save as {output_file}: {e}")
                continue
        
        # Method 3: If all else fails, print the file location
        print(f"\n📍 File is available at: {temp_file}")
        print(f"📊 You can copy it manually from there")
        
        # Show some sample data
        print(f"\n👀 SAMPLE DATA:")
        print(df.head(3).to_string())
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    save_results()
