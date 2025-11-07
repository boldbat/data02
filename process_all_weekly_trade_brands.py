#!/usr/bin/env python3
"""
Process ALL weekly trade data files to fill missing brands
With API key fallback and smart batch processing
"""

import pandas as pd
import requests
import time
import os
import glob
from datetime import datetime
import random

class SmartTradeBrandFiller:
    def __init__(self, primary_key, backup_key):
        self.primary_key = primary_key
        self.backup_key = backup_key
        self.current_key = primary_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.api_calls_made = 0
        self.successful_calls = 0
        self.failed_calls = 0
        
    def get_headers(self):
        return {
            "Authorization": f"Bearer {self.current_key}",
            "Content-Type": "application/json"
        }
    
    def switch_to_backup_key(self):
        """Switch to backup API key"""
        if self.current_key == self.primary_key:
            print(f"\n🔄 Switching to backup API key...")
            self.current_key = self.backup_key
            return True
        else:
            print(f"\n❌ Both API keys exhausted!")
            return False
    
    def create_brand_prompt(self, product_name, foreign_name=None, company=None, mark=None, purpose=None):
        """Create optimized prompt using ONLY the 5 specified columns"""

        prompt = f"""Identify the brand for this trade product using ONLY these fields:

Product Name: {product_name}
"""

        if foreign_name and str(foreign_name) != 'nan' and str(foreign_name).strip():
            prompt += f"Foreign Name: {foreign_name}\n"
        if company and str(company) != 'nan' and str(company).strip():
            prompt += f"Company: {company}\n"
        if mark and str(mark) != 'nan' and str(mark).strip():
            prompt += f"Mark: {mark}\n"
        if purpose and str(purpose) != 'nan' and str(purpose).strip():
            prompt += f"Purpose: {purpose}\n"

        prompt += """
Rules:
1. Return ONLY the brand name
2. Extract brand from company names, foreign names, marks, or product descriptions
3. For vehicles: Toyota, Honda, Komatsu, Caterpillar, etc.
4. For electronics: Samsung, Apple, Sony, LG, etc.
5. For industrial: Sandvik, Manitou, Bosch, etc.
6. For unclear cases: "Unknown"

Brand:"""

        return prompt
    
    def get_brand(self, prompt, max_retries=2):
        """Get brand prediction with retry logic and key switching"""
        
        for attempt in range(max_retries + 1):
            try:
                payload = {
                    "model": "deepseek-chat",
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": 10,  # Shorter responses
                    "temperature": 0.0  # More deterministic
                }
                
                response = requests.post(
                    self.base_url,
                    headers=self.get_headers(),
                    json=payload,
                    timeout=10  # Faster timeout
                )
                
                self.api_calls_made += 1
                
                if response.status_code == 200:
                    result = response.json()
                    brand = result['choices'][0]['message']['content'].strip()
                    self.successful_calls += 1
                    return brand.replace('"', '').replace("'", "").strip()
                
                elif response.status_code == 429:  # Rate limit or quota exceeded
                    print(f"\n⚠️  API limit reached (attempt {attempt + 1})")
                    if attempt < max_retries:
                        if self.switch_to_backup_key():
                            time.sleep(5)  # Wait before retry
                            continue
                        else:
                            break
                    
                else:
                    print(f"API Error: {response.status_code}")
                    
            except Exception as e:
                print(f"Error (attempt {attempt + 1}): {e}")
                if attempt < max_retries:
                    time.sleep(2)
                    continue
        
        self.failed_calls += 1
        return "Unknown"

def process_all_weekly_files():
    """Process all weekly trade data files"""
    
    print("🌍 PROCESSING ALL WEEKLY TRADE DATA FOR BRAND FILLING")
    print("=" * 70)
    
    # Setup API keys
    primary_key = os.getenv('DEEPSEEK_API_KEY') or 'sk-a882300497c14a5facb3e6099d2c0201'
    backup_key = 'sk-f1627c62e7ae4ba7ad28de6f67474a98'
    
    brand_filler = SmartTradeBrandFiller(primary_key, backup_key)
    
    # Find all weekly files
    data_folder = "complete_weekly_data"
    weekly_files = sorted(glob.glob(f"{data_folder}/complete_trade_data_*.csv"))
    
    print(f"📁 Found {len(weekly_files)} weekly files:")
    for file in weekly_files:
        file_name = os.path.basename(file)
        print(f"  • {file_name}")
    
    # Process each file
    total_processed = 0
    total_files = len(weekly_files)
    start_time = time.time()
    
    for file_idx, file_path in enumerate(weekly_files, 1):
        file_name = os.path.basename(file_path)
        week_name = file_name.replace('complete_trade_data_', '').replace('.csv', '')
        
        print(f"\n📊 PROCESSING FILE {file_idx}/{total_files}: {week_name}")
        print("-" * 50)
        
        try:
            # Load file
            df = pd.read_csv(file_path, low_memory=False)
            print(f"✅ Loaded: {len(df):,} records")
            
            # Check brand column
            if 'Брэнд' not in df.columns:
                print(f"❌ No 'Брэнд' column in {file_name}")
                continue
            
            # Analyze missing brands
            brand_col = df['Брэнд']
            needs_filling_mask = brand_col.isna() | (brand_col.astype(str) == '') | (brand_col.astype(str) == 'nan')
            records_needing_brands = df[needs_filling_mask]
            
            print(f"📊 Missing brands: {len(records_needing_brands):,}/{len(df):,}")
            
            if len(records_needing_brands) == 0:
                print(f"✅ All brands already filled in {week_name}")
                continue
            
            # Process ALL records - no sampling
            records_to_process = records_needing_brands
            print(f"🎯 Processing ALL {len(records_to_process):,} records")
            
            # Process records
            file_start_time = time.time()
            processed_count = 0
            
            for i, (idx, row) in enumerate(records_to_process.iterrows()):
                # Extract ONLY the 5 specified columns
                product_name = str(row.get('Барааны нэр', ''))
                foreign_name = str(row.get('Гадаад нэр', '')) if pd.notna(row.get('Гадаад нэр')) else None
                company = str(row.get('Үйлдвэрлэсэн компани', '')) if pd.notna(row.get('Үйлдвэрлэсэн компани')) else None
                mark = str(row.get('Марк', '')) if pd.notna(row.get('Марк')) else None
                purpose = str(row.get('Зориулалт', '')) if pd.notna(row.get('Зориулалт')) else None

                # Skip if no useful data in any of the 5 columns
                if not product_name or product_name == 'nan':
                    continue

                # Create prompt using ONLY the 5 specified columns
                prompt = brand_filler.create_brand_prompt(product_name, foreign_name, company, mark, purpose)
                brand = brand_filler.get_brand(prompt)
                
                # Update dataframe
                df.loc[idx, 'Брэнд'] = brand
                processed_count += 1
                
                # Progress update
                if (i + 1) % 100 == 0 or i == 0:
                    elapsed = time.time() - file_start_time
                    remaining = (elapsed / (i + 1)) * (len(records_to_process) - i - 1)
                    progress_pct = ((i + 1) / len(records_to_process)) * 100
                    print(f"    Progress: {i+1:5d}/{len(records_to_process):,} ({progress_pct:5.1f}%) - ETA: {remaining/60:.1f}min - Brand: {brand}")

                # Minimal rate limiting for speed
                time.sleep(0.1)  # Much faster - 10x speed increase
                
                # Check if we should stop due to API issues
                if brand_filler.failed_calls > 10:
                    print(f"\n⚠️  Too many API failures, stopping file processing")
                    break
            
            # Save processed file
            output_file = f"C:\\Users\\User\\Desktop\\{week_name}_with_brands.xlsx"
            df.to_excel(output_file, index=False, engine='openpyxl')
            
            file_time = time.time() - file_start_time
            total_processed += processed_count
            
            print(f"✅ {week_name} complete: {processed_count} brands filled in {file_time/60:.1f}min")
            print(f"💾 Saved: {output_file}")
            
        except Exception as e:
            print(f"❌ Error processing {file_name}: {e}")
            continue
    
    # Final summary
    total_time = time.time() - start_time
    
    print(f"\n🎉 ALL FILES PROCESSING COMPLETE!")
    print("=" * 60)
    print(f"📊 Files processed: {total_files}")
    print(f"🏷️  Total brands filled: {total_processed:,}")
    print(f"⏱️  Total time: {total_time/60:.1f} minutes ({total_time/3600:.1f} hours)")
    print(f"🤖 API calls made: {brand_filler.api_calls_made:,}")
    print(f"✅ Successful calls: {brand_filler.successful_calls:,}")
    print(f"❌ Failed calls: {brand_filler.failed_calls:,}")
    print(f"📁 Output files saved to Desktop with '_with_brands.xlsx' suffix")

if __name__ == "__main__":
    process_all_weekly_files()
