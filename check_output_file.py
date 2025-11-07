#!/usr/bin/env python3
"""
Check the output file to see how the brand filling looks
"""

import pandas as pd

def check_output_file():
    """Check the output file"""
    
    print("📊 CHECKING OUTPUT FILE: 2025_W14_tracked.xlsx")
    print("=" * 60)
    
    file_path = r"C:\Users\User\Desktop\2025_W14_tracked.xlsx"
    
    try:
        df = pd.read_excel(file_path, engine='openpyxl')
        print(f"✅ File loaded successfully")
        print(f"📊 Total records: {len(df):,}")
        print(f"📊 Total columns: {len(df.columns)}")
        
        # Check brand column
        if 'Брэнд' in df.columns:
            brand_col = df['Брэнд']
            
            # Count filled vs empty
            filled_brands = brand_col.notna().sum()
            empty_brands = brand_col.isna().sum()
            
            print(f"\n📈 Brand Column Status:")
            print(f"  Filled brands: {filled_brands:,}")
            print(f"  Empty brands: {empty_brands:,}")
            print(f"  Fill rate: {(filled_brands/len(df)*100):.1f}%")
            
            # Show sample of filled brands
            filled_mask = brand_col.notna()
            if filled_mask.sum() > 0:
                print(f"\n👀 Sample of filled brands (first 10):")
                sample_brands = df[filled_mask]['Брэнд'].head(10)
                for i, brand in enumerate(sample_brands, 1):
                    brand_text = str(brand)[:80] + "..." if len(str(brand)) > 80 else str(brand)
                    print(f"  {i:2d}. {brand_text}")
                
                # Check for long responses (problematic)
                long_responses = brand_col[brand_col.astype(str).str.len() > 20]
                print(f"\n⚠️  Long responses (>20 chars): {len(long_responses):,}")
                if len(long_responses) > 0:
                    print(f"Sample long responses:")
                    for i, response in enumerate(long_responses.head(5), 1):
                        response_text = str(response)[:100] + "..." if len(str(response)) > 100 else str(response)
                        print(f"  {i}. {response_text}")
                
                # Check for short responses (good)
                short_responses = brand_col[brand_col.astype(str).str.len() <= 20]
                short_responses = short_responses[short_responses.notna()]
                print(f"\n✅ Short responses (≤20 chars): {len(short_responses):,}")
                if len(short_responses) > 0:
                    print(f"Sample short responses (good brands):")
                    for i, response in enumerate(short_responses.head(10), 1):
                        print(f"  {i}. {response}")
            
            # Show sample of original data for context
            print(f"\n📋 Sample records with context:")
            sample_df = df.head(5)
            for i, (_, row) in enumerate(sample_df.iterrows(), 1):
                product = str(row.get('Барааны нэр', 'N/A'))[:40]
                foreign = str(row.get('Гадаад нэр', 'N/A'))[:30]
                company = str(row.get('Үйлдвэрлэсэн компани', 'N/A'))[:30]
                brand = str(row.get('Брэнд', 'N/A'))[:50]
                print(f"  {i}. Product: {product}")
                print(f"     Foreign: {foreign}")
                print(f"     Company: {company}")
                print(f"     Brand: {brand}")
                print()
        else:
            print("❌ No brand column found")
            print(f"Available columns: {list(df.columns)}")

    except Exception as e:
        print(f"❌ Error reading file: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_output_file()
