#!/usr/bin/env python3
"""
Examine the processed results
"""

import pandas as pd
import warnings
warnings.filterwarnings('ignore')

def examine_results():
    try:
        # Load the processed data
        df = pd.read_excel('processed_import_data.xlsx')
        
        print("="*60)
        print("PROCESSED DATA EXAMINATION")
        print("="*60)
        
        print(f"Dataset shape: {df.shape}")
        print(f"Total products processed: {len(df)}")
        
        # Category breakdown
        print(f"\nProduct Category Breakdown:")
        category_counts = df['Ангилал'].value_counts()
        for category, count in category_counts.items():
            percentage = (count / len(df)) * 100
            print(f"  {category}: {count:,} items ({percentage:.1f}%)")
        
        # Brand extraction success
        print(f"\nBrand Extraction Results:")
        brands_extracted = df['Брэнд'].notna().sum()
        brands_missing = df['Брэнд'].isna().sum()
        print(f"  Successfully extracted brands: {brands_extracted:,} ({(brands_extracted/len(df)*100):.1f}%)")
        print(f"  Missing brands: {brands_missing:,} ({(brands_missing/len(df)*100):.1f}%)")
        
        # Top brands
        print(f"\nTop 15 Extracted Brands:")
        top_brands = df['Брэнд'].value_counts().head(15)
        for brand, count in top_brands.items():
            print(f"  {brand}: {count:,} items")
        
        # Sample data for each category
        print(f"\nSample Data by Category:")
        for category in category_counts.head(5).index:
            print(f"\n--- {category} ---")
            sample = df[df['Ангилал'] == category][['Код4_str', 'Ангилал', 'Брэнд', 'Марк']].head(3)
            for idx, row in sample.iterrows():
                print(f"  Code: {row['Код4_str']} | Brand: {row['Брэнд']} | Description: {row['Марк'][:80]}...")
        
        # Code distribution
        print(f"\nProduct Code Distribution:")
        code_counts = df['Код4_str'].value_counts()
        for code, count in code_counts.items():
            category = df[df['Код4_str'] == code]['Ангилал'].iloc[0]
            print(f"  {code}: {count:,} items ({category})")
        
        # Countries of origin
        print(f"\nTop Countries of Origin:")
        if 'Country' in df.columns:
            country_counts = df['Country'].value_counts().head(10)
            for country, count in country_counts.items():
                print(f"  {country}: {count:,} items")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    examine_results()
