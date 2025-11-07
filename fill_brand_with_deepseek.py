#!/usr/bin/env python3
"""
Fill the Брэнд (Brand) column using DeepSeek API automation
Analyzes product names and other information to predict brand names
"""

import pandas as pd
import requests
import json
import time
import os
from datetime import datetime
import numpy as np

class DeepSeekBrandFiller:
    def __init__(self, api_key=None):
        """Initialize the DeepSeek API client"""
        self.api_key = api_key or os.getenv('DEEPSEEK_API_KEY')
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
    def create_brand_prompt(self, product_name, product_code=None, description=None, manufacturer=None):
        """Create a prompt for brand prediction"""
        
        prompt = f"""You are an expert in identifying product brands from trade data. 

Analyze the following product information and predict the most likely BRAND name:

Product Name: {product_name}
"""
        
        if product_code:
            prompt += f"Product Code: {product_code}\n"
        if description:
            prompt += f"Description: {description}\n"
        if manufacturer:
            prompt += f"Manufacturer: {manufacturer}\n"
            
        prompt += """
Rules:
1. Return ONLY the brand name, nothing else
2. If no clear brand is identifiable, return "Unknown"
3. Use the most common/standard brand name format
4. For generic products without clear brands, return "Generic"
5. Focus on well-known international brands
6. Consider the product category and typical brands in that category

Examples:
- "Toyota Prius" → "Toyota"
- "iPhone 15" → "Apple"
- "Нүүрс, коксжих" → "Generic"
- "Manitou уул уурхайн сэрээт ачигч" → "Manitou"

Brand name:"""
        
        return prompt
    
    def call_deepseek_api(self, prompt, max_retries=3):
        """Call DeepSeek API with retry logic"""
        
        for attempt in range(max_retries):
            try:
                payload = {
                    "model": "deepseek-chat",
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "max_tokens": 50,
                    "temperature": 0.1,
                    "stream": False
                }
                
                response = requests.post(
                    self.base_url,
                    headers=self.headers,
                    json=payload,
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    brand = result['choices'][0]['message']['content'].strip()
                    
                    # Clean up the response
                    brand = brand.replace('"', '').replace("'", "").strip()
                    
                    # Validate response
                    if len(brand) > 100:  # Too long, probably not a brand
                        brand = "Unknown"
                    
                    return brand
                else:
                    print(f"API Error {response.status_code}: {response.text}")
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt)  # Exponential backoff
                        continue
                    return "Unknown"
                    
            except Exception as e:
                print(f"Request failed (attempt {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                return "Unknown"
        
        return "Unknown"
    
    def process_batch(self, df, batch_size=10, delay=1.0):
        """Process records in batches to avoid rate limiting"""
        
        print(f"🔄 Processing {len(df)} records in batches of {batch_size}")
        
        results = []
        total_processed = 0
        
        for i in range(0, len(df), batch_size):
            batch = df.iloc[i:i+batch_size]
            batch_results = []
            
            print(f"  Processing batch {i//batch_size + 1} ({len(batch)} records)...")
            
            for idx, row in batch.iterrows():
                # Prepare data for API call
                product_name = str(row.get('Барааны нэр', ''))
                product_code = str(row.get('Барааны код', ''))
                description = str(row.get('Зориулалт', ''))
                manufacturer = str(row.get('Үйлдвэрлэсэн компани', ''))
                
                # Skip if product name is empty
                if not product_name or product_name == 'nan':
                    batch_results.append("Unknown")
                    continue
                
                # Create prompt
                prompt = self.create_brand_prompt(
                    product_name=product_name,
                    product_code=product_code if product_code != 'nan' else None,
                    description=description if description != 'nan' else None,
                    manufacturer=manufacturer if manufacturer != 'nan' else None
                )
                
                # Call API
                brand = self.call_deepseek_api(prompt)
                batch_results.append(brand)
                
                total_processed += 1
                
                # Progress update
                if total_processed % 50 == 0:
                    print(f"    Progress: {total_processed}/{len(df)} records processed")
                
                # Delay between requests
                time.sleep(delay)
            
            results.extend(batch_results)
            
            # Longer delay between batches
            if i + batch_size < len(df):
                time.sleep(delay * 2)
        
        return results

def analyze_current_brands(df):
    """Analyze current brand column status"""
    
    print("📊 ANALYZING CURRENT BRAND COLUMN")
    print("=" * 50)
    
    brand_col = 'Брэнд'
    
    if brand_col not in df.columns:
        print(f"❌ Brand column '{brand_col}' not found")
        return None
    
    total_records = len(df)
    null_brands = df[brand_col].isnull().sum()
    empty_brands = (df[brand_col] == '').sum()
    missing_brands = null_brands + empty_brands
    
    print(f"Total records: {total_records:,}")
    print(f"Missing brands: {missing_brands:,} ({(missing_brands/total_records)*100:.1f}%)")
    print(f"Existing brands: {total_records - missing_brands:,}")
    
    if total_records - missing_brands > 0:
        print(f"\nExisting brand examples:")
        existing_brands = df[df[brand_col].notna() & (df[brand_col] != '')][brand_col].value_counts().head(10)
        for brand, count in existing_brands.items():
            print(f"  {brand}: {count} records")
    
    return missing_brands

def main():
    """Main function to fill brands using DeepSeek API"""
    
    print("🤖 DEEPSEEK API BRAND FILLING AUTOMATION")
    print("=" * 60)
    
    # File paths
    input_file = "/Users/paami/Documents/github/sharewallet/W14_random_sample_500_rows.csv"
    output_file = "W14_sample_with_brands_filled.csv"
    
    print(f"📊 Input file: {input_file}")
    print(f"💾 Output file: {output_file}")
    
    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"❌ Input file not found: {input_file}")
        return
    
    # Load data
    print(f"\n📖 Loading data...")
    try:
        df = pd.read_csv(input_file)
        print(f"✅ Loaded {len(df):,} records with {len(df.columns)} columns")
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return
    
    # Analyze current brands
    missing_brands = analyze_current_brands(df)
    if missing_brands is None:
        return
    
    # Check API key
    api_key = os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        print(f"\n❌ DEEPSEEK_API_KEY environment variable not set")
        print(f"Please set your API key: export DEEPSEEK_API_KEY='your-api-key'")
        return
    
    # Initialize API client
    print(f"\n🤖 Initializing DeepSeek API client...")
    brand_filler = DeepSeekBrandFiller(api_key)
    
    # Identify records that need brand filling
    brand_col = 'Брэнд'
    needs_filling = df[df[brand_col].isnull() | (df[brand_col] == '')].copy()

    if len(needs_filling) == 0:
        print(f"✅ All brands are already filled!")
        return

    # Limit to first 100 records
    if len(needs_filling) > 100:
        needs_filling = needs_filling.head(100)
        print(f"\n🔄 Found {len(df[df[brand_col].isnull() | (df[brand_col] == '')]),:} records that need brand filling")
        print(f"📊 Processing first 100 records only")
    else:
        print(f"\n🔄 Found {len(needs_filling):,} records that need brand filling")
    
    # Ask for confirmation
    estimated_cost = (len(needs_filling) * 150 / 1000) * 0.0014  # Rough estimate
    response = input(f"\nProceed with API calls for {len(needs_filling)} records? Estimated cost: ~${estimated_cost:.4f} USD (y/n): ")
    if response.lower() != 'y':
        print("Operation cancelled.")
        return
    
    # Process records
    print(f"\n🚀 Starting brand filling process...")
    start_time = time.time()
    
    try:
        # Process in small batches to be respectful to API
        predicted_brands = brand_filler.process_batch(
            needs_filling, 
            batch_size=5,  # Small batches
            delay=2.0      # 2 second delay between requests
        )
        
        # Update the dataframe
        df_updated = df.copy()

        # Get the indices of records that were processed
        processed_indices = needs_filling.index[:len(predicted_brands)]

        # Update only the processed records
        for i, brand in enumerate(predicted_brands):
            idx = processed_indices[i]
            df_updated.loc[idx, brand_col] = brand
        
        # Save results
        print(f"\n💾 Saving results to {output_file}...")
        df_updated.to_csv(output_file, index=False)
        
        # Calculate statistics
        end_time = time.time()
        processing_time = end_time - start_time
        
        print(f"\n🎉 BRAND FILLING COMPLETE!")
        print("=" * 50)
        print(f"📊 Records processed: {len(needs_filling):,}")
        print(f"⏱️  Processing time: {processing_time:.1f} seconds")
        print(f"💾 Output file: {output_file}")
        
        # Show brand statistics
        print(f"\n📈 BRAND FILLING RESULTS:")
        new_brands = df_updated[brand_col].value_counts().head(10)
        for brand, count in new_brands.items():
            print(f"  {brand}: {count} records")
        
        # Show some examples
        print(f"\n👀 SAMPLE RESULTS:")
        sample_filled = df_updated.loc[processed_indices[:5]]
        for _, row in sample_filled.iterrows():
            product = str(row['Барааны нэр'])[:50] + "..." if len(str(row['Барааны нэр'])) > 50 else str(row['Барааны нэр'])
            brand = row[brand_col]
            print(f"  Product: {product}")
            print(f"  Brand: {brand}")
            print()
        
    except KeyboardInterrupt:
        print(f"\n⚠️  Process interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during processing: {e}")

if __name__ == "__main__":
    main()
