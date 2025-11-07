#!/usr/bin/env python3
"""
Track progress of brand filling with detailed logs and time estimates
"""

import pandas as pd
import requests
import time
import os
import glob
from datetime import datetime, timedelta

class ProgressTracker:
    def __init__(self, primary_key, backup_key):
        self.primary_key = primary_key
        self.backup_key = backup_key
        self.current_key = primary_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.start_time = time.time()
        self.api_calls_made = 0
        self.successful_calls = 0
        self.failed_calls = 0
        
    def get_headers(self):
        return {
            "Authorization": f"Bearer {self.current_key}",
            "Content-Type": "application/json"
        }
    
    def create_prompt(self, product_name, foreign_name=None, company=None, mark=None, purpose=None):
        """Create short prompt"""
        parts = [f"Product: {product_name}"]
        
        if foreign_name and str(foreign_name) != 'nan':
            parts.append(f"Foreign: {foreign_name}")
        if company and str(company) != 'nan':
            parts.append(f"Company: {company}")
        if mark and str(mark) != 'nan':
            parts.append(f"Mark: {mark}")
        if purpose and str(purpose) != 'nan':
            parts.append(f"Purpose: {purpose}")
            
        return "\n".join(parts) + "\n\nBrand:"
    
    def get_brand(self, prompt):
        """Get brand with tracking"""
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
                timeout=8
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
    
    def print_progress(self, current, total, current_file, total_files, brand=""):
        """Print detailed progress with time estimates"""
        elapsed = time.time() - self.start_time
        
        if current > 0:
            # Calculate rates
            rate_per_second = current / elapsed
            rate_per_minute = rate_per_second * 60
            
            # Time remaining for current file
            remaining_current_file = (total - current) / rate_per_second if rate_per_second > 0 else 0
            
            # Estimate total remaining (rough)
            avg_records_per_file = 47000  # Approximate
            remaining_files = total_files - current_file
            remaining_records_total = remaining_current_file + (remaining_files * avg_records_per_file / rate_per_second)
            
            # Format times
            current_eta = str(timedelta(seconds=int(remaining_current_file)))
            total_eta = str(timedelta(seconds=int(remaining_records_total)))
            
            # Progress percentages
            file_progress = (current / total) * 100
            overall_progress = ((current_file - 1) / total_files) * 100 + (file_progress / total_files)
            
            print(f"📊 PROGRESS UPDATE:")
            print(f"   Current File: {current:,}/{total:,} ({file_progress:.1f}%)")
            print(f"   Overall: File {current_file}/{total_files} ({overall_progress:.1f}%)")
            print(f"   Rate: {rate_per_minute:.1f} brands/minute ({rate_per_second:.2f}/sec)")
            print(f"   Current File ETA: {current_eta}")
            print(f"   Total ETA: {total_eta}")
            print(f"   Last Brand: {brand}")
            print(f"   API Success: {self.successful_calls}/{self.api_calls_made} ({self.successful_calls/max(1,self.api_calls_made)*100:.1f}%)")
            print("-" * 60)

def process_with_tracking():
    """Process files with detailed tracking"""
    
    print("📈 BRAND FILLING WITH PROGRESS TRACKING")
    print("=" * 60)
    
    # Setup
    primary_key = os.getenv('DEEPSEEK_API_KEY') or 'sk-a882300497c14a5facb3e6099d2c0201'
    backup_key = 'sk-f1627c62e7ae4ba7ad28de67474a98'
    
    tracker = ProgressTracker(primary_key, backup_key)
    
    # Find files
    weekly_files = sorted(glob.glob("complete_weekly_data/complete_trade_data_*.csv"))
    total_files = len(weekly_files)
    
    print(f"📁 Found {total_files} weekly files")
    print(f"🕐 Started at: {datetime.now().strftime('%H:%M:%S')}")
    print()
    
    total_processed = 0
    
    for file_idx, file_path in enumerate(weekly_files, 1):
        file_name = os.path.basename(file_path)
        week_name = file_name.replace('complete_trade_data_', '').replace('.csv', '')
        
        print(f"🗂️  PROCESSING FILE {file_idx}/{total_files}: {week_name}")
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
            
            # Process records
            file_start_time = time.time()
            processed_in_file = 0
            
            for i, (idx, row) in enumerate(records_to_process.iterrows()):
                # Extract data
                product_name = str(row.get('Барааны нэр', ''))
                foreign_name = str(row.get('Гадаад нэр', '')) if pd.notna(row.get('Гадаад нэр')) else None
                company = str(row.get('Үйлдвэрлэсэн компани', '')) if pd.notna(row.get('Үйлдвэрлэсэн компани')) else None
                mark = str(row.get('Марк', '')) if pd.notna(row.get('Марк')) else None
                purpose = str(row.get('Зориулалт', '')) if pd.notna(row.get('Зориулалт')) else None
                
                if not product_name or product_name == 'nan':
                    continue
                
                # Get brand
                prompt = tracker.create_prompt(product_name, foreign_name, company, mark, purpose)
                brand = tracker.get_brand(prompt)
                
                # Update
                df.loc[idx, 'Брэнд'] = brand
                processed_in_file += 1
                total_processed += 1
                
                # Progress updates every 100 records
                if (i + 1) % 100 == 0:
                    tracker.print_progress(i + 1, total_missing, file_idx, total_files, brand)
                
                # Small delay
                time.sleep(0.05)
            
            # Save file
            output_file = f"C:\\Users\\User\\Desktop\\{week_name}_tracked.xlsx"
            df.to_excel(output_file, index=False, engine='openpyxl')
            
            file_time = time.time() - file_start_time
            print(f"✅ {week_name} COMPLETE: {processed_in_file:,} brands in {file_time/60:.1f}min")
            print(f"💾 Saved: {output_file}")
            print()
            
        except Exception as e:
            print(f"❌ Error: {e}")
            continue
    
    # Final summary
    total_time = time.time() - tracker.start_time
    
    print(f"🎉 ALL PROCESSING COMPLETE!")
    print("=" * 50)
    print(f"🏷️  Total brands filled: {total_processed:,}")
    print(f"⏱️  Total time: {total_time/60:.1f} minutes ({total_time/3600:.1f} hours)")
    print(f"🚀 Average rate: {total_processed/(total_time/60):.1f} brands/minute")
    print(f"🤖 API calls: {tracker.api_calls_made:,}")
    print(f"✅ Success rate: {tracker.successful_calls/max(1,tracker.api_calls_made)*100:.1f}%")
    print(f"🕐 Finished at: {datetime.now().strftime('%H:%M:%S')}")

if __name__ == "__main__":
    process_with_tracking()
