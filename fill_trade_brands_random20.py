#!/usr/bin/env python3
"""
Fill brands for 20 random records from trade data CSV
Based on the existing cosmetics brand filling script but adapted for trade data
"""

import pandas as pd
import requests
import time
import os
import random
from datetime import datetime

class TradeBrandFiller:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def create_brand_prompt(self, product_name, purpose=None, mark=None, foreign_name=None, company=None):
        """Create optimized prompt for trade product brand prediction"""
        
        prompt = f"""You are an expert in international trade and product brands. Identify the brand for this product:

Product: {product_name}
"""
        
        if foreign_name and foreign_name != 'nan' and str(foreign_name) != 'nan':
            prompt += f"Foreign Name: {foreign_name}\n"
        if mark and mark != 'nan' and str(mark) != 'nan':
            prompt += f"Mark/Model: {mark}\n"
        if purpose and purpose != 'nan' and str(purpose) != 'nan':
            prompt += f"Description: {purpose}\n"
        if company and company != 'nan' and str(company) != 'nan':
            prompt += f"Company: {company}\n"
            
        prompt += """
Rules:
1. Return ONLY the brand name (no extra text)
2. Look for brand indicators in foreign names, marks, company names, or product descriptions
3. For food products: Focus on manufacturer brands, not generic product types
4. For industrial products: Look for manufacturer or supplier brands
5. For consumer goods: Identify retail or manufacturer brands
6. If you find company names - extract the actual product brand if different
7. For unclear cases, return "Unknown"

Brand:"""
        
        return prompt
    
    def get_brand(self, prompt):
        """Get brand prediction from API"""
        try:
            payload = {
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 20,
                "temperature": 0.1
            }
            
            response = requests.post(self.base_url, headers=self.headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                brand = result['choices'][0]['message']['content'].strip()
                return brand.replace('"', '').replace("'", "").strip()
            else:
                print(f"API Error: {response.status_code}")
                return "Unknown"
                
        except Exception as e:
            print(f"Error: {e}")
            return "Unknown"

def process_random_trade_records():
    """Process 20 random records from trade data"""
    
    print("🚢 PROCESSING RANDOM TRADE RECORDS FOR BRAND FILLING")
    print("=" * 60)
    
    # File paths
    input_file = r"complete_weekly_data/complete_trade_data_2025_W14.csv"
    output_file = r"C:\Users\User\Desktop\trade_brands_random20.xlsx"
    
    # Load data
    try:
        df = pd.read_csv(input_file)
        print(f"✅ Loaded trade data: {len(df):,} records")
        print(f"📊 Columns: {list(df.columns)}")
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return
    
    # Check if brand column exists
    if 'Брэнд' not in df.columns:
        print("❌ 'Брэнд' column not found!")
        return
    
    # Analyze brand column
    brand_col = df['Брэнд']
    total_records = len(df)
    
    # Count different types of missing values
    na_values = brand_col.isna().sum()
    empty_values = (brand_col.astype(str) == '').sum()
    filled_values = total_records - na_values - empty_values
    
    print(f"\n📊 Brand Column Analysis:")
    print(f"  Total records: {total_records:,}")
    print(f"  Already filled: {filled_values:,}")
    print(f"  NaN values: {na_values:,}")
    print(f"  Empty values: {empty_values:,}")
    print(f"  Need filling: {na_values + empty_values:,}")
    
    # Filter records that need brand filling
    needs_filling_mask = (brand_col.isna()) | (brand_col.astype(str) == '')
    records_needing_brands = df[needs_filling_mask].copy()
    
    if len(records_needing_brands) == 0:
        print("✅ All brands are already filled!")
        return
    
    # Select 20 random records
    random.seed(42)  # For reproducible results
    sample_size = min(20, len(records_needing_brands))
    random_records = records_needing_brands.sample(n=sample_size, random_state=42)
    
    print(f"\n🎯 Selected {len(random_records)} random records for brand filling")
    print(f"⏱️  Estimated time: {len(random_records) * 1.5 / 60:.1f} minutes")
    
    # Show sample of records to be processed
    print(f"\n👀 Sample records to process:")
    for i, (_, row) in enumerate(random_records.head(5).iterrows(), 1):
        product = str(row['Барааны нэр'])[:50]
        foreign = str(row.get('Гадаад нэр', 'N/A'))[:30]
        company = str(row.get('Үйлдвэрлэсэн компани', 'N/A'))[:30]
        print(f"  {i}. {product}")
        print(f"     Foreign: {foreign}")
        print(f"     Company: {company}")
        print()
    
    # Initialize API
    api_key = os.getenv('DEEPSEEK_API_KEY') or 'sk-a882300497c14a5facb3e6099d2c0201'
    brand_filler = TradeBrandFiller(api_key)
    
    # Process records
    print(f"\n🔄 Processing {len(random_records)} records...")
    start_time = time.time()
    
    # Create a copy of the full dataframe for updating
    df_updated = df.copy()
    
    for i, (idx, row) in enumerate(random_records.iterrows()):
        product_name = str(row['Барааны нэр'])
        purpose = str(row.get('Зориулалт', '')) if pd.notna(row.get('Зориулалт')) else None
        mark = str(row.get('Марк', '')) if pd.notna(row.get('Марк')) else None
        foreign_name = str(row.get('Гадаад нэр', '')) if pd.notna(row.get('Гадаад нэр')) else None
        company = str(row.get('Үйлдвэрлэсэн компани', '')) if pd.notna(row.get('Үйлдвэрлэсэн компани')) else None
        
        # Create prompt
        prompt = brand_filler.create_brand_prompt(product_name, purpose, mark, foreign_name, company)
        
        # Get brand
        brand = brand_filler.get_brand(prompt)
        
        # Update dataframe at original index
        df_updated.loc[idx, 'Брэнд'] = brand
        
        # Progress update
        progress_pct = ((i + 1) / len(random_records)) * 100
        print(f"  Progress: {i+1:2d}/{len(random_records)} ({progress_pct:5.1f}%) - Brand: {brand}")
        print(f"    Product: {product_name[:60]}")
        
        # Rate limiting
        time.sleep(1.2)
    
    # Save results to Desktop
    print(f"\n💾 Saving results to Desktop...")
    df_updated.to_excel(output_file, index=False, engine='openpyxl')
    
    # Verify the file was created
    if os.path.exists(output_file):
        file_size = os.path.getsize(output_file) / (1024 * 1024)  # MB
        print(f"✅ Successfully saved: {output_file}")
        print(f"📊 File size: {file_size:.1f} MB")
    else:
        print(f"❌ Failed to save file: {output_file}")
    
    # Analysis
    total_time = time.time() - start_time
    newly_filled = len(random_records)
    
    print(f"\n🎉 PROCESSING COMPLETE!")
    print("=" * 50)
    print(f"📊 Total records in dataset: {len(df):,}")
    print(f"🏷️  Records processed: {newly_filled}")
    print(f"⏱️  Processing time: {total_time/60:.1f} minutes")
    print(f"💾 Output file: {output_file}")
    
    # Show brand distribution of newly filled brands
    newly_filled_brands = df_updated.loc[random_records.index, 'Брэнд'].value_counts()
    if len(newly_filled_brands) > 0:
        print(f"\n📈 NEWLY FILLED BRANDS:")
        for brand, count in newly_filled_brands.items():
            pct = (count / newly_filled) * 100
            print(f"  {brand}: {count} ({pct:5.1f}%)")
    
    # Show sample results
    print(f"\n👀 SAMPLE RESULTS:")
    for i, idx in enumerate(random_records.index[:5], 1):
        row = df_updated.loc[idx]
        product = str(row['Барааны нэр'])[:40] + "..." if len(str(row['Барааны нэр'])) > 40 else str(row['Барааны нэр'])
        foreign = str(row.get('Гадаад нэр', 'N/A'))[:25] + "..." if len(str(row.get('Гадаад нэр', 'N/A'))) > 25 else str(row.get('Гадаад нэр', 'N/A'))
        brand = str(row['Брэнд'])
        print(f"  {i}. {product}")
        print(f"     Foreign: {foreign} → Brand: {brand}")

if __name__ == "__main__":
    process_random_trade_records()
