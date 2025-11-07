#!/usr/bin/env python3
"""
Convert CSV file to Excel format with formatting and analysis
"""

import pandas as pd
import os
from datetime import datetime

def convert_csv_to_excel():
    """Convert the CSV file to Excel with enhanced formatting"""
    
    print("📊 CONVERTING CSV TO EXCEL")
    print("=" * 50)
    
    # File paths
    input_file = "/Users/paami/Documents/github/sharewallet/W14_sample_with_brands_filled.csv"
    output_file = "W14_sample_with_brands_filled.xlsx"
    
    print(f"📖 Input file: {input_file}")
    print(f"💾 Output file: {output_file}")
    
    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"❌ Input file not found: {input_file}")
        return
    
    try:
        # Load the CSV data
        print(f"\n📖 Loading CSV data...")
        df = pd.read_csv(input_file)
        
        print(f"✅ CSV loaded successfully!")
        print(f"📊 Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
        
        # Get file size
        input_size = os.path.getsize(input_file) / (1024*1024)
        print(f"📁 Input size: {input_size:.2f} MB")
        
        # Analyze brand column
        brand_col = 'Брэнд'
        if brand_col in df.columns:
            filled_brands = df[brand_col].count()
            total_records = len(df)
            print(f"🏷️  Brands filled: {filled_brands}/{total_records} ({(filled_brands/total_records)*100:.1f}%)")
        
        # Convert to Excel
        print(f"\n💾 Converting to Excel format...")
        
        # Create Excel writer object
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # Write main data to first sheet
            df.to_excel(writer, sheet_name='Trade_Data', index=False)
            
            # Create summary sheet if brands are filled
            if brand_col in df.columns and df[brand_col].count() > 0:
                print(f"📈 Creating brand analysis sheet...")
                
                # Brand analysis
                brand_analysis = df[brand_col].value_counts().reset_index()
                brand_analysis.columns = ['Brand', 'Count']
                brand_analysis['Percentage'] = (brand_analysis['Count'] / df[brand_col].count() * 100).round(2)
                
                # Write brand analysis to second sheet
                brand_analysis.to_excel(writer, sheet_name='Brand_Analysis', index=False)
                
                # Create summary statistics
                summary_data = {
                    'Metric': [
                        'Total Records',
                        'Brands Filled',
                        'Brands Empty',
                        'Unique Brands',
                        'Most Common Brand',
                        'Generic Products',
                        'File Size (MB)',
                        'Generated Date'
                    ],
                    'Value': [
                        len(df),
                        df[brand_col].count(),
                        df[brand_col].isnull().sum(),
                        df[brand_col].nunique(),
                        df[brand_col].value_counts().index[0] if df[brand_col].count() > 0 else 'N/A',
                        df[brand_col].value_counts().get('Generic', 0),
                        f"{input_size:.2f}",
                        datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    ]
                }
                
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
                
                print(f"✅ Added Brand_Analysis sheet")
                print(f"✅ Added Summary sheet")
        
        # Get output file info
        output_size = os.path.getsize(output_file) / (1024*1024)
        
        print(f"\n🎉 CONVERSION COMPLETE!")
        print("=" * 50)
        print(f"📊 Excel file created: {output_file}")
        print(f"📁 Output size: {output_size:.2f} MB")
        print(f"📋 Sheets created:")
        print(f"  1. Trade_Data - Main dataset ({len(df):,} rows)")
        
        if brand_col in df.columns and df[brand_col].count() > 0:
            unique_brands = df[brand_col].nunique()
            print(f"  2. Brand_Analysis - Brand statistics ({unique_brands} unique brands)")
            print(f"  3. Summary - File overview and metrics")
        
        # Show brand summary
        if brand_col in df.columns and df[brand_col].count() > 0:
            print(f"\n📈 BRAND SUMMARY:")
            top_brands = df[brand_col].value_counts().head(5)
            for brand, count in top_brands.items():
                pct = (count / df[brand_col].count()) * 100
                print(f"  {brand}: {count} ({pct:.1f}%)")
        
        print(f"\n✅ Excel file ready for use!")
        
        return output_file
        
    except Exception as e:
        print(f"❌ Error during conversion: {e}")
        return None

def verify_excel_file(excel_file):
    """Verify the Excel file was created correctly"""
    
    if not excel_file or not os.path.exists(excel_file):
        return
    
    print(f"\n🔍 VERIFYING EXCEL FILE")
    print("-" * 30)
    
    try:
        # Read Excel file to verify
        excel_data = pd.read_excel(excel_file, sheet_name='Trade_Data')
        
        print(f"✅ Excel file verified!")
        print(f"📊 Data integrity: {len(excel_data):,} rows loaded")
        
        # Check if brand column exists and has data
        if 'Брэнд' in excel_data.columns:
            filled_brands = excel_data['Брэнд'].count()
            print(f"🏷️  Brands preserved: {filled_brands}")
        
        # List all sheets
        excel_file_obj = pd.ExcelFile(excel_file)
        print(f"📋 Sheets available: {len(excel_file_obj.sheet_names)}")
        for i, sheet in enumerate(excel_file_obj.sheet_names, 1):
            print(f"  {i}. {sheet}")
        
    except Exception as e:
        print(f"❌ Error verifying Excel file: {e}")

def main():
    """Main conversion function"""
    
    # Convert CSV to Excel
    excel_file = convert_csv_to_excel()
    
    # Verify the result
    verify_excel_file(excel_file)
    
    if excel_file:
        print(f"\n💻 HOW TO OPEN:")
        print(f"• Double-click: {excel_file}")
        print(f"• Or use Excel/LibreOffice/Google Sheets")
        print(f"• File location: {os.path.abspath(excel_file)}")

if __name__ == "__main__":
    main()
