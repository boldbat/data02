#!/usr/bin/env python3
"""
ULTRA FAST version - Process ALL weekly trade data with maximum speed optimizations
"""

import pandas as pd
import requests
import time
import os
import glob
import concurrent.futures
from datetime import datetime

class UltraFastBrandFiller:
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
    
    def create_ultra_fast_prompt(self, product_name, foreign_name=None, company=None, mark=None, purpose=None):
        """Ultra short prompt for speed"""
        
        # Build compact prompt
        parts = [f"Product: {product_name}"]
        
        if foreign_name and str(foreign_name) != 'nan':
            parts.append(f"Foreign: {foreign_name}")
        if company and str(company) != 'nan':
            parts.append(f"Company: {company}")
        if mark and str(mark) != 'nan':
            parts.append(f"Mark: {mark}")
        if purpose and str(purpose) != 'nan':
            parts.append(f"Purpose: {purpose}")
            
        prompt = "\n".join(parts) + "\n\nBrand name only:"
        return prompt
    
    def get_brand_fast(self, prompt):
        """Ultra fast brand prediction"""
        try:
            payload = {
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 8,
                "temperature": 0.0
            }
            
            response = requests.post(
                self.base_url, 
                headers=self.get_headers(), 
                json=payload, 
                timeout=5
            )
            
            self.api_calls_made += 1
            
            if response.status_code == 200:
                result = response.json()
                brand = result['choices'][0]['message']['content'].strip()
                self.successful_calls += 1
                return brand.replace('"', '').replace("'", "").strip()
            else:
                self.failed_calls += 1
                return "Unknown"
                
        except Exception as e:
            self.failed_calls += 1
            return "Unknown"

def process_file_ultra_fast(file_path, brand_filler):
    """Process a single file with maximum speed"""
    
    file_name = os.path.basename(file_path)
    week_name = file_name.replace('complete_trade_data_', '').replace('.csv', '')
    
    print(f"\n🚀 ULTRA FAST PROCESSING: {week_name}")
    print("-" * 40)
    
    try:
        # Load file
        df = pd.read_csv(file_path, low_memory=False)
        print(f"✅ Loaded: {len(df):,} records")
        
        # Check brand column
        if 'Брэнд' not in df.columns:
            print(f"❌ No 'Брэнд' column in {file_name}")
            return 0
        
        # Find missing brands
        brand_col = df['Брэнд']
        needs_filling_mask = brand_col.isna() | (brand_col.astype(str) == '') | (brand_col.astype(str) == 'nan')
        records_to_process = df[needs_filling_mask]
        
        print(f"📊 Missing brands: {len(records_to_process):,}")
        
        if len(records_to_process) == 0:
            print(f"✅ All brands already filled")
            return 0
        
        # Process with maximum speed
        start_time = time.time()
        processed_count = 0
        
        for i, (idx, row) in enumerate(records_to_process.iterrows()):
            # Extract 5 columns only
            product_name = str(row.get('Барааны нэр', ''))
            foreign_name = str(row.get('Гадаад нэр', '')) if pd.notna(row.get('Гадаад нэр')) else None
            company = str(row.get('Үйлдвэрлэсэн компани', '')) if pd.notna(row.get('Үйлдвэрлэсэн компани')) else None
            mark = str(row.get('Марк', '')) if pd.notna(row.get('Марк')) else None
            purpose = str(row.get('Зориулалт', '')) if pd.notna(row.get('Зориулалт')) else None
            
            # Skip if no data
            if not product_name or product_name == 'nan':
                continue
            
            # Ultra fast processing
            prompt = brand_filler.create_ultra_fast_prompt(product_name, foreign_name, company, mark, purpose)
            brand = brand_filler.get_brand_fast(prompt)
            
            # Update dataframe
            df.loc[idx, 'Брэнд'] = brand
            processed_count += 1
            
            # Progress every 500 records
            if (i + 1) % 500 == 0:
                elapsed = time.time() - start_time
                rate = (i + 1) / elapsed
                remaining = (len(records_to_process) - i - 1) / rate
                progress_pct = ((i + 1) / len(records_to_process)) * 100
                print(f"    ⚡ {i+1:5d}/{len(records_to_process):,} ({progress_pct:5.1f}%) - {rate:.1f}/sec - ETA: {remaining/60:.1f}min - {brand}")
            
            # NO SLEEP - Maximum speed!
        
        # Save file
        output_file = f"C:\\Users\\User\\Desktop\\{week_name}_brands_FAST.xlsx"
        df.to_excel(output_file, index=False, engine='openpyxl')
        
        elapsed = time.time() - start_time
        rate = processed_count / elapsed if elapsed > 0 else 0
        
        print(f"✅ {week_name} COMPLETE: {processed_count:,} brands in {elapsed/60:.1f}min ({rate:.1f}/sec)")
        print(f"💾 Saved: {output_file}")
        
        return processed_count
        
    except Exception as e:
        print(f"❌ Error processing {file_name}: {e}")
        return 0

def main():
    """Main ultra fast processing"""
    
    print("⚡ ULTRA FAST TRADE BRAND PROCESSING")
    print("=" * 50)
    
    # Setup API
    primary_key = os.getenv('DEEPSEEK_API_KEY') or 'sk-a882300497c14a5facb3e6099d2c0201'
    backup_key = 'sk-f1627c62e7ae4ba7ad28de67474a98'
    
    brand_filler = UltraFastBrandFiller(primary_key, backup_key)
    
    # Find files
    weekly_files = sorted(glob.glob("complete_weekly_data/complete_trade_data_*.csv"))
    print(f"📁 Found {len(weekly_files)} files")
    
    # Process each file
    total_processed = 0
    start_time = time.time()
    
    for file_path in weekly_files:
        processed = process_file_ultra_fast(file_path, brand_filler)
        total_processed += processed
    
    # Final stats
    total_time = time.time() - start_time
    overall_rate = total_processed / total_time if total_time > 0 else 0
    
    print(f"\n⚡ ULTRA FAST PROCESSING COMPLETE!")
    print("=" * 50)
    print(f"🏷️  Total brands filled: {total_processed:,}")
    print(f"⏱️  Total time: {total_time/60:.1f} minutes")
    print(f"🚀 Overall rate: {overall_rate:.1f} brands/second")
    print(f"🤖 API calls: {brand_filler.api_calls_made:,}")
    print(f"✅ Success rate: {brand_filler.successful_calls/brand_filler.api_calls_made*100:.1f}%")

if __name__ == "__main__":
    main()
