#!/usr/bin/env python3
"""
Fill all brands for cosmetics products in cos AI.xlsx
Process all 191 records with DeepSeek API
"""

import pandas as pd
import requests
import time
import os
from datetime import datetime

class CosmeticsBrandFiller:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def create_brand_prompt(self, product_name, purpose=None, mark=None, foreign_name=None):
        """Create optimized prompt for cosmetics brand prediction"""

        prompt = f"""You are an expert in cosmetics and personal care brands. Identify the brand for this product:

Product: {product_name}
"""

        if foreign_name and foreign_name != 'nan' and str(foreign_name) != 'nan':
            prompt += f"Foreign Name: {foreign_name}\n"
        if mark and mark != 'nan' and str(mark) != 'nan':
            prompt += f"Mark/Model: {mark}\n"
        if purpose and purpose != 'nan' and str(purpose) != 'nan':
            prompt += f"Description: {purpose}\n"

        prompt += """
Rules:
1. Return ONLY the brand name (no extra text)
2. Look for brand indicators in foreign names, marks, or product descriptions
3. Common cosmetics brands: Nivea, Dove, Rexona, L'Oréal, Axe, Old Spice, Pantene, Head & Shoulders, Garnier, Maybelline, Revlon, Estée Lauder, Clinique, MAC, Lancôme, Shiseido, Olay, Neutrogena, Aveeno, Cetaphil, Eucerin, La Roche-Posay, Vichy, Avène, The Body Shop, Lush, Bath & Body Works, Victoria's Secret, Chanel, Dior, Gucci, Versace, Calvin Klein, Hugo Boss, Armani, Prada, Burberry, Tom Ford, Yves Saint Laurent, Hermès, Bulgari, Dolce & Gabbana
4. If you find company names like "Unilever", "P&G", "L'Oréal Group" - extract the actual product brand
5. For unclear cases, return "Unknown"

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
                return "Unknown"
                
        except Exception as e:
            print(f"Error: {e}")
            return "Unknown"

def process_all_cosmetics():
    """Process cosmetics records from data sheet with missing brands"""

    print("🧴 PROCESSING COSMETICS BRANDS FROM DATA SHEET")
    print("=" * 60)

    # File paths - use the converted data sheet
    input_file = r"C:\Users\User\AppData\Local\Temp\data_sheet.xlsx"
    output_file = r"C:\Users\User\Desktop\data_last.xlsx"  # Final output with all brands filled

    # Load data
    try:
        df = pd.read_excel(input_file, engine='openpyxl')
        print(f"✅ Loaded {len(df):,} cosmetics records")
        print(f"📊 Columns: {list(df.columns)}")
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        print(f"Trying alternative file location...")
        # Try current directory
        try:
            df = pd.read_excel("data_sheet.xlsx", engine='openpyxl')
            print(f"✅ Loaded from current directory: {len(df):,} cosmetics records")
            print(f"📊 Columns: {list(df.columns)}")
        except Exception as e2:
            print(f"❌ Error loading from current directory: {e2}")
            return

    # Analyze brand column
    if 'Брэнд' not in df.columns:
        print("❌ 'Брэнд' column not found!")
        return

    brand_col = df['Брэнд']
    total_records = len(df)

    # Count different types of missing values
    na_values = brand_col.isna().sum()
    na_text = (brand_col.astype(str) == '#N/A').sum()
    empty_values = (brand_col.astype(str) == '').sum()
    ox2a_values = (brand_col.astype(str) == '0x2a').sum()  # Hex representation of *
    filled_values = total_records - na_values - na_text - empty_values - ox2a_values

    print(f"\n📊 Brand Column Analysis:")
    print(f"  Total records: {total_records:,}")
    print(f"  Already filled: {filled_values:,}")
    print(f"  #N/A values: {na_text:,}")
    print(f"  NaN values: {na_values:,}")
    print(f"  Empty values: {empty_values:,}")
    print(f"  0x2a values (placeholder): {ox2a_values:,}")
    print(f"  Need filling: {na_text + na_values + empty_values + ox2a_values:,}")

    # Filter records that need brand filling (include 0x2a values)
    needs_filling_mask = (brand_col.isna()) | (brand_col.astype(str) == '#N/A') | (brand_col.astype(str) == '') | (brand_col.astype(str) == '0x2a')
    records_to_process = df[needs_filling_mask].copy()

    if len(records_to_process) == 0:
        print("✅ All brands are already filled!")
        return

    # FULL MODE: Process all 8,905 records
    test_mode = False  # Set to False for full processing
    if test_mode:
        records_to_process = records_to_process.head(10)
        print(f"\n🧪 TEST MODE: Processing first 10 records (out of {needs_filling_mask.sum():,} total)")
        print(f"   Total to process eventually: {needs_filling_mask.sum():,} (includes {ox2a_values:,} '0x2a' values)")
    else:
        print(f"\n🚀 FULL MODE: Processing ALL {len(records_to_process):,} records needing brand filling")
        print(f"   This includes {ox2a_values:,} records with '0x2a' placeholder values")
        print(f"   This includes {na_values:,} records with NaN values")

    # Estimate time
    estimated_time_minutes = (len(records_to_process) * 1.5) / 60  # 1.5 seconds per record
    print(f"⏱️  Estimated time: {estimated_time_minutes:.1f} minutes")

    # Initialize API
    api_key = os.getenv('DEEPSEEK_API_KEY') or 'sk-a882300497c14a5facb3e6099d2c0201'
    brand_filler = CosmeticsBrandFiller(api_key)

    # Process records
    print(f"\n🔄 Processing {len(records_to_process)} records...")
    start_time = time.time()

    for i, (idx, row) in enumerate(records_to_process.iterrows()):
        product_name = str(row['Барааны нэр'])
        purpose = str(row['Зориулалт']) if pd.notna(row['Зориулалт']) else None
        mark = str(row['Марк']) if pd.notna(row['Марк']) else None
        foreign_name = str(row['Гадаад нэр']) if pd.notna(row['Гадаад нэр']) else None

        # Create prompt
        prompt = brand_filler.create_brand_prompt(product_name, purpose, mark, foreign_name)

        # Get brand
        brand = brand_filler.get_brand(prompt)

        # Update dataframe at original index
        df.loc[idx, 'Брэнд'] = brand

        # Progress update
        if (i + 1) % 10 == 0 or i == 0:
            elapsed = time.time() - start_time
            remaining = (elapsed / (i + 1)) * (len(records_to_process) - i - 1)
            progress_pct = ((i + 1) / len(records_to_process)) * 100
            print(f"  Progress: {i+1:4d}/{len(records_to_process)} ({progress_pct:5.1f}%) - ETA: {remaining/60:.1f}min - Brand: {brand}")

        # Rate limiting
        time.sleep(1.2)

    # Save results directly to Desktop
    print(f"\n💾 Saving results to Desktop...")
    df.to_excel(output_file, index=False, engine='openpyxl')

    # Verify the file was created
    if os.path.exists(output_file):
        file_size = os.path.getsize(output_file) / (1024 * 1024)  # MB
        print(f"✅ Successfully saved: {output_file}")
        print(f"📊 File size: {file_size:.1f} MB")
    else:
        print(f"❌ Failed to save file: {output_file}")

    # Analysis
    total_time = time.time() - start_time
    newly_filled = len(records_to_process)
    total_filled = df['Брэнд'].notna().sum()

    print(f"\n🎉 PROCESSING COMPLETE!")
    print("=" * 50)
    print(f"📊 Total records: {len(df):,}")
    print(f"🏷️  Records processed: {newly_filled:,}")
    print(f"🏷️  Total brands filled: {total_filled:,}")
    print(f"⏱️  Processing time: {total_time/60:.1f} minutes")
    print(f"💾 Output file: {output_file}")

    # Show brand distribution of newly filled brands
    newly_filled_brands = df.loc[records_to_process.index, 'Брэнд'].value_counts()
    if len(newly_filled_brands) > 0:
        print(f"\n📈 NEWLY FILLED BRANDS:")
        for brand, count in newly_filled_brands.head(10).items():
            pct = (count / newly_filled) * 100
            print(f"  {brand}: {count:3d} ({pct:5.1f}%)")

    # Show samples
    print(f"\n👀 SAMPLE RESULTS:")
    sample_indices = records_to_process.index[:5]
    for i, idx in enumerate(sample_indices, 1):
        row = df.loc[idx]
        product = str(row['Барааны нэр'])[:35] + "..." if len(str(row['Барааны нэр'])) > 35 else str(row['Барааны нэр'])
        foreign = str(row['Гадаад нэр'])[:25] + "..." if len(str(row['Гадаад нэр'])) > 25 else str(row['Гадаад нэр'])
        print(f"  {i}. {product:<38} | {foreign:<28} → {row['Брэнд']}")

if __name__ == "__main__":
    process_all_cosmetics()
