#!/usr/bin/env python3
"""
Fill the Брэнд (Brand) column in cos AI.xlsx using DeepSeek API automation
Analyzes cosmetic product names and other information to predict brand names
"""

import pandas as pd
import requests
import json
import time
import os
from datetime import datetime
import numpy as np
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class DeepSeekBrandFiller:
    def __init__(self, api_key=None):
        """Initialize the DeepSeek API client"""
        self.api_key = api_key or os.getenv('DEEPSEEK_API_KEY')
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
    def create_brand_prompt(self, product_name, description=None, mark=None, foreign_name=None, category=None):
        """Create a prompt for cosmetic brand prediction"""
        
        prompt = f"""You are an expert in identifying cosmetic and beauty product brands from trade data. 

Analyze the following cosmetic product information and predict the most likely BRAND name:

Product Name: {product_name}
"""
        
        if description:
            prompt += f"Description: {description}\n"
        if mark:
            prompt += f"Mark: {mark}\n"
        if foreign_name:
            prompt += f"Foreign Name: {foreign_name}\n"
        if category:
            prompt += f"Category: {category}\n"
            
        prompt += """
Rules for cosmetic brands:
1. Return ONLY the brand name, nothing else
2. If no clear brand is identifiable, return "Unknown"
3. Use the most common/standard brand name format
4. Focus on well-known international cosmetic brands
5. Consider typical brands in cosmetics/beauty category
6. Look for brand indicators in product names, descriptions, or foreign names
7. Common cosmetic brands include: Nivea, L'Oreal, Maybelline, Revlon, Estee Lauder, etc.
8. For generic products without clear brands, return "Generic"

Examples:
- "Антиперспирант Nivea Men" → "Nivea"
- "L'Oreal Paris крем" → "L'Oreal"
- "Maybelline тушь" → "Maybelline"
- "Хөлс дарагч" → "Generic"
- "Шампунь Head & Shoulders" → "Head & Shoulders"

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
                # Prepare data for API call - using cosmetic-specific columns
                product_name = str(row.get('Барааны нэр', ''))
                description = str(row.get('Зориулалт', ''))
                mark = str(row.get('Марк', ''))
                foreign_name = str(row.get('Гадаад нэр', ''))
                category = str(row.get('Ангилал', ''))
                
                # Skip if product name is empty
                if not product_name or product_name == 'nan':
                    batch_results.append("Unknown")
                    continue
                
                # Create prompt
                prompt = self.create_brand_prompt(
                    product_name=product_name,
                    description=description if description != 'nan' else None,
                    mark=mark if mark != 'nan' else None,
                    foreign_name=foreign_name if foreign_name != 'nan' else None,
                    category=category if category != 'nan' else None
                )
                
                # Call API
                brand = self.call_deepseek_api(prompt)
                batch_results.append(brand)
                
                total_processed += 1
                
                # Progress update
                if total_processed % 10 == 0:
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
    
    print("🤖 COSMETIC BRANDS FILLING WITH DEEPSEEK API")
    print("=" * 60)
    
    # File paths
    input_file = "cos AI.xlsx"
    output_file = "cos_AI_with_brands_filled.csv"
    
    print(f"📊 Input file: {input_file}")
    print(f"💾 Output file: {output_file}")
    
    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"❌ Input file not found: {input_file}")
        return
    
    # Load data
    print(f"\n📖 Loading data...")
    try:
        df = pd.read_excel(input_file, engine='openpyxl')
        print(f"✅ Loaded {len(df):,} records with {len(df.columns)} columns")
        print(f"Columns: {list(df.columns)}")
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
        print(f"\n❌ DEEPSEEK_API_KEY not found")
        print(f"Please add your API key to the .env file:")
        print(f"DEEPSEEK_API_KEY=your-api-key-here")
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

    # Test with 20 random records first
    if len(needs_filling) > 20:
        needs_filling = needs_filling.sample(n=20, random_state=42)
        print(f"\n🔄 Found {len(df[df[brand_col].isnull() | (df[brand_col] == '')]),:} total records that need brand filling")
        print(f"📊 Testing with 20 random records first")
    else:
        print(f"\n🔄 Found {len(needs_filling):,} records that need brand filling")
        print(f"📊 Processing all {len(needs_filling)} records")
    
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
        # Process in batches to be respectful to API
        # For large datasets (11k+ records), you can optimize:
        # - Reduce delay to 0.5-1.0 seconds (faster but more aggressive)
        # - Increase batch_size to 20-50 (more efficient)
        predicted_brands = brand_filler.process_batch(
            needs_filling,
            batch_size=20,  # Larger batches for efficiency
            delay=1.0       # Faster processing (1 second delay)
        )
        
        # Update the dataframe
        df_updated = df.copy()

        # Get the indices of records that were processed
        processed_indices = needs_filling.index[:len(predicted_brands)]

        # Debug: Show what brands were predicted
        print(f"\n🔍 DEBUG: Predicted brands sample:")
        for i, brand in enumerate(predicted_brands[:5]):
            print(f"  {i+1}. {brand}")

        print(f"\n🔄 Updating {len(predicted_brands)} records with predicted brands...")

        # Update only the processed records
        for i, brand in enumerate(predicted_brands):
            idx = processed_indices[i]
            df_updated.loc[idx, brand_col] = brand

        # Verify the update worked
        updated_count = df_updated[brand_col].notna().sum()
        print(f"✅ Updated dataframe now has {updated_count} non-null brands")
        
        # Save results as CSV - use save-file approach
        print(f"\n💾 Saving results...")

        # Convert to CSV string
        csv_content = df_updated.to_csv(index=False)

        # Save using a simple approach that should work
        output_filename = "cos_AI_brands_filled.csv"

        try:
            # Write the CSV content directly
            with open(output_filename, 'w', encoding='utf-8') as f:
                f.write(csv_content)
            print(f"✅ Successfully saved to {output_filename}")
            output_file = output_filename

        except Exception as save_error:
            print(f"❌ Error saving to current directory: {save_error}")

            # Fallback: Save to temp and copy content for manual saving
            import tempfile
            temp_dir = tempfile.gettempdir()
            temp_file = os.path.join(temp_dir, "cos_AI_brands_filled.csv")

            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(csv_content)
            print(f"✅ Saved to temp directory: {temp_file}")

            # Also create a Python script to save the file
            save_script = f'''
# Auto-generated script to save the CSV file
import os

csv_content = """{csv_content}"""

with open("cos_AI_brands_filled.csv", "w", encoding="utf-8") as f:
    f.write(csv_content)

print("✅ File saved successfully!")
'''

            with open("save_csv_file.py", "w", encoding="utf-8") as f:
                f.write(save_script)
            print(f"📝 Created save_csv_file.py - run this to save the CSV file")
            output_file = temp_file
        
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
