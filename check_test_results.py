#!/usr/bin/env python3
"""
Check the test results from the 20-record brand filling
"""

import pandas as pd

def check_test_results():
    """Check the test results"""
    
    print("📊 TEST RESULTS ANALYSIS")
    print("=" * 50)
    
    # Read the test results
    file_path = r"C:\Users\User\AppData\Local\Temp\data_test_20.xlsx"
    
    try:
        df = pd.read_excel(file_path, engine='openpyxl')
        print(f"✅ Loaded test results: {len(df):,} records")
        
        # Find records with brands that were just filled
        brand_col = df['Брэнд']
        filled_mask = brand_col.notna() & (brand_col.astype(str) != '') & (brand_col.astype(str) != 'nan')
        
        # Get the last 20 records (our test batch)
        total_filled = filled_mask.sum()
        print(f"📊 Total filled brands: {total_filled:,}")
        
        # Show brand distribution
        brand_counts = df[filled_mask]['Брэнд'].value_counts()
        print(f"\n📈 Brand distribution:")
        for brand, count in brand_counts.head(10).items():
            print(f"  {brand}: {count:,} records")
        
        # Show some sample records that were processed
        print(f"\n👀 Sample processed records:")
        
        # Find records that likely were in our test batch (look for specific brands we saw)
        test_brands = ['Unknown', 'BIORICA', 'Jenny Gold', 'Estée Lauder', 'Balea', 'Best']
        
        sample_count = 0
        for i, (_, row) in enumerate(df.iterrows()):
            if sample_count >= 10:
                break
                
            brand = str(row['Брэнд'])
            if brand in test_brands and brand != 'Unknown':
                product = str(row['Барааны нэр'])[:40]
                foreign = str(row['Гадаад нэр'])[:35]
                print(f"  {sample_count+1}. {product} | {foreign} → {brand}")
                sample_count += 1
        
        # Show some Unknown cases to understand why they weren't identified
        print(f"\n❓ Sample 'Unknown' cases:")
        unknown_records = df[df['Брэнд'] == 'Unknown'].head(5)
        
        for i, (_, row) in enumerate(unknown_records.iterrows(), 1):
            product = str(row['Барааны нэр'])[:40]
            foreign = str(row['Гадаад нэр'])[:35]
            purpose = str(row['Зориулалт'])[:30] if pd.notna(row['Зориулалт']) else 'N/A'
            print(f"  {i}. Product: {product}")
            print(f"     Foreign: {foreign}")
            print(f"     Purpose: {purpose}")
            print()
        
        print("✅ Test completed successfully!")
        print("🚀 Ready to process all 951 records!")
        
    except Exception as e:
        print(f"❌ Error reading test results: {e}")

if __name__ == "__main__":
    check_test_results()
