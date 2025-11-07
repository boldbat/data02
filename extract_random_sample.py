#!/usr/bin/env python3
"""
Extract 500 random rows from W14 data with all columns
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os

def extract_random_sample():
    """Extract 500 random rows from W14 data"""
    
    print("🎲 EXTRACTING 500 RANDOM ROWS FROM W14 DATA")
    print("=" * 60)
    
    # Input file
    input_file = "/Users/paami/Documents/github/sharewallet/complete_weekly_data/complete_trade_data_2025_W14.csv"
    
    # Output file
    output_file = "W14_random_sample_500_rows.csv"
    
    print(f"📊 Input file: {input_file}")
    print(f"💾 Output file: {output_file}")
    
    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"❌ Input file not found: {input_file}")
        return None
    
    try:
        # Load the data
        print(f"\n📖 Loading W14 data...")
        df = pd.read_csv(input_file)
        
        print(f"✅ Successfully loaded!")
        print(f"📊 Original data: {len(df):,} rows × {len(df.columns)} columns")
        
        # Set random seed for reproducibility
        np.random.seed(42)
        
        # Check if we have at least 500 rows
        if len(df) < 500:
            print(f"⚠️  Warning: File only has {len(df):,} rows, taking all of them")
            sample_df = df.copy()
        else:
            # Extract 500 random rows
            print(f"\n🎲 Extracting 500 random rows...")
            sample_df = df.sample(n=500, random_state=42)
            print(f"✅ Random sample extracted!")
        
        # Save the sample
        print(f"\n💾 Saving sample to {output_file}...")
        sample_df.to_csv(output_file, index=False)
        
        # Get file info
        output_size = os.path.getsize(output_file) / (1024*1024)  # MB
        
        print(f"✅ Sample saved successfully!")
        print(f"📊 Sample data: {len(sample_df):,} rows × {len(sample_df.columns)} columns")
        print(f"💾 File size: {output_size:.2f} MB")
        
        # Show sample info
        print(f"\n📋 SAMPLE INFORMATION:")
        print(f"Columns included: {len(sample_df.columns)}")
        print(f"Random seed used: 42 (for reproducibility)")
        
        # Show first few column names
        print(f"\n📝 COLUMN NAMES (first 10):")
        for i, col in enumerate(sample_df.columns[:10], 1):
            print(f"  {i:2d}. {col}")
        
        if len(sample_df.columns) > 10:
            print(f"  ... and {len(sample_df.columns) - 10} more columns")
        
        # Show sample of data
        print(f"\n👀 SAMPLE DATA PREVIEW:")
        print("First 3 rows of key columns:")
        
        # Show key columns if they exist
        key_columns = ['Экспорт/Импорт', 'Барааны нэр', 'Статистик дүн/USD/', 'Хүлээн авагч улс']
        available_key_cols = [col for col in key_columns if col in sample_df.columns]
        
        if available_key_cols:
            preview_df = sample_df[available_key_cols].head(3)
            for i, (idx, row) in enumerate(preview_df.iterrows(), 1):
                print(f"\nRow {i}:")
                for col in available_key_cols:
                    value = str(row[col])[:50] + "..." if len(str(row[col])) > 50 else str(row[col])
                    print(f"  {col}: {value}")
        
        # Show date range if date column exists
        date_col = 'Зөвшөөрсөн/ Татгалзсан огноо'
        if date_col in sample_df.columns:
            print(f"\n📅 DATE RANGE IN SAMPLE:")
            # Try to parse dates
            try:
                sample_df['temp_date'] = pd.to_datetime(sample_df[date_col], errors='coerce')
                valid_dates = sample_df['temp_date'].dropna()
                if len(valid_dates) > 0:
                    print(f"Date range: {valid_dates.min().strftime('%Y-%m-%d')} to {valid_dates.max().strftime('%Y-%m-%d')}")
                    print(f"Valid dates: {len(valid_dates)}/{len(sample_df)}")
                else:
                    print("No valid dates found in sample")
            except Exception as e:
                print(f"Could not parse dates: {e}")
        
        return output_file
        
    except Exception as e:
        print(f"❌ Error processing file: {e}")
        return None

def create_sample_report(output_file):
    """Create a report about the random sample"""
    
    if not output_file:
        return
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = f"W14_random_sample_report_{timestamp}.md"
    
    print(f"\n📄 Creating sample report: {report_file}")
    
    # Load the sample to get info
    sample_df = pd.read_csv(output_file)
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("# W14 Random Sample Report\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Source File:** complete_trade_data_2025_W14.csv\n")
        f.write(f"**Sample File:** {output_file}\n")
        f.write(f"**Sample Size:** {len(sample_df):,} rows\n")
        f.write(f"**Random Seed:** 42 (for reproducibility)\n\n")
        
        f.write("## Sample Information\n\n")
        f.write(f"- **Rows:** {len(sample_df):,}\n")
        f.write(f"- **Columns:** {len(sample_df.columns)}\n")
        f.write(f"- **File Size:** {os.path.getsize(output_file) / (1024*1024):.2f} MB\n")
        f.write(f"- **Sampling Method:** Random sampling without replacement\n\n")
        
        f.write("## Column List\n\n")
        f.write("| # | Column Name |\n")
        f.write("|---|-------------|\n")
        
        for i, col in enumerate(sample_df.columns, 1):
            f.write(f"| {i} | {col} |\n")
        
        f.write(f"\n## Data Quality\n\n")
        
        # Check for missing values
        missing_summary = sample_df.isnull().sum()
        missing_cols = missing_summary[missing_summary > 0]
        
        if len(missing_cols) > 0:
            f.write("### Columns with Missing Values\n\n")
            f.write("| Column | Missing Count | Missing % |\n")
            f.write("|--------|---------------|----------|\n")
            
            for col, count in missing_cols.items():
                pct = (count / len(sample_df)) * 100
                f.write(f"| {col} | {count} | {pct:.1f}% |\n")
        else:
            f.write("✅ No missing values found in sample\n")
        
        f.write(f"\n## Usage\n\n")
        f.write("### Load Sample Data\n")
        f.write("```python\n")
        f.write("import pandas as pd\n\n")
        f.write(f"# Load the random sample\n")
        f.write(f"sample_df = pd.read_csv('{output_file}')\n")
        f.write("print(f'Sample size: {len(sample_df):,} rows')\n")
        f.write("print(f'Columns: {len(sample_df.columns)}')\n")
        f.write("```\n\n")
        
        f.write("### Analyze Sample\n")
        f.write("```python\n")
        f.write("# Basic analysis\n")
        f.write("print(sample_df.info())\n")
        f.write("print(sample_df.describe())\n\n")
        f.write("# Check trade direction\n")
        f.write("if 'Экспорт/Импорт' in sample_df.columns:\n")
        f.write("    print(sample_df['Экспорт/Импорт'].value_counts())\n\n")
        f.write("# Check top products\n")
        f.write("if 'Барааны нэр' in sample_df.columns:\n")
        f.write("    print(sample_df['Барааны нэр'].value_counts().head())\n")
        f.write("```\n\n")
        
        f.write("## Notes\n\n")
        f.write("- This sample is representative of the full W14 dataset\n")
        f.write("- Random seed 42 ensures reproducible results\n")
        f.write("- All original columns are preserved\n")
        f.write("- Sample can be used for testing, analysis, or development\n")
    
    return report_file

def main():
    """Main function"""
    
    # Extract random sample
    output_file = extract_random_sample()
    
    if output_file:
        # Create report
        report_file = create_sample_report(output_file)
        
        print(f"\n🎉 RANDOM SAMPLE EXTRACTION COMPLETE!")
        print("=" * 60)
        print(f"📊 Sample file: {output_file}")
        print(f"📄 Report file: {report_file}")
        print(f"🎲 Sample size: 500 rows (or all available if less)")
        print(f"📋 All columns included")
        print(f"✅ Ready for analysis!")
        
        # Show how to use
        print(f"\n💻 HOW TO USE:")
        print(f"import pandas as pd")
        print(f"df = pd.read_csv('{output_file}')")
        print(f"print(f'Sample: {{len(df):,}} rows × {{len(df.columns)}} columns')")

if __name__ == "__main__":
    main()
