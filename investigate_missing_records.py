#!/usr/bin/env python3
"""
Investigate where the missing 557,702 records went during weekly organization
"""

import pandas as pd
import numpy as np
from datetime import datetime

def investigate_missing_records():
    """Investigate what happened to the missing records"""
    
    print("🔍 INVESTIGATING MISSING RECORDS")
    print("=" * 60)
    
    csv_file = "import 202504_06.csv"
    
    # First, get basic file info
    print(f"📊 Analyzing file: {csv_file}")
    
    # Count total lines efficiently
    with open(csv_file, 'r') as f:
        total_lines = sum(1 for line in f)
    total_records = total_lines - 1  # Subtract header
    
    print(f"Total records in original file: {total_records:,}")
    print(f"Records in weekly files: 279,961")
    print(f"Missing records: {total_records - 279961:,}")
    print(f"Missing percentage: {((total_records - 279961)/total_records)*100:.1f}%")
    
    # Analyze date column in chunks
    print(f"\n📅 Analyzing date column in chunks...")
    
    date_col = 'Зөвшөөрсөн/ Татгалзсан огноо'
    chunk_size = 50000
    
    total_processed = 0
    null_dates = 0
    non_null_dates = 0
    parseable_dates = 0
    unparseable_dates = 0
    
    date_samples = []
    unparseable_samples = []
    
    try:
        for chunk_num, chunk in enumerate(pd.read_csv(csv_file, chunksize=chunk_size), 1):
            print(f"  Processing chunk {chunk_num} ({len(chunk):,} records)...")
            
            total_processed += len(chunk)
            
            if date_col in chunk.columns:
                # Count nulls
                chunk_nulls = chunk[date_col].isnull().sum()
                chunk_non_nulls = chunk[date_col].count()
                
                null_dates += chunk_nulls
                non_null_dates += chunk_non_nulls
                
                # Try to parse non-null dates
                if chunk_non_nulls > 0:
                    non_null_chunk = chunk[chunk[date_col].notna()]
                    parsed = pd.to_datetime(non_null_chunk[date_col], format='%d-%b-%y', errors='coerce')
                    
                    chunk_parseable = parsed.count()
                    chunk_unparseable = len(non_null_chunk) - chunk_parseable
                    
                    parseable_dates += chunk_parseable
                    unparseable_dates += chunk_unparseable
                    
                    # Collect samples
                    if len(date_samples) < 10:
                        date_samples.extend(non_null_chunk[date_col].head(5).tolist())
                    
                    if chunk_unparseable > 0 and len(unparseable_samples) < 10:
                        unparseable_chunk = non_null_chunk[parsed.isna()]
                        unparseable_samples.extend(unparseable_chunk[date_col].head(5).tolist())
            
            # Stop after processing enough to get a good sample
            if chunk_num >= 20:  # Process first 1M records
                print(f"  Stopping after {total_processed:,} records for analysis...")
                break
    
    except Exception as e:
        print(f"❌ Error processing chunks: {e}")
        return
    
    print(f"\n📊 ANALYSIS RESULTS (from {total_processed:,} records):")
    print(f"Null dates: {null_dates:,} ({(null_dates/total_processed)*100:.1f}%)")
    print(f"Non-null dates: {non_null_dates:,} ({(non_null_dates/total_processed)*100:.1f}%)")
    print(f"Parseable dates: {parseable_dates:,} ({(parseable_dates/total_processed)*100:.1f}%)")
    print(f"Unparseable dates: {unparseable_dates:,} ({(unparseable_dates/total_processed)*100:.1f}%)")
    
    print(f"\n📝 SAMPLE DATE VALUES:")
    for i, sample in enumerate(date_samples[:10], 1):
        print(f"  {i}. \"{sample}\"")
    
    if unparseable_samples:
        print(f"\n❌ SAMPLE UNPARSEABLE DATES:")
        for i, sample in enumerate(unparseable_samples[:10], 1):
            print(f"  {i}. \"{sample}\"")
    
    # Extrapolate to full dataset
    if total_processed > 0:
        estimated_parseable = int((parseable_dates / total_processed) * total_records)
        estimated_unparseable = int((unparseable_dates / total_processed) * total_records)
        estimated_null = int((null_dates / total_processed) * total_records)
        
        print(f"\n🔮 EXTRAPOLATED TO FULL DATASET:")
        print(f"Estimated parseable dates: {estimated_parseable:,}")
        print(f"Estimated unparseable dates: {estimated_unparseable:,}")
        print(f"Estimated null dates: {estimated_null:,}")
        print(f"Total estimated: {estimated_parseable + estimated_unparseable + estimated_null:,}")
        
        print(f"\n💡 EXPLANATION OF MISSING RECORDS:")
        print(f"Weekly files contain: 279,961 records")
        print(f"Estimated parseable: {estimated_parseable:,}")
        print(f"Difference: {estimated_parseable - 279961:,}")
        
        if estimated_parseable > 279961:
            print(f"✅ This suggests some parseable dates were outside April 2025")
        else:
            print(f"❓ This suggests our parsing logic may need adjustment")

def check_other_date_columns():
    """Check if there are other date columns we could use"""
    
    print(f"\n🔍 CHECKING OTHER DATE COLUMNS...")
    
    # Load just the header to see column names
    df_header = pd.read_csv("import 202504_06.csv", nrows=0)
    
    date_related_cols = []
    for col in df_header.columns:
        if any(word in col.lower() for word in ['date', 'огноо', 'он', 'сар']):
            date_related_cols.append(col)
    
    print(f"Found {len(date_related_cols)} date-related columns:")
    for i, col in enumerate(date_related_cols, 1):
        print(f"  {i}. {col}")
    
    # Sample a few records to check these columns
    df_sample = pd.read_csv("import 202504_06.csv", nrows=1000)
    
    print(f"\n📊 SAMPLE DATA FROM DATE COLUMNS:")
    for col in date_related_cols[:5]:  # Check first 5
        if col in df_sample.columns:
            non_null = df_sample[col].count()
            total = len(df_sample)
            print(f"\n{col}:")
            print(f"  Non-null: {non_null}/{total} ({(non_null/total)*100:.1f}%)")
            if non_null > 0:
                samples = df_sample[col].dropna().head(5).tolist()
                for j, sample in enumerate(samples, 1):
                    print(f"    {j}. \"{sample}\"")

def main():
    """Main investigation function"""
    
    investigate_missing_records()
    check_other_date_columns()
    
    print(f"\n🎯 SUMMARY:")
    print(f"The missing 557,702 records are likely due to:")
    print(f"1. Null/missing dates in the approval/rejection column")
    print(f"2. Unparseable date formats")
    print(f"3. Dates outside the April 2025 range")
    print(f"4. Different date formats that our parser couldn't handle")
    
    print(f"\n💡 RECOMMENDATIONS:")
    print(f"1. Use alternative date columns if available")
    print(f"2. Improve date parsing to handle more formats")
    print(f"3. Include records with null dates in a separate 'unknown_date' file")
    print(f"4. Expand date range if data covers more than April 2025")

if __name__ == "__main__":
    main()
