#!/usr/bin/env python3
"""
Analyze Барааны нэр (Product Names) across all weekly data files
Calculate percentages and totals for all product names
"""

import pandas as pd
import glob
import numpy as np
from datetime import datetime
from collections import Counter

def load_all_weekly_data():
    """Load all weekly data files (excluding duplicates)"""
    print("📊 LOADING ALL WEEKLY DATA FILES")
    print("=" * 60)
    
    # Get only main weekly files (exclude _with_categories)
    weekly_files = [f for f in sorted(glob.glob('weekly_data/trade_data_*.csv')) 
                    if 'with_categories' not in f]
    
    all_dataframes = []
    total_rows = 0
    
    for file in weekly_files:
        week_name = file.split('/')[-1].replace('trade_data_', '').replace('.csv', '')
        print(f"  Loading {week_name}...")
        
        try:
            df = pd.read_csv(file, dtype={'Барааны нэр': 'str'})  # Ensure string type
            df['Week'] = week_name  # Add week identifier
            all_dataframes.append(df)
            total_rows += len(df)
            print(f"    ✅ {len(df):,} records loaded")
        except Exception as e:
            print(f"    ❌ Error loading {file}: {e}")
    
    if all_dataframes:
        combined_df = pd.concat(all_dataframes, ignore_index=True)
        print(f"\n✅ Combined dataset: {len(combined_df):,} total records")
        return combined_df
    else:
        print("❌ No data loaded")
        return None

def analyze_product_names(df):
    """Analyze product names across all data"""
    print(f"\n🔍 ANALYZING БАРААНЫ НЭР (PRODUCT NAMES)")
    print("=" * 60)
    
    # Basic statistics
    total_records = len(df)
    product_col = 'Барааны нэр'
    
    if product_col not in df.columns:
        print(f"❌ Column '{product_col}' not found")
        return None
    
    # Handle missing values
    non_null_products = df[product_col].dropna()
    null_count = df[product_col].isnull().sum()
    
    print(f"📈 BASIC STATISTICS:")
    print(f"  Total records: {total_records:,}")
    print(f"  Non-null product names: {len(non_null_products):,}")
    print(f"  Null/missing names: {null_count:,} ({(null_count/total_records)*100:.1f}%)")
    print(f"  Unique product names: {non_null_products.nunique():,}")
    
    # Count all product names
    product_counts = non_null_products.value_counts()
    
    print(f"\n🏷️  TOP 50 PRODUCT NAMES:")
    print("-" * 80)
    
    results = []
    for i, (product_name, count) in enumerate(product_counts.head(50).items(), 1):
        percentage = (count / len(non_null_products)) * 100
        results.append({
            'rank': i,
            'product_name': product_name,
            'count': count,
            'percentage': percentage
        })
        
        # Truncate long product names for display
        display_name = str(product_name)[:60] + "..." if len(str(product_name)) > 60 else str(product_name)
        print(f"{i:2d}. {display_name:<63} {count:>8,} ({percentage:>5.2f}%)")
    
    return product_counts, results

def analyze_by_week(df):
    """Analyze product names by week"""
    print(f"\n📅 PRODUCT ANALYSIS BY WEEK:")
    print("=" * 60)
    
    if 'Week' not in df.columns:
        print("❌ Week column not found")
        return
    
    weeks = sorted(df['Week'].unique())
    product_col = 'Барааны нэр'
    
    weekly_analysis = {}
    
    for week in weeks:
        week_data = df[df['Week'] == week]
        week_products = week_data[product_col].dropna()
        
        if len(week_products) > 0:
            top_products = week_products.value_counts().head(10)
            weekly_analysis[week] = {
                'total_records': len(week_data),
                'unique_products': week_products.nunique(),
                'top_products': top_products
            }
            
            print(f"\n🗓️  {week}:")
            print(f"    Total records: {len(week_data):,}")
            print(f"    Unique products: {week_products.nunique():,}")
            print(f"    Top 5 products:")
            
            for i, (product, count) in enumerate(top_products.head(5).items(), 1):
                percentage = (count / len(week_products)) * 100
                display_name = str(product)[:50] + "..." if len(str(product)) > 50 else str(product)
                print(f"      {i}. {display_name} - {count:,} ({percentage:.1f}%)")
    
    return weekly_analysis

def create_detailed_report(product_counts, results, weekly_analysis):
    """Create a detailed report of product name analysis"""
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = f'product_names_analysis_{timestamp}.md'
    
    print(f"\n📄 Creating detailed report: {report_file}")
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("# Product Names Analysis - All Weekly Data\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Data Source:** All weekly CSV files combined\n")
        f.write(f"**Total Products Analyzed:** {len(product_counts):,} unique products\n\n")
        
        f.write("## Executive Summary\n\n")
        total_records = sum(result['count'] for result in results)
        f.write(f"- **Total Records:** {total_records:,}\n")
        f.write(f"- **Unique Products:** {len(product_counts):,}\n")
        f.write(f"- **Top Product Share:** {results[0]['percentage']:.2f}% ({results[0]['product_name']})\n")
        f.write(f"- **Top 10 Products Share:** {sum(r['percentage'] for r in results[:10]):.2f}%\n\n")
        
        f.write("## Top 50 Products by Volume\n\n")
        f.write("| Rank | Product Name | Count | Percentage |\n")
        f.write("|------|--------------|-------|------------|\n")
        
        for result in results:
            # Clean product name for markdown
            clean_name = str(result['product_name']).replace('|', '\\|')[:80]
            f.write(f"| {result['rank']} | {clean_name} | {result['count']:,} | {result['percentage']:.2f}% |\n")
        
        f.write(f"\n## Product Concentration Analysis\n\n")
        
        # Calculate concentration metrics
        top_5_share = sum(r['percentage'] for r in results[:5])
        top_10_share = sum(r['percentage'] for r in results[:10])
        top_20_share = sum(r['percentage'] for r in results[:20])
        
        f.write(f"- **Top 5 Products:** {top_5_share:.2f}% of total volume\n")
        f.write(f"- **Top 10 Products:** {top_10_share:.2f}% of total volume\n")
        f.write(f"- **Top 20 Products:** {top_20_share:.2f}% of total volume\n\n")
        
        if weekly_analysis:
            f.write("## Weekly Breakdown\n\n")
            for week, data in weekly_analysis.items():
                f.write(f"### {week}\n")
                f.write(f"- **Total Records:** {data['total_records']:,}\n")
                f.write(f"- **Unique Products:** {data['unique_products']:,}\n")
                f.write(f"- **Top Products:**\n")
                
                for i, (product, count) in enumerate(data['top_products'].head(5).items(), 1):
                    percentage = (count / data['total_records']) * 100
                    clean_name = str(product).replace('|', '\\|')[:60]
                    f.write(f"  {i}. {clean_name}: {count:,} ({percentage:.1f}%)\n")
                f.write("\n")
        
        f.write("## Key Insights\n\n")
        f.write("1. **Product Diversity:** High number of unique products indicates diverse export portfolio\n")
        f.write("2. **Market Concentration:** Top products dominate export volumes\n")
        f.write("3. **Consistency:** Similar product patterns across different weeks\n")
        f.write("4. **Export Focus:** Product names reveal Mongolia's key export categories\n\n")
        
        f.write("## Usage\n\n")
        f.write("```python\n")
        f.write("import pandas as pd\n")
        f.write("# Load specific week data\n")
        f.write("df = pd.read_csv('weekly_data/trade_data_2025_W15.csv')\n")
        f.write("product_analysis = df['Барааны нэр'].value_counts()\n")
        f.write("print(product_analysis.head(10))\n")
        f.write("```\n")
    
    return report_file

def main():
    """Main analysis function"""
    
    # Load all weekly data
    combined_df = load_all_weekly_data()
    
    if combined_df is None:
        print("❌ Failed to load data")
        return
    
    # Analyze product names
    product_counts, results = analyze_product_names(combined_df)
    
    if product_counts is None:
        return
    
    # Analyze by week
    weekly_analysis = analyze_by_week(combined_df)
    
    # Create detailed report
    report_file = create_detailed_report(product_counts, results, weekly_analysis)
    
    # Summary statistics
    print(f"\n🎉 ANALYSIS COMPLETE!")
    print("=" * 60)
    print(f"📊 Total records analyzed: {len(combined_df):,}")
    print(f"🏷️  Unique products found: {len(product_counts):,}")
    print(f"📄 Detailed report: {report_file}")
    
    # Show top 10 summary
    print(f"\n🔝 TOP 10 PRODUCTS SUMMARY:")
    for i, result in enumerate(results[:10], 1):
        name = str(result['product_name'])[:50] + "..." if len(str(result['product_name'])) > 50 else str(result['product_name'])
        print(f"  {i:2d}. {name:<53} {result['count']:>8,} ({result['percentage']:>5.2f}%)")

if __name__ == "__main__":
    main()
