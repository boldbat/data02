#!/usr/bin/env python3
"""
Create meaningful categories for W14 data based on product codes and names
Since Ангилал column is empty, we'll derive categories from available data
"""

import pandas as pd
import numpy as np
from datetime import datetime

def analyze_product_data(df):
    """Analyze available product information"""
    print("🔍 ANALYZING AVAILABLE PRODUCT DATA:")
    print("-" * 50)
    
    # Check product-related columns
    product_cols = ['Барааны код', 'Барааны нэр', 'Код2', 'Код3', 'Код4', 'Код6']
    
    for col in product_cols:
        if col in df.columns:
            non_null = df[col].count()
            total = len(df)
            percentage = (non_null / total) * 100
            print(f"{col}: {non_null:,}/{total:,} ({percentage:.1f}%) non-null")
    
    return product_cols

def create_hs_categories(hs_code):
    """Create categories based on HS (Harmonized System) codes"""
    if pd.isna(hs_code):
        return "Unknown"
    
    hs_str = str(hs_code)
    
    # Extract first 2 digits for major category
    if len(hs_str) >= 2:
        chapter = hs_str[:2]
        
        # HS Code Chapter classifications
        hs_categories = {
            '01': 'Live Animals',
            '02': 'Meat and Edible Meat Offal',
            '03': 'Fish and Crustaceans',
            '04': 'Dairy Products',
            '05': 'Animal Products',
            '06': 'Live Trees and Plants',
            '07': 'Edible Vegetables',
            '08': 'Edible Fruits and Nuts',
            '09': 'Coffee, Tea, Spices',
            '10': 'Cereals',
            '11': 'Milling Products',
            '12': 'Oil Seeds and Fruits',
            '13': 'Lac, Gums, Resins',
            '14': 'Vegetable Plaiting Materials',
            '15': 'Animal/Vegetable Fats and Oils',
            '16': 'Meat/Fish Preparations',
            '17': 'Sugars and Sugar Confectionery',
            '18': 'Cocoa and Cocoa Preparations',
            '19': 'Cereal/Flour/Starch Preparations',
            '20': 'Vegetable/Fruit Preparations',
            '21': 'Miscellaneous Edible Preparations',
            '22': 'Beverages, Spirits and Vinegar',
            '23': 'Food Industry Residues',
            '24': 'Tobacco',
            '25': 'Salt, Sulfur, Earth, Stone, Lime',
            '26': 'Ores, Slag and Ash',
            '27': 'Mineral Fuels, Oils',
            '28': 'Inorganic Chemicals',
            '29': 'Organic Chemicals',
            '30': 'Pharmaceutical Products',
            '31': 'Fertilizers',
            '32': 'Tanning/Dyeing Extracts',
            '33': 'Essential Oils and Cosmetics',
            '34': 'Soap, Wax, Polishing Preparations',
            '35': 'Albuminoidal Substances',
            '36': 'Explosives',
            '37': 'Photographic/Cinematographic Goods',
            '38': 'Miscellaneous Chemical Products',
            '39': 'Plastics',
            '40': 'Rubber',
            '41': 'Raw Hides and Skins',
            '42': 'Leather Articles',
            '43': 'Furskins',
            '44': 'Wood and Wood Articles',
            '45': 'Cork Articles',
            '46': 'Basketwork',
            '47': 'Pulp of Wood',
            '48': 'Paper and Paperboard',
            '49': 'Printed Books and Newspapers',
            '50': 'Silk',
            '51': 'Wool and Animal Hair',
            '52': 'Cotton',
            '53': 'Vegetable Textile Fibers',
            '54': 'Man-made Filaments',
            '55': 'Man-made Staple Fibers',
            '56': 'Wadding, Felt, Nonwovens',
            '57': 'Carpets',
            '58': 'Special Woven Fabrics',
            '59': 'Impregnated/Coated Textiles',
            '60': 'Knitted/Crocheted Fabrics',
            '61': 'Knitted/Crocheted Apparel',
            '62': 'Woven Apparel',
            '63': 'Other Made-up Textile Articles',
            '64': 'Footwear',
            '65': 'Headgear',
            '66': 'Umbrellas, Walking Sticks',
            '67': 'Prepared Feathers',
            '68': 'Stone, Cement, Asbestos Articles',
            '69': 'Ceramic Products',
            '70': 'Glass and Glassware',
            '71': 'Pearls, Precious Stones, Metals',
            '72': 'Iron and Steel',
            '73': 'Iron/Steel Articles',
            '74': 'Copper',
            '75': 'Nickel',
            '76': 'Aluminum',
            '78': 'Lead',
            '79': 'Zinc',
            '80': 'Tin',
            '81': 'Other Base Metals',
            '82': 'Tools, Cutlery',
            '83': 'Miscellaneous Base Metal Articles',
            '84': 'Machinery and Mechanical Appliances',
            '85': 'Electrical Machinery',
            '86': 'Railway/Tramway Locomotives',
            '87': 'Vehicles',
            '88': 'Aircraft, Spacecraft',
            '89': 'Ships, Boats',
            '90': 'Optical, Measuring Instruments',
            '91': 'Clocks and Watches',
            '92': 'Musical Instruments',
            '93': 'Arms and Ammunition',
            '94': 'Furniture',
            '95': 'Toys, Games, Sports Equipment',
            '96': 'Miscellaneous Manufactured Articles',
            '97': 'Works of Art',
            '98': 'Special Classification Provisions',
            '99': 'Special Trade Provisions'
        }
        
        return hs_categories.get(chapter, f"HS Chapter {chapter}")
    
    return "Unknown"

def create_mongolian_categories(product_name):
    """Create categories based on Mongolian product names"""
    if pd.isna(product_name):
        return "Unknown"
    
    name_lower = str(product_name).lower()
    
    # Mongolian product categories
    if any(word in name_lower for word in ['нүүрс', 'coal']):
        return "Нүүрс (Coal)"
    elif any(word in name_lower for word in ['баяжмал', 'concentrate']):
        if 'зэс' in name_lower or 'copper' in name_lower:
            return "Зэсийн баяжмал (Copper Concentrate)"
        elif 'төмөр' in name_lower or 'iron' in name_lower:
            return "Төмрийн баяжмал (Iron Concentrate)"
        else:
            return "Баяжмал (Mineral Concentrate)"
    elif any(word in name_lower for word in ['хүдэр', 'ore']):
        if 'төмөр' in name_lower or 'iron' in name_lower:
            return "Төмрийн хүдэр (Iron Ore)"
        elif 'зэс' in name_lower or 'copper' in name_lower:
            return "Зэсийн хүдэр (Copper Ore)"
        else:
            return "Хүдэр (Ore)"
    elif any(word in name_lower for word in ['мах', 'meat']):
        return "Мах (Meat Products)"
    elif any(word in name_lower for word in ['ноос', 'wool', 'cashmere']):
        return "Ноос (Wool/Cashmere)"
    elif any(word in name_lower for word in ['арьс', 'leather', 'skin']):
        return "Арьс шир (Leather/Hides)"
    elif any(word in name_lower for word in ['тос', 'oil']):
        return "Тос (Oil Products)"
    else:
        return "Бусад (Other)"

def analyze_and_categorize_w14():
    """Main function to analyze and categorize W14 data"""
    
    print("🔍 CREATING CATEGORIES FOR W14 DATA")
    print("=" * 60)
    
    # Load W14 data
    df = pd.read_csv('weekly_data/trade_data_2025_W14.csv')
    print(f"📊 Loaded W14 data: {len(df):,} records")
    
    # Analyze existing product data
    product_cols = analyze_product_data(df)
    
    # Create categories based on HS codes
    print(f"\n🏷️  CREATING HS CODE CATEGORIES:")
    df['HS_Category'] = df['Барааны код'].apply(create_hs_categories)
    
    # Create categories based on Mongolian product names
    print(f"🏷️  CREATING MONGOLIAN PRODUCT CATEGORIES:")
    df['Mongolian_Category'] = df['Барааны нэр'].apply(create_mongolian_categories)
    
    # Analyze the created categories
    print(f"\n📈 HS CODE CATEGORY ANALYSIS:")
    hs_counts = df['HS_Category'].value_counts()
    for i, (category, count) in enumerate(hs_counts.head(10).items(), 1):
        percentage = (count / len(df)) * 100
        print(f"  {i:2d}. {category}: {count:,} ({percentage:.1f}%)")
    
    print(f"\n📈 MONGOLIAN CATEGORY ANALYSIS:")
    mn_counts = df['Mongolian_Category'].value_counts()
    for i, (category, count) in enumerate(mn_counts.head(10).items(), 1):
        percentage = (count / len(df)) * 100
        print(f"  {i:2d}. {category}: {count:,} ({percentage:.1f}%)")
    
    # Save the enhanced dataset
    output_file = 'weekly_data/trade_data_2025_W14_with_categories.csv'
    df.to_csv(output_file, index=False)
    print(f"\n💾 Enhanced dataset saved: {output_file}")
    
    # Generate category analysis report
    generate_category_report(df, hs_counts, mn_counts)
    
    return df, hs_counts, mn_counts

def generate_category_report(df, hs_counts, mn_counts):
    """Generate a detailed category analysis report"""
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = f'W14_category_analysis_{timestamp}.md'
    
    print(f"📄 Generating category report: {report_file}")
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("# W14 Category Analysis Report\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Data Source:** weekly_data/trade_data_2025_W14.csv\n")
        f.write(f"**Records Analyzed:** {len(df):,}\n")
        f.write(f"**Date Range:** April 1-6, 2025 (Week 14)\n\n")
        
        f.write("## Overview\n\n")
        f.write("Since the original 'Ангилал' (Category) column was empty, we created two new category systems:\n")
        f.write("1. **HS_Category** - Based on international HS (Harmonized System) codes\n")
        f.write("2. **Mongolian_Category** - Based on Mongolian product names\n\n")
        
        f.write("## HS Code Categories\n\n")
        f.write("| Rank | Category | Records | Percentage |\n")
        f.write("|------|----------|---------|------------|\n")
        
        for i, (category, count) in enumerate(hs_counts.head(15).items(), 1):
            percentage = (count / len(df)) * 100
            f.write(f"| {i} | {category} | {count:,} | {percentage:.1f}% |\n")
        
        f.write(f"\n## Mongolian Product Categories\n\n")
        f.write("| Rank | Category | Records | Percentage |\n")
        f.write("|------|----------|---------|------------|\n")
        
        for i, (category, count) in enumerate(mn_counts.head(15).items(), 1):
            percentage = (count / len(df)) * 100
            f.write(f"| {i} | {category} | {count:,} | {percentage:.1f}% |\n")
        
        f.write(f"\n## Key Insights\n\n")
        
        # Top HS category
        top_hs = hs_counts.index[0]
        top_hs_pct = (hs_counts.iloc[0] / len(df)) * 100
        f.write(f"- **Dominant HS Category:** {top_hs} ({top_hs_pct:.1f}% of all records)\n")
        
        # Top Mongolian category
        top_mn = mn_counts.index[0]
        top_mn_pct = (mn_counts.iloc[0] / len(df)) * 100
        f.write(f"- **Dominant Product Type:** {top_mn} ({top_mn_pct:.1f}% of all records)\n")
        
        f.write(f"- **Category Diversity:** {len(hs_counts)} unique HS categories, {len(mn_counts)} unique product categories\n")
        
        f.write(f"\n## Usage\n\n")
        f.write("The enhanced dataset with categories is saved as:\n")
        f.write("`weekly_data/trade_data_2025_W14_with_categories.csv`\n\n")
        f.write("```python\n")
        f.write("import pandas as pd\n")
        f.write("df = pd.read_csv('weekly_data/trade_data_2025_W14_with_categories.csv')\n")
        f.write("print(df['HS_Category'].value_counts())\n")
        f.write("print(df['Mongolian_Category'].value_counts())\n")
        f.write("```\n")
    
    return report_file

if __name__ == "__main__":
    df, hs_counts, mn_counts = analyze_and_categorize_w14()
    
    print(f"\n🎉 CATEGORY ANALYSIS COMPLETE!")
    print("=" * 60)
    print(f"📊 Records processed: {len(df):,}")
    print(f"🏷️  HS Categories created: {len(hs_counts)}")
    print(f"🏷️  Mongolian Categories created: {len(mn_counts)}")
    print(f"💾 Enhanced file: weekly_data/trade_data_2025_W14_with_categories.csv")
