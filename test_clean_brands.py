#!/usr/bin/env python3
"""
TEST SCRIPT - Process only 50 records to show clean brand extraction
"""

import pandas as pd
import requests
import time
import os
from datetime import datetime

class TestBrandFiller:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.api_calls_made = 0
        self.successful_calls = 0
        self.failed_calls = 0
        
    def get_headers(self):
        return {
            "Authorization": f"Bearer {self.api_key}",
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

def test_clean_brand_extraction():
    """Test with 50 records to show clean brand extraction"""
    
    print("🧪 TESTING CLEAN BRAND EXTRACTION (50 records)")
    print("=" * 60)
    
    # Load test data
    input_file = "complete_weekly_data/complete_trade_data_2025_W14.csv"
    
    try:
        df = pd.read_csv(input_file, low_memory=False)
        print(f"✅ Loaded: {len(df):,} total records")
        
        # Get 50 random records that need brand filling
        if 'Брэнд' not in df.columns:
            print("❌ No brand column found")
            return
            
        brand_col = df['Брэнд']
        needs_filling_mask = brand_col.isna() | (brand_col.astype(str) == '') | (brand_col.astype(str) == 'nan')
        records_needing_brands = df[needs_filling_mask]
        
        # Take 50 random samples
        test_sample = records_needing_brands.sample(n=50, random_state=42)
        print(f"📊 Testing with 50 random records")
        
        # Setup API
        api_key = os.getenv('DEEPSEEK_API_KEY') or 'sk-a882300497c14a5facb3e6099d2c0201'
        brand_filler = TestBrandFiller(api_key)
        
        # Process test records
        print(f"\n🔄 Processing test records...")
        start_time = time.time()
        
        results = []
        clean_brands = 0
        
        for i, (idx, row) in enumerate(test_sample.iterrows(), 1):
            # Extract 5 columns
            product_name = str(row.get('Барааны нэр', ''))
            foreign_name = str(row.get('Гадаад нэр', '')) if pd.notna(row.get('Гадаад нэр')) else None
            company = str(row.get('Үйлдвэрлэсэн компани', '')) if pd.notna(row.get('Үйлдвэрлэсэн компани')) else None
            mark = str(row.get('Марк', '')) if pd.notna(row.get('Марк')) else None
            purpose = str(row.get('Зориулалт', '')) if pd.notna(row.get('Зориулалт')) else None
            
            # Skip if no data
            if not product_name or product_name == 'nan':
                continue
            
            # Get brand
            prompt = brand_filler.create_clean_prompt(product_name, foreign_name, company, mark, purpose)
            brand = brand_filler.get_clean_brand(prompt)
            
            # Count clean brands
            if brand != "Unknown":
                clean_brands += 1
            
            # Store result
            results.append({
                'Index': i,
                'Product': product_name[:40] + "..." if len(product_name) > 40 else product_name,
                'Foreign': (foreign_name[:25] + "...") if foreign_name and len(foreign_name) > 25 else (foreign_name or "N/A"),
                'Company': (company[:25] + "...") if company and len(company) > 25 else (company or "N/A"),
                'Brand': brand
            })
            
            # Progress
            if i % 10 == 0:
                elapsed = time.time() - start_time
                rate = i / elapsed
                print(f"    Progress: {i}/50 ({i*2}%) - {rate:.1f}/sec - Last brand: {brand}")
            
            # Small delay
            time.sleep(0.1)
        
        # Results summary
        elapsed = time.time() - start_time
        rate = len(results) / elapsed if elapsed > 0 else 0
        clean_rate = (clean_brands / len(results)) * 100 if results else 0
        
        print(f"\n📊 TEST RESULTS:")
        print("=" * 60)
        print(f"⏱️  Processing time: {elapsed:.1f} seconds")
        print(f"🚀 Rate: {rate:.1f} brands/second")
        print(f"✨ Clean brands: {clean_brands}/{len(results)} ({clean_rate:.1f}%)")
        print(f"🤖 API calls: {brand_filler.api_calls_made}")
        print(f"✅ Success rate: {brand_filler.successful_calls/max(1,brand_filler.api_calls_made)*100:.1f}%")
        
        print(f"\n👀 SAMPLE RESULTS:")
        print("-" * 80)
        print(f"{'#':<3} {'Product':<35} {'Foreign':<20} {'Brand':<15}")
        print("-" * 80)
        
        for result in results[:20]:  # Show first 20
            print(f"{result['Index']:<3} {result['Product']:<35} {result['Foreign']:<20} {result['Brand']:<15}")
        
        if len(results) > 20:
            print(f"... and {len(results) - 20} more results")
        
        # Brand distribution
        brand_counts = {}
        for result in results:
            brand = result['Brand']
            brand_counts[brand] = brand_counts.get(brand, 0) + 1
        
        print(f"\n📈 BRAND DISTRIBUTION:")
        print("-" * 40)
        for brand, count in sorted(brand_counts.items(), key=lambda x: x[1], reverse=True):
            pct = (count / len(results)) * 100
            print(f"  {brand}: {count} ({pct:.1f}%)")
        
        # Save test results
        test_df = pd.DataFrame(results)
        output_file = "C:\\Users\\User\\Desktop\\test_clean_brands_50.xlsx"
        test_df.to_excel(output_file, index=False, engine='openpyxl')
        print(f"\n💾 Test results saved: {output_file}")
        
        # Estimate full processing time
        total_records = len(records_needing_brands)
        estimated_time = (total_records / rate) / 3600  # hours
        print(f"\n⏰ FULL PROCESSING ESTIMATE:")
        print(f"   Total records needing brands: {total_records:,}")
        print(f"   Estimated time at {rate:.1f}/sec: {estimated_time:.1f} hours")
        print(f"   For all 14 files: ~{estimated_time * 14:.1f} hours")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_clean_brand_extraction()
