#!/usr/bin/env python3
"""
Validate and showcase specific examples from the processed data
"""

import pandas as pd
import warnings
warnings.filterwarnings('ignore')

def validate_results():
    try:
        # Load the processed data
        df = pd.read_excel('processed_import_data.xlsx')
        
        print("="*80)
        print("VALIDATION OF PROCESSING RESULTS")
        print("="*80)
        
        # Show examples for each major category
        categories_to_show = [
            'Chips', 'Skincare products', 'Shampoo', 'Soap', 
            'Vodka/spirits', 'Beer', 'Wine', 'Juice'
        ]
        
        for category in categories_to_show:
            print(f"\n{'='*60}")
            print(f"CATEGORY: {category.upper()}")
            print(f"{'='*60}")
            
            category_data = df[df['Ангилал'] == category]
            print(f"Total items: {len(category_data)}")
            
            # Show top brands in this category
            top_brands = category_data['Брэнд'].value_counts().head(5)
            print(f"\nTop brands:")
            for brand, count in top_brands.items():
                print(f"  {brand}: {count} items")
            
            # Show sample products
            print(f"\nSample products:")
            sample = category_data[['Код4_str', 'Брэнд', 'Марк', 'Country']].head(3)
            for idx, row in sample.iterrows():
                print(f"  Code: {row['Код4_str']} | Brand: {row['Брэнд']}")
                print(f"    Country: {row['Country']}")
                print(f"    Description: {row['Марк'][:100]}...")
                print()
        
        # Show some interesting statistics
        print(f"\n{'='*80}")
        print("INTERESTING STATISTICS")
        print(f"{'='*80}")
        
        # Most diverse categories by country
        print(f"\nMost internationally diverse categories:")
        for category in ['Skincare products', 'Shampoo', 'Vodka/spirits', 'Wine']:
            category_data = df[df['Ангилал'] == category]
            country_count = category_data['Country'].nunique()
            print(f"  {category}: {country_count} different countries")
        
        # Largest brands by volume
        print(f"\nLargest brands by import volume:")
        brand_volumes = df.groupby('Брэнд')['Статистик дүн/USD/'].sum().sort_values(ascending=False).head(10)
        for brand, volume in brand_volumes.items():
            if pd.notna(volume) and volume > 0:
                print(f"  {brand}: ${volume:,.0f}")
        
        # Category by value
        print(f"\nCategories by total import value:")
        category_values = df.groupby('Ангилал')['Статистик дүн/USD/'].sum().sort_values(ascending=False).head(10)
        for category, value in category_values.items():
            if pd.notna(value) and value > 0:
                print(f"  {category}: ${value:,.0f}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    validate_results()
