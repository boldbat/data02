#!/usr/bin/env python3
"""
Script to analyze the import Excel data and convert to CSV
"""

import pandas as pd
import numpy as np
import os
import sys
from datetime import datetime

def analyze_excel_file(filename):
    """Analyze the Excel file and provide detailed information"""
    
    print(f"Analyzing file: {filename}")
    print("=" * 50)
    
    try:
        # Try to read the Excel file
        print("Reading Excel file...")
        df = pd.read_excel(filename)
        
        print(f"✅ Successfully loaded Excel file!")
        print(f"📊 Data shape: {df.shape[0]} rows × {df.shape[1]} columns")
        print()
        
        # Basic information
        print("📋 COLUMN INFORMATION:")
        print("-" * 30)
        for i, col in enumerate(df.columns, 1):
            print(f"{i:2d}. {col}")
        print()
        
        # Data types
        print("🔍 DATA TYPES:")
        print("-" * 30)
        print(df.dtypes)
        print()
        
        # First few rows
        print("👀 FIRST 5 ROWS:")
        print("-" * 30)
        print(df.head())
        print()
        
        # Basic statistics for numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            print("📈 NUMERIC COLUMN STATISTICS:")
            print("-" * 30)
            print(df[numeric_cols].describe())
            print()
        
        # Missing values
        print("❓ MISSING VALUES:")
        print("-" * 30)
        missing = df.isnull().sum()
        missing_pct = (missing / len(df)) * 100
        missing_info = pd.DataFrame({
            'Missing Count': missing,
            'Missing %': missing_pct
        })
        print(missing_info[missing_info['Missing Count'] > 0])
        print()
        
        # Unique values for categorical columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        print("🏷️  CATEGORICAL COLUMNS (sample unique values):")
        print("-" * 30)
        for col in categorical_cols[:5]:  # Show first 5 categorical columns
            unique_count = df[col].nunique()
            print(f"{col}: {unique_count} unique values")
            if unique_count <= 10:
                print(f"  Values: {list(df[col].unique())}")
            else:
                print(f"  Sample: {list(df[col].unique()[:5])}...")
        print()
        
        return df
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        return None

def convert_to_csv(df, original_filename):
    """Convert DataFrame to CSV"""
    if df is None:
        return None
        
    # Create CSV filename
    csv_filename = original_filename.replace('.xlsx', '.csv').replace('.xls', '.csv')
    
    try:
        print(f"💾 Converting to CSV: {csv_filename}")
        df.to_csv(csv_filename, index=False)
        print(f"✅ Successfully saved as {csv_filename}")
        return csv_filename
    except Exception as e:
        print(f"❌ Error saving CSV: {e}")
        return None

def generate_analysis_report(df, filename):
    """Generate a detailed analysis report"""
    if df is None:
        return
        
    report_filename = f"data_analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    
    with open(report_filename, 'w') as f:
        f.write(f"# Data Analysis Report\n\n")
        f.write(f"**File:** {filename}\n")
        f.write(f"**Analysis Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write(f"## Dataset Overview\n\n")
        f.write(f"- **Rows:** {df.shape[0]:,}\n")
        f.write(f"- **Columns:** {df.shape[1]}\n\n")
        
        f.write(f"## Column Information\n\n")
        f.write(f"| # | Column Name | Data Type | Non-Null Count | Null Count | Null % |\n")
        f.write(f"|---|-------------|-----------|----------------|------------|--------|\n")
        
        for i, col in enumerate(df.columns, 1):
            non_null = df[col].count()
            null_count = df[col].isnull().sum()
            null_pct = (null_count / len(df)) * 100
            dtype = str(df[col].dtype)
            f.write(f"| {i} | {col} | {dtype} | {non_null:,} | {null_count:,} | {null_pct:.1f}% |\n")
        
        f.write(f"\n## Data Sample\n\n")
        f.write(f"### First 5 Rows\n\n")
        f.write(df.head().to_markdown())
        f.write(f"\n\n")
        
        # Numeric analysis
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            f.write(f"## Numeric Column Analysis\n\n")
            f.write(df[numeric_cols].describe().to_markdown())
            f.write(f"\n\n")
        
        # Categorical analysis
        categorical_cols = df.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            f.write(f"## Categorical Column Analysis\n\n")
            for col in categorical_cols:
                unique_count = df[col].nunique()
                f.write(f"### {col}\n")
                f.write(f"- **Unique values:** {unique_count:,}\n")
                
                if unique_count <= 20:
                    value_counts = df[col].value_counts().head(10)
                    f.write(f"- **Top values:**\n")
                    for val, count in value_counts.items():
                        pct = (count / len(df)) * 100
                        f.write(f"  - {val}: {count:,} ({pct:.1f}%)\n")
                f.write(f"\n")
    
    print(f"📄 Analysis report saved as: {report_filename}")
    return report_filename

if __name__ == "__main__":
    filename = "import 202504_06.xlsx"
    
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        sys.exit(1)
    
    # Analyze the Excel file
    df = analyze_excel_file(filename)
    
    if df is not None:
        # Convert to CSV
        csv_file = convert_to_csv(df, filename)
        
        # Generate analysis report
        report_file = generate_analysis_report(df, filename)
        
        print("\n" + "="*50)
        print("🎉 ANALYSIS COMPLETE!")
        print("="*50)
        print(f"📊 Original file: {filename}")
        if csv_file:
            print(f"💾 CSV file: {csv_file}")
        if report_file:
            print(f"📄 Report file: {report_file}")
