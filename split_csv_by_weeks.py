#!/usr/bin/env python3
"""
Split the large CSV file into separate files by week
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import sys

def analyze_date_columns(csv_file, sample_size=5000):
    """Analyze date columns to understand the data structure"""
    print(f"🔍 Analyzing date structure in {csv_file}")
    print("=" * 60)
    
    # Load sample
    df_sample = pd.read_csv(csv_file, nrows=sample_size)
    
    # Key date columns to examine
    date_cols = ['Зөвшөөрсөн/ Татгалзсан огноо', 'Мэдүүлсэн огноо']
    
    for col in date_cols:
        if col in df_sample.columns:
            print(f"\n📅 {col}:")
            print(f"  Sample values: {df_sample[col].dropna().head().tolist()}")
            print(f"  Unique values: {df_sample[col].nunique()}")
            print(f"  Non-null count: {df_sample[col].count()}")
            
            # Try to parse dates
            try:
                if col == 'Зөвшөөрсөн/ Татгалзсан огноо':
                    # Format like "04-APR-25"
                    parsed_dates = pd.to_datetime(df_sample[col], format='%d-%b-%y', errors='coerce')
                else:
                    # Try automatic parsing
                    parsed_dates = pd.to_datetime(df_sample[col], errors='coerce')
                
                valid_dates = parsed_dates.dropna()
                if len(valid_dates) > 0:
                    print(f"  Date range: {valid_dates.min()} to {valid_dates.max()}")
                    print(f"  Parsed successfully: {len(valid_dates)}/{len(df_sample)} records")
                else:
                    print(f"  ❌ Could not parse dates")
            except Exception as e:
                print(f"  ❌ Error parsing dates: {e}")
    
    return df_sample

def get_week_number(date):
    """Get week number and year for a given date"""
    if pd.isna(date):
        return None, None
    
    # Get ISO week number
    year, week, _ = date.isocalendar()
    return year, week

def split_csv_by_weeks(csv_file, date_column='Зөвшөөрсөн/ Татгалзсан огноо', chunk_size=10000):
    """Split CSV file by weeks using the specified date column"""
    
    print(f"\n🔄 Splitting {csv_file} by weeks...")
    print(f"📅 Using date column: {date_column}")
    print(f"📦 Processing in chunks of {chunk_size:,} rows")
    print("=" * 60)
    
    # Create output directory
    output_dir = "weekly_data"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📁 Created directory: {output_dir}")
    
    # Dictionary to store data for each week
    weekly_data = {}
    total_processed = 0
    chunk_count = 0
    
    # Process file in chunks
    try:
        for chunk in pd.read_csv(csv_file, chunksize=chunk_size):
            chunk_count += 1
            print(f"  Processing chunk {chunk_count} ({len(chunk):,} rows)...")
            
            # Parse the date column
            if date_column == 'Зөвшөөрсөн/ Татгалзсан огноо':
                # Format like "04-APR-25"
                chunk['parsed_date'] = pd.to_datetime(chunk[date_column], format='%d-%b-%y', errors='coerce')
            else:
                # Try automatic parsing for other date columns
                chunk['parsed_date'] = pd.to_datetime(chunk[date_column], errors='coerce')
            
            # Group by week
            for idx, row in chunk.iterrows():
                date_val = row['parsed_date']
                if pd.notna(date_val):
                    year, week = get_week_number(date_val)
                    if year and week:
                        week_key = f"{year}_W{week:02d}"
                        
                        if week_key not in weekly_data:
                            weekly_data[week_key] = []
                        
                        # Remove the temporary parsed_date column before storing
                        row_data = row.drop('parsed_date').to_dict()
                        weekly_data[week_key].append(row_data)
            
            total_processed += len(chunk)
            
            # Progress update
            if chunk_count % 10 == 0:
                print(f"    Progress: {total_processed:,} rows processed, {len(weekly_data)} weeks found")
    
    except Exception as e:
        print(f"❌ Error processing chunks: {e}")
        return None
    
    print(f"\n✅ Processing complete!")
    print(f"📊 Total rows processed: {total_processed:,}")
    print(f"📅 Weeks found: {len(weekly_data)}")
    
    # Save each week to separate CSV file
    print(f"\n💾 Saving weekly CSV files...")
    
    saved_files = []
    for week_key, week_records in weekly_data.items():
        if len(week_records) > 0:
            # Convert to DataFrame
            week_df = pd.DataFrame(week_records)
            
            # Create filename
            filename = f"{output_dir}/trade_data_{week_key}.csv"
            
            # Save to CSV
            week_df.to_csv(filename, index=False)
            
            saved_files.append({
                'file': filename,
                'week': week_key,
                'records': len(week_records),
                'date_range': f"{week_df['parsed_date'].min()} to {week_df['parsed_date'].max()}" if 'parsed_date' in week_df.columns else "N/A"
            })
            
            print(f"  ✅ {filename}: {len(week_records):,} records")
    
    return saved_files

def generate_weekly_summary(saved_files):
    """Generate a summary report of the weekly files"""
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    summary_file = f"weekly_split_summary_{timestamp}.md"
    
    print(f"\n📄 Generating summary report: {summary_file}")
    
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write("# Weekly CSV Split Summary Report\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Source File:** import 202504_06.csv\n")
        f.write(f"**Total Weekly Files:** {len(saved_files)}\n\n")
        
        f.write("## Weekly Files Created\n\n")
        f.write("| Week | Filename | Records | File Size |\n")
        f.write("|------|----------|---------|----------|\n")
        
        total_records = 0
        for file_info in sorted(saved_files, key=lambda x: x['week']):
            file_size = os.path.getsize(file_info['file']) / (1024*1024)  # MB
            total_records += file_info['records']
            
            f.write(f"| {file_info['week']} | {file_info['file']} | {file_info['records']:,} | {file_size:.1f} MB |\n")
        
        f.write(f"\n**Total Records:** {total_records:,}\n\n")
        
        f.write("## Usage Instructions\n\n")
        f.write("Each weekly CSV file contains:\n")
        f.write("- All original columns from the source data\n")
        f.write("- Records filtered by the approval/rejection date\n")
        f.write("- Same data structure as the original file\n\n")
        
        f.write("### Loading Weekly Data\n\n")
        f.write("```python\n")
        f.write("import pandas as pd\n\n")
        f.write("# Load specific week\n")
        f.write("week_data = pd.read_csv('weekly_data/trade_data_2025_W15.csv')\n\n")
        f.write("# Load all weeks\n")
        f.write("import glob\n")
        f.write("all_files = glob.glob('weekly_data/trade_data_*.csv')\n")
        f.write("all_data = pd.concat([pd.read_csv(f) for f in all_files])\n")
        f.write("```\n\n")
        
        f.write("## Week Definitions\n\n")
        f.write("- Weeks are defined using ISO 8601 standard (Monday as first day)\n")
        f.write("- Week numbers are formatted as YYYY_WXX (e.g., 2025_W15)\n")
        f.write("- Records are grouped by approval/rejection date\n")
    
    return summary_file

def main():
    csv_file = "import 202504_06.csv"
    
    if not os.path.exists(csv_file):
        print(f"❌ File not found: {csv_file}")
        return
    
    # Step 1: Analyze date structure
    sample_df = analyze_date_columns(csv_file)
    
    # Step 2: Split by weeks
    saved_files = split_csv_by_weeks(csv_file, date_column='Зөвшөөрсөн/ Татгалзсан огноо')
    
    if saved_files:
        # Step 3: Generate summary
        summary_file = generate_weekly_summary(saved_files)
        
        print(f"\n🎉 WEEKLY SPLIT COMPLETE!")
        print("=" * 60)
        print(f"📊 Original file: {csv_file}")
        print(f"📁 Output directory: weekly_data/")
        print(f"📄 Summary report: {summary_file}")
        print(f"📅 Weekly files created: {len(saved_files)}")
        
        # Show file list
        print(f"\n📋 Weekly CSV files:")
        for file_info in sorted(saved_files, key=lambda x: x['week']):
            file_size = os.path.getsize(file_info['file']) / (1024*1024)
            print(f"  {file_info['week']}: {file_info['records']:,} records ({file_size:.1f} MB)")

if __name__ == "__main__":
    main()
