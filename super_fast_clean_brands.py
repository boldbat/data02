#!/usr/bin/env python3
"""
SUPER FAST brand filling with CLEAN brand names only
Fixed prompt to return only brand names, not verbose responses
"""

import pandas as pd
import requests
import time
import os
import glob
from datetime import datetime

class SuperFastCleanBrandFiller:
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
    
    def create_clean_prompt(self, product_name, foreign_name=None, company=None, mark=None, purpose=None):
        """Create ultra-clean prompt that returns ONLY brand names"""
        
        # Build minimal prompt
        info = []
        if product_name and str(product_name) != 'nan':
            info.append(f"Product: {product_name}")
        if foreign_name and str(foreign_name) != 'nan':
            info.append(f"Foreign: {foreign_name}")
        if company and str(company) != 'nan':
            info.append(f"Company: {company}")
        if mark and str(mark) != 'nan':
            info.append(f"Mark: {mark}")
        if purpose and str(purpose) != 'nan':
            info.append(f"Purpose: {purpose}")
        
        # Ultra-strict prompt
        prompt = "\n".join(info) + """

Extract ONLY the brand name. Return just the brand name, nothing else.
Examples: Toyota, Samsung, Nike, Unknown

Brand:"""
        
        return prompt
    
    def get_clean_brand(self, prompt):
        """Get clean brand name only"""
        try:
            payload = {
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": "You are a brand extraction expert. Return ONLY the brand name, no explanations, no extra text."},
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 5,  # Very short response
                "temperature": 0.0,
                "stop": ["\n", ".", ",", ":", ";"]  # Stop at punctuation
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
                
                # Clean the response
                brand = brand.replace('"', '').replace("'", "").replace("*", "").strip()
                
                # If response is too long, it's probably verbose - mark as Unknown
                if len(brand) > 25:
                    brand = "Unknown"
                
                self.successful_calls += 1
                return brand
            else:
                self.failed_calls += 1
                return "Unknown"
                
        except Exception as e:
            self.failed_calls += 1
            return "Unknown"

def process_files_super_fast():
    """Process all files with maximum speed and clean results"""
    
    print("⚡ SUPER FAST CLEAN BRAND PROCESSING")
    print("=" * 60)
    
    # Setup API
    primary_key = os.getenv('DEEPSEEK_API_KEY') or 'sk-a882300497c14a5facb3e6099d2c0201'
    backup_key = 'sk-f1627c62e7ae4ba7ad28de67474a98'
    
    brand_filler = SuperFastCleanBrandFiller(primary_key, backup_key)
    
    # Find files
    weekly_files = sorted(glob.glob("complete_weekly_data/complete_trade_data_*.csv"))
    print(f"📁 Found {len(weekly_files)} files")
    print(f"🕐 Started: {datetime.now().strftime('%H:%M:%S')}")
    
    total_processed = 0
    start_time = time.time()
    
    for file_idx, file_path in enumerate(weekly_files, 1):
        file_name = os.path.basename(file_path)
        week_name = file_name.replace('complete_trade_data_', '').replace('.csv', '')
        
        print(f"\n⚡ FILE {file_idx}/{len(weekly_files)}: {week_name}")
        print("-" * 40)
        
        try:
            # Load file
            df = pd.read_csv(file_path, low_memory=False)
            print(f"✅ Loaded: {len(df):,} records")
            
            # Find missing brands
            if 'Брэнд' not in df.columns:
                print(f"❌ No brand column")
                continue
                
            brand_col = df['Брэнд']
            needs_filling_mask = brand_col.isna() | (brand_col.astype(str) == '') | (brand_col.astype(str) == 'nan')
            records_to_process = df[needs_filling_mask]
            
            total_missing = len(records_to_process)
            print(f"📊 Missing brands: {total_missing:,}")
            
            if total_missing == 0:
                print(f"✅ All brands filled")
                continue
            
            # Process with maximum speed
            file_start_time = time.time()
            processed_count = 0
            clean_brands = 0
            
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
                
                # Get clean brand
                prompt = brand_filler.create_clean_prompt(product_name, foreign_name, company, mark, purpose)
                brand = brand_filler.get_clean_brand(prompt)
                
                # Update dataframe
                df.loc[idx, 'Брэнд'] = brand
                processed_count += 1
                
                # Count clean brands (not Unknown)
                if brand != "Unknown":
                    clean_brands += 1
                
                # Progress every 1000 records
                if (i + 1) % 1000 == 0:
                    elapsed = time.time() - file_start_time
                    rate = (i + 1) / elapsed
                    remaining = (total_missing - i - 1) / rate
                    progress_pct = ((i + 1) / total_missing) * 100
                    clean_rate = (clean_brands / (i + 1)) * 100
                    
                    print(f"    ⚡ {i+1:5d}/{total_missing:,} ({progress_pct:5.1f}%) - {rate:.1f}/sec - ETA: {remaining/60:.1f}min")
                    print(f"       Clean brands: {clean_rate:.1f}% - Last: {brand}")
                
                # NO SLEEP - Maximum speed!
            
            # Save file
            output_file = f"C:\\Users\\User\\Desktop\\{week_name}_CLEAN_FAST.xlsx"
            df.to_excel(output_file, index=False, engine='openpyxl')
            
            elapsed = time.time() - file_start_time
            rate = processed_count / elapsed if elapsed > 0 else 0
            clean_rate = (clean_brands / processed_count) * 100 if processed_count > 0 else 0
            
            print(f"✅ {week_name} COMPLETE:")
            print(f"   📊 Processed: {processed_count:,} brands in {elapsed/60:.1f}min")
            print(f"   🚀 Rate: {rate:.1f} brands/second")
            print(f"   ✨ Clean brands: {clean_brands:,} ({clean_rate:.1f}%)")
            print(f"   💾 Saved: {output_file}")
            
            total_processed += processed_count
            
        except Exception as e:
            print(f"❌ Error: {e}")
            continue
    
    # Final summary
    total_time = time.time() - start_time
    overall_rate = total_processed / total_time if total_time > 0 else 0
    
    print(f"\n🎉 SUPER FAST PROCESSING COMPLETE!")
    print("=" * 60)
    print(f"🏷️  Total brands filled: {total_processed:,}")
    print(f"⏱️  Total time: {total_time/60:.1f} minutes ({total_time/3600:.1f} hours)")
    print(f"🚀 Overall rate: {overall_rate:.1f} brands/second")
    print(f"🤖 API calls: {brand_filler.api_calls_made:,}")
    print(f"✅ Success rate: {brand_filler.successful_calls/max(1,brand_filler.api_calls_made)*100:.1f}%")
    print(f"🕐 Finished: {datetime.now().strftime('%H:%M:%S')}")
    print(f"📁 Files saved with '_CLEAN_FAST.xlsx' suffix")

if __name__ == "__main__":
    process_files_super_fast()
