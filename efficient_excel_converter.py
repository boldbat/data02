#!/usr/bin/env python3
"""
Efficient Excel to CSV converter and analyzer for large files
"""

import pandas as pd
import numpy as np
import openpyxl
import os
import sys
from datetime import datetime
import json

def get_excel_info(filename):
    """Get basic information about the Excel file"""
    print(f"📊 Analyzing Excel file: {filename}")
    print("=" * 60)
    
    # File size
    file_size_mb = os.path.getsize(filename) / (1024*1024)
    print(f"📁 File size: {file_size_mb:.2f} MB")
    
    # Load workbook in read-only mode
    wb = openpyxl.load_workbook(filename, read_only=True)
    print(f"📋 Worksheets: {wb.sheetnames}")
    
    ws = wb.active
    print(f"📄 Active sheet: {ws.title}")
    print(f"📏 Dimensions: {ws.max_row:,} rows × {ws.max_column} columns")
    
    # Get column headers
    headers = []
    for row in ws.iter_rows(min_row=1, max_row=1, values_only=True):
        headers = [str(cell) if cell is not None else f"Column_{i}" for i, cell in enumerate(row)]
        break
    
    print(f"📝 Column headers ({len(headers)} columns):")
    for i, header in enumerate(headers[:10], 1):  # Show first 10
        print(f"  {i:2d}. {header}")
    if len(headers) > 10:
        print(f"  ... and {len(headers) - 10} more columns")
    
    wb.close()
    return {
        'file_size_mb': file_size_mb,
        'worksheets': wb.sheetnames,
        'rows': ws.max_row,
        'columns': ws.max_column,
        'headers': headers
    }

def convert_excel_to_csv_chunked(filename, chunk_size=10000):
    """Convert Excel to CSV in chunks to handle large files"""
    print(f"\n🔄 Converting Excel to CSV in chunks of {chunk_size:,} rows...")
    
    csv_filename = filename.replace('.xlsx', '.csv').replace('.xls', '.csv')
    
    try:
        # Read in chunks and write to CSV
        chunk_list = []
        chunk_count = 0
        
        for chunk in pd.read_excel(filename, chunksize=chunk_size):
            chunk_count += 1
            print(f"  Processing chunk {chunk_count} ({len(chunk):,} rows)...")
            
            if chunk_count == 1:
                # First chunk - write with header
                chunk.to_csv(csv_filename, index=False, mode='w')
            else:
                # Subsequent chunks - append without header
                chunk.to_csv(csv_filename, index=False, mode='a', header=False)
        
        print(f"✅ Successfully converted to CSV: {csv_filename}")
        return csv_filename
        
    except Exception as e:
        print(f"❌ Error during conversion: {e}")
        print("🔄 Trying alternative method...")
        
        # Alternative method: read all at once but with specific engine
        try:
            df = pd.read_excel(filename, engine='openpyxl')
            df.to_csv(csv_filename, index=False)
            print(f"✅ Successfully converted to CSV: {csv_filename}")
            return csv_filename
        except Exception as e2:
            print(f"❌ Alternative method also failed: {e2}")
            return None

def analyze_csv_sample(csv_filename, sample_size=1000):
    """Analyze a sample of the CSV data"""
    print(f"\n🔍 Analyzing CSV sample ({sample_size:,} rows)...")
    
    try:
        # Read a sample
        df_sample = pd.read_csv(csv_filename, nrows=sample_size)
        
        print(f"📊 Sample shape: {df_sample.shape}")
        print(f"📋 Columns: {len(df_sample.columns)}")
        
        # Data types
        print(f"\n📈 Data types:")
        dtype_counts = df_sample.dtypes.value_counts()
        for dtype, count in dtype_counts.items():
            print(f"  {dtype}: {count} columns")
        
        # Missing values
        print(f"\n❓ Missing values in sample:")
        missing = df_sample.isnull().sum()
        missing_pct = (missing / len(df_sample)) * 100
        top_missing = missing[missing > 0].sort_values(ascending=False).head(10)
        
        for col, count in top_missing.items():
            pct = missing_pct[col]
            print(f"  {col}: {count} ({pct:.1f}%)")
        
        # Numeric columns summary
        numeric_cols = df_sample.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            print(f"\n📊 Numeric columns ({len(numeric_cols)}):")
            for col in numeric_cols[:5]:  # Show first 5
                stats = df_sample[col].describe()
                print(f"  {col}: min={stats['min']:.2f}, max={stats['max']:.2f}, mean={stats['mean']:.2f}")
        
        # Categorical columns
        categorical_cols = df_sample.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            print(f"\n🏷️  Categorical columns ({len(categorical_cols)}):")
            for col in categorical_cols[:5]:  # Show first 5
                unique_count = df_sample[col].nunique()
                print(f"  {col}: {unique_count} unique values")
                if unique_count <= 5:
                    print(f"    Values: {list(df_sample[col].unique())}")
        
        return df_sample
        
    except Exception as e:
        print(f"❌ Error analyzing CSV: {e}")
        return None

def generate_comprehensive_report(excel_info, csv_filename, sample_df):
    """Generate a comprehensive analysis report"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_filename = f"import_data_analysis_report_{timestamp}.md"
    
    print(f"\n📄 Generating comprehensive report: {report_filename}")
    
    with open(report_filename, 'w', encoding='utf-8') as f:
        f.write("# Import Data Analysis Report\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Source File:** import 202504_06.xlsx\n")
        f.write(f"**CSV File:** {csv_filename}\n\n")
        
        f.write("## Executive Summary\n\n")
        f.write("This report analyzes Mongolian import/export trade data from April-June 2025. ")
        f.write("The dataset contains detailed customs and trade information including product codes, ")
        f.write("companies, countries, values, and various trade-related metrics.\n\n")
        
        f.write("## Dataset Overview\n\n")
        f.write(f"- **File Size:** {excel_info['file_size_mb']:.2f} MB\n")
        f.write(f"- **Total Records:** {excel_info['rows']:,}\n")
        f.write(f"- **Total Columns:** {excel_info['columns']}\n")
        f.write(f"- **Worksheets:** {', '.join(excel_info['worksheets'])}\n\n")
        
        f.write("## Data Structure\n\n")
        f.write("### Key Columns\n\n")
        
        # Categorize columns
        key_columns = {
            "Trade Information": ["Экспорт/Импорт", "Он", "Сар", "Мэдүүлсэн огноо"],
            "Product Information": ["Барааны код", "Барааны нэр", "Брэнд", "Ангилал"],
            "Company Information": ["Хүлээн авагч", "Мэдүүлэгч байгууллага"],
            "Geographic Information": ["Гарал үүсэл", "Илгээгч улс", "Хүлээн авагч улс"],
            "Financial Information": ["Статистик дүн/USD/", "Гаалийн нэгж үнэ", "НӨАТ", "Гааль"],
            "Quantity Information": ["Цэвэр жин", "Бохир жин", "х/нэгж"]
        }
        
        for category, columns in key_columns.items():
            f.write(f"**{category}:**\n")
            for col in columns:
                if col in excel_info['headers']:
                    f.write(f"- {col}\n")
            f.write("\n")
        
        if sample_df is not None:
            f.write("## Sample Data Analysis\n\n")
            
            # Trade direction analysis
            if 'Экспорт/Импорт' in sample_df.columns:
                trade_counts = sample_df['Экспорт/Импорт'].value_counts()
                f.write("### Trade Direction\n\n")
                for direction, count in trade_counts.items():
                    pct = (count / len(sample_df)) * 100
                    f.write(f"- **{direction}:** {count:,} records ({pct:.1f}%)\n")
                f.write("\n")
            
            # Top countries
            if 'Хүлээн авагч улс' in sample_df.columns:
                top_countries = sample_df['Хүлээн авагч улс'].value_counts().head(10)
                f.write("### Top Destination Countries (Sample)\n\n")
                for country, count in top_countries.items():
                    pct = (count / len(sample_df)) * 100
                    f.write(f"- **{country}:** {count:,} records ({pct:.1f}%)\n")
                f.write("\n")
            
            # Product categories
            if 'Ангилал' in sample_df.columns:
                categories = sample_df['Ангилал'].value_counts().head(10)
                f.write("### Top Product Categories (Sample)\n\n")
                for category, count in categories.items():
                    if pd.notna(category):
                        pct = (count / len(sample_df)) * 100
                        f.write(f"- **{category}:** {count:,} records ({pct:.1f}%)\n")
                f.write("\n")
        
        f.write("## Data Quality Assessment\n\n")
        if sample_df is not None:
            missing_summary = sample_df.isnull().sum()
            missing_pct = (missing_summary / len(sample_df)) * 100
            high_missing = missing_pct[missing_pct > 50].sort_values(ascending=False)
            
            if len(high_missing) > 0:
                f.write("### Columns with High Missing Values (>50%)\n\n")
                for col, pct in high_missing.items():
                    f.write(f"- **{col}:** {pct:.1f}% missing\n")
                f.write("\n")
        
        f.write("## Recommendations\n\n")
        f.write("1. **Data Cleaning:** Address missing values in key columns\n")
        f.write("2. **Analysis Focus:** Concentrate on trade flows, product categories, and country relationships\n")
        f.write("3. **Time Series:** Analyze trends over the April-June 2025 period\n")
        f.write("4. **Value Analysis:** Examine trade values and tax implications\n")
        f.write("5. **Company Analysis:** Identify top trading companies and patterns\n\n")
        
        f.write("## Next Steps\n\n")
        f.write("- Perform detailed trade flow analysis\n")
        f.write("- Create visualizations for key metrics\n")
        f.write("- Analyze seasonal patterns\n")
        f.write("- Identify anomalies or unusual patterns\n")
        f.write("- Generate executive dashboard\n")
    
    print(f"✅ Report generated: {report_filename}")
    return report_filename

def main():
    filename = "import 202504_06.xlsx"
    
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return
    
    # Step 1: Get Excel file information
    excel_info = get_excel_info(filename)
    
    # Step 2: Convert to CSV
    csv_filename = convert_excel_to_csv_chunked(filename, chunk_size=5000)
    
    if csv_filename:
        # Step 3: Analyze sample
        sample_df = analyze_csv_sample(csv_filename, sample_size=2000)
        
        # Step 4: Generate report
        report_file = generate_comprehensive_report(excel_info, csv_filename, sample_df)
        
        print("\n" + "="*60)
        print("🎉 ANALYSIS COMPLETE!")
        print("="*60)
        print(f"📊 Original Excel: {filename} ({excel_info['file_size_mb']:.2f} MB)")
        print(f"💾 CSV File: {csv_filename}")
        print(f"📄 Analysis Report: {report_file}")
        print(f"📈 Data: {excel_info['rows']:,} rows × {excel_info['columns']} columns")
        print("\n🚀 The CSV file is now your main data source for further analysis!")

if __name__ == "__main__":
    main()
