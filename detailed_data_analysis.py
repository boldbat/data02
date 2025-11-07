#!/usr/bin/env python3
"""
Detailed analysis of the Mongolian trade data
"""

import pandas as pd
import numpy as np
from datetime import datetime
import json

def load_and_analyze_data(csv_file, sample_size=10000):
    """Load and perform detailed analysis on the trade data"""
    
    print(f"🔍 Loading and analyzing data from {csv_file}")
    print("=" * 60)
    
    # Load a sample for analysis
    print(f"📊 Loading sample of {sample_size:,} rows...")
    df = pd.read_csv(csv_file, nrows=sample_size)
    
    print(f"✅ Loaded {len(df):,} rows × {len(df.columns)} columns")
    
    # Basic info
    print(f"\n📋 DATASET OVERVIEW:")
    print(f"Shape: {df.shape}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    return df

def analyze_trade_flows(df):
    """Analyze import/export trade flows"""
    print(f"\n🌍 TRADE FLOW ANALYSIS:")
    print("-" * 40)
    
    # Trade direction
    if 'Экспорт/Импорт' in df.columns:
        trade_direction = df['Экспорт/Импорт'].value_counts()
        print(f"Trade Direction:")
        for direction, count in trade_direction.items():
            pct = (count / len(df)) * 100
            print(f"  {direction}: {count:,} ({pct:.1f}%)")
    
    # Top countries
    country_cols = ['Хүлээн авагч улс', 'Илгээгч улс', 'Гарал үүсэл']
    for col in country_cols:
        if col in df.columns:
            print(f"\n{col}:")
            top_countries = df[col].value_counts().head(10)
            for country, count in top_countries.items():
                if pd.notna(country):
                    pct = (count / len(df)) * 100
                    print(f"  {country}: {count:,} ({pct:.1f}%)")

def analyze_products(df):
    """Analyze product information"""
    print(f"\n📦 PRODUCT ANALYSIS:")
    print("-" * 40)
    
    # Product codes
    if 'Барааны код' in df.columns:
        product_codes = df['Барааны код'].value_counts().head(15)
        print(f"Top Product Codes:")
        for code, count in product_codes.items():
            if pd.notna(code):
                pct = (count / len(df)) * 100
                print(f"  {code}: {count:,} ({pct:.1f}%)")
    
    # Product names
    if 'Барааны нэр' in df.columns:
        print(f"\nTop Product Names:")
        product_names = df['Барааны нэр'].value_counts().head(10)
        for name, count in product_names.items():
            if pd.notna(name) and len(str(name)) < 50:
                pct = (count / len(df)) * 100
                print(f"  {name}: {count:,} ({pct:.1f}%)")

def analyze_companies(df):
    """Analyze company information"""
    print(f"\n🏢 COMPANY ANALYSIS:")
    print("-" * 40)
    
    company_cols = ['Хүлээн авагч', 'Мэдүүлэгч байгууллага']
    for col in company_cols:
        if col in df.columns:
            print(f"\n{col}:")
            top_companies = df[col].value_counts().head(10)
            for company, count in top_companies.items():
                if pd.notna(company):
                    pct = (count / len(df)) * 100
                    company_name = str(company)[:40] + "..." if len(str(company)) > 40 else str(company)
                    print(f"  {company_name}: {count:,} ({pct:.1f}%)")

def analyze_financial_data(df):
    """Analyze financial aspects"""
    print(f"\n💰 FINANCIAL ANALYSIS:")
    print("-" * 40)
    
    financial_cols = ['Статистик дүн/USD/', 'Гаалийн нэгж үнэ', 'НӨАТ', 'Гааль', 'Нийт татварын дүн']
    
    for col in financial_cols:
        if col in df.columns:
            # Convert to numeric, handling errors
            numeric_data = pd.to_numeric(df[col], errors='coerce')
            
            if not numeric_data.isna().all():
                stats = numeric_data.describe()
                print(f"\n{col}:")
                print(f"  Count: {stats['count']:,.0f}")
                print(f"  Mean: ${stats['mean']:,.2f}")
                print(f"  Median: ${stats['50%']:,.2f}")
                print(f"  Min: ${stats['min']:,.2f}")
                print(f"  Max: ${stats['max']:,.2f}")
                print(f"  Total: ${numeric_data.sum():,.2f}")

def analyze_temporal_patterns(df):
    """Analyze time-based patterns"""
    print(f"\n📅 TEMPORAL ANALYSIS:")
    print("-" * 40)
    
    # Year and month analysis
    if 'Он' in df.columns:
        years = df['Он'].value_counts().sort_index()
        print(f"Years:")
        for year, count in years.items():
            if pd.notna(year):
                pct = (count / len(df)) * 100
                print(f"  {int(year)}: {count:,} ({pct:.1f}%)")
    
    if 'Сар' in df.columns:
        months = df['Сар'].value_counts().sort_index()
        print(f"\nMonths:")
        month_names = {4: 'April', 5: 'May', 6: 'June'}
        for month, count in months.items():
            if pd.notna(month):
                pct = (count / len(df)) * 100
                month_name = month_names.get(int(month), f"Month {int(month)}")
                print(f"  {month_name}: {count:,} ({pct:.1f}%)")

def analyze_quantities_weights(df):
    """Analyze quantities and weights"""
    print(f"\n⚖️  QUANTITY & WEIGHT ANALYSIS:")
    print("-" * 40)
    
    quantity_cols = ['Цэвэр жин', 'Бохир жин', 'Ангилалтын тоо хэмжээ']
    
    for col in quantity_cols:
        if col in df.columns:
            numeric_data = pd.to_numeric(df[col], errors='coerce')
            
            if not numeric_data.isna().all():
                stats = numeric_data.describe()
                print(f"\n{col}:")
                print(f"  Count: {stats['count']:,.0f}")
                print(f"  Mean: {stats['mean']:,.2f}")
                print(f"  Median: {stats['50%']:,.2f}")
                print(f"  Total: {numeric_data.sum():,.2f}")

def generate_executive_summary(df):
    """Generate executive summary"""
    print(f"\n📊 EXECUTIVE SUMMARY:")
    print("=" * 60)
    
    # Key metrics
    total_records = len(df)
    
    # Trade value
    if 'Статистик дүн/USD/' in df.columns:
        trade_values = pd.to_numeric(df['Статистик дүн/USD/'], errors='coerce')
        total_trade_value = trade_values.sum()
        avg_trade_value = trade_values.mean()
        print(f"💵 Total Trade Value (sample): ${total_trade_value:,.2f}")
        print(f"💵 Average Trade Value: ${avg_trade_value:,.2f}")
    
    # Countries
    if 'Хүлээн авагч улс' in df.columns:
        unique_countries = df['Хүлээн авагч улс'].nunique()
        print(f"🌍 Unique Destination Countries: {unique_countries}")
    
    # Companies
    if 'Хүлээн авагч' in df.columns:
        unique_companies = df['Хүлээн авагч'].nunique()
        print(f"🏢 Unique Receiving Companies: {unique_companies}")
    
    # Products
    if 'Барааны код' in df.columns:
        unique_products = df['Барааны код'].nunique()
        print(f"📦 Unique Product Codes: {unique_products}")
    
    # Time period
    if 'Он' in df.columns and 'Сар' in df.columns:
        years = df['Он'].unique()
        months = df['Сар'].unique()
        print(f"📅 Time Period: {sorted([y for y in years if pd.notna(y)])}, Months: {sorted([m for m in months if pd.notna(m)])}")

def create_detailed_report(df, csv_filename):
    """Create a detailed analysis report"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_filename = f"detailed_trade_analysis_{timestamp}.md"
    
    print(f"\n📄 Creating detailed report: {report_filename}")
    
    with open(report_filename, 'w', encoding='utf-8') as f:
        f.write("# Detailed Mongolian Trade Data Analysis\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Data Source:** {csv_filename}\n")
        f.write(f"**Analysis Sample:** {len(df):,} records\n\n")
        
        f.write("## Key Findings\n\n")
        
        # Trade direction
        if 'Экспорт/Импорт' in df.columns:
            trade_counts = df['Экспорт/Импорт'].value_counts()
            f.write("### Trade Direction\n")
            for direction, count in trade_counts.items():
                pct = (count / len(df)) * 100
                f.write(f"- **{direction}:** {count:,} records ({pct:.1f}%)\n")
            f.write("\n")
        
        # Financial summary
        if 'Статистик дүн/USD/' in df.columns:
            trade_values = pd.to_numeric(df['Статистик дүн/USD/'], errors='coerce')
            f.write("### Financial Overview\n")
            f.write(f"- **Total Trade Value (sample):** ${trade_values.sum():,.2f}\n")
            f.write(f"- **Average Transaction Value:** ${trade_values.mean():,.2f}\n")
            f.write(f"- **Median Transaction Value:** ${trade_values.median():,.2f}\n")
            f.write(f"- **Largest Transaction:** ${trade_values.max():,.2f}\n\n")
        
        # Top countries
        if 'Хүлээн авагч улс' in df.columns:
            f.write("### Top Destination Countries\n")
            top_countries = df['Хүлээн авагч улс'].value_counts().head(10)
            for i, (country, count) in enumerate(top_countries.items(), 1):
                if pd.notna(country):
                    pct = (count / len(df)) * 100
                    f.write(f"{i}. **{country}:** {count:,} shipments ({pct:.1f}%)\n")
            f.write("\n")
        
        # Top products
        if 'Барааны код' in df.columns:
            f.write("### Top Product Categories (by HS Code)\n")
            top_products = df['Барааны код'].value_counts().head(10)
            for i, (code, count) in enumerate(top_products.items(), 1):
                if pd.notna(code):
                    pct = (count / len(df)) * 100
                    f.write(f"{i}. **{code}:** {count:,} shipments ({pct:.1f}%)\n")
            f.write("\n")
        
        f.write("## Data Quality Notes\n\n")
        missing_summary = df.isnull().sum()
        missing_pct = (missing_summary / len(df)) * 100
        high_missing = missing_pct[missing_pct > 20].sort_values(ascending=False)
        
        if len(high_missing) > 0:
            f.write("### Columns with Significant Missing Data (>20%)\n")
            for col, pct in high_missing.items():
                f.write(f"- **{col}:** {pct:.1f}% missing\n")
            f.write("\n")
        
        f.write("## Recommendations for Further Analysis\n\n")
        f.write("1. **Trade Balance Analysis:** Compare export vs import values by country\n")
        f.write("2. **Seasonal Trends:** Analyze monthly patterns in trade volumes\n")
        f.write("3. **Product Concentration:** Identify Mongolia's key export products\n")
        f.write("4. **Company Analysis:** Profile major trading companies\n")
        f.write("5. **Tax Revenue Analysis:** Examine customs duties and tax collections\n")
        f.write("6. **Supply Chain Analysis:** Map trade routes and transportation methods\n")
    
    return report_filename

def main():
    csv_file = "import 202504_06.csv"
    
    # Load and analyze data
    df = load_and_analyze_data(csv_file, sample_size=15000)
    
    # Perform various analyses
    analyze_trade_flows(df)
    analyze_products(df)
    analyze_companies(df)
    analyze_financial_data(df)
    analyze_temporal_patterns(df)
    analyze_quantities_weights(df)
    
    # Generate summary
    generate_executive_summary(df)
    
    # Create detailed report
    report_file = create_detailed_report(df, csv_file)
    
    print(f"\n🎉 DETAILED ANALYSIS COMPLETE!")
    print("=" * 60)
    print(f"📊 Analyzed: {len(df):,} records from {csv_file}")
    print(f"📄 Detailed Report: {report_file}")
    print(f"💾 Main Data Source: {csv_file} (837,664 total records)")

if __name__ == "__main__":
    main()
