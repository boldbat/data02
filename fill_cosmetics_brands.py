#!/usr/bin/env python3
"""
Fill brands for cosmetics/skincare products using DeepSeek API
Specialized for cos AI.xlsx file
"""

import pandas as pd
import requests
import json
import time
import os
from datetime import datetime

class CosmeticsBrandFiller:
    def __init__(self, api_key=None):
        """Initialize the DeepSeek API client for cosmetics"""
        self.api_key = api_key or os.getenv('DEEPSEEK_API_KEY')
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
    def create_cosmetics_brand_prompt(self, product_name, purpose=None, mark=None, foreign_name=None, category=None):
        """Create a specialized prompt for cosmetics brand prediction"""
        
        prompt = f"""You are an expert in cosmetics and skincare brands. Analyze this product and predict the most likely BRAND name.

Product Information:
- Product Name (Mongolian): {product_name}
"""
        
        if purpose:
            prompt += f"- Purpose/Use: {purpose}\n"
        if mark:
            prompt += f"- Mark/Model: {mark}\n"
        if foreign_name:
            prompt += f"- Foreign Name: {foreign_name}\n"
        if category:
            prompt += f"- Category: {category}\n"
            
        prompt += """
Rules for Cosmetics/Skincare Brands:
1. Return ONLY the brand name, nothing else
2. Focus on well-known cosmetics and skincare brands
3. Consider the product type (deodorant, skincare, etc.)
4. If no clear brand is identifiable, return "Unknown"
5. For generic/unbranded products, return "Generic"

Common Cosmetics Brands:
- Deodorants: Nivea, Dove, Rexona, Old Spice, Axe, Secret, Degree
- Skincare: L'Oréal, Olay, Neutrogena, Clinique, Estée Lauder
- Korean: The Face Shop, Innisfree, Etude House, Missha
- Japanese: Shiseido, SK-II, Hada Labo
- Luxury: Chanel, Dior, Lancôme, YSL

Examples:
- "Хөлс дарагч" (deodorant) → Could be "Nivea", "Dove", "Rexona" etc.
- "Нүүрний тос" (face cream) → Could be "Olay", "L'Oréal", "Neutrogena" etc.
- "Шампунь" → Could be "Head & Shoulders", "Pantene", "L'Oréal" etc.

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
                    "max_tokens": 30,
                    "temperature": 0.2,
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
                    if len(brand) > 50:  # Too long, probably not a brand
                        brand = "Unknown"
                    
                    return brand
                else:
                    print(f"API Error {response.status_code}: {response.text}")
                    if attempt < max_retries - 1:
                        time.sleep(2 ** attempt)
                        continue
                    return "Unknown"
                    
            except Exception as e:
                print(f"Request failed (attempt {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                return "Unknown"
        
        return "Unknown"

def analyze_cosmetics_file():
    """Analyze the cosmetics Excel file"""
    
    print("🧴 ANALYZING COSMETICS FILE")
    print("=" * 50)
    
    file_path = "/Users/paami/Documents/github/sharewallet/cos AI.xlsx"
    
    try:
        df = pd.read_excel(file_path)
        print(f"✅ Loaded {len(df):,} cosmetics records")
        
        # Show column info
        print(f"\n📋 AVAILABLE COLUMNS:")
        for i, col in enumerate(df.columns, 1):
            non_null = df[col].count()
            print(f"  {i}. {col}: {non_null}/{len(df)} non-null")
        
        # Analyze brand column
        brand_col = 'Брэнд'
        missing_brands = df[brand_col].isnull().sum() + (df[brand_col] == '').sum()
        
        print(f"\n📊 BRAND STATUS:")
        print(f"Total records: {len(df):,}")
        print(f"Missing brands: {missing_brands:,}")
        print(f"Need to fill: {missing_brands:,} brands")
        
        # Show product samples
        print(f"\n🧴 PRODUCT SAMPLES:")
        sample_products = df[['Барааны нэр', 'Зориулалт', 'Марк', 'Гадаад нэр']].head(10)
        for i, (_, row) in enumerate(sample_products.iterrows(), 1):
            print(f"  {i:2d}. {row['Барааны нэр']} | {row['Зориулалт']} | {row['Марк']}")
        
        return df
        
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return None

def test_cosmetics_brands(df, test_count=20):
    """Test brand prediction on sample cosmetics records"""
    
    print(f"\n🧪 TESTING BRAND PREDICTION ON {test_count} RECORDS")
    print("=" * 60)
    
    # Check API key
    api_key = os.getenv('DEEPSEEK_API_KEY') or 'sk-f1627c62e7ae4ba7ad28de6f67474a98'
    
    if not api_key:
        print("❌ No API key found")
        return
    
    # Initialize brand filler
    brand_filler = CosmeticsBrandFiller(api_key)
    
    # Get first test_count records
    test_records = df.head(test_count)
    
    print(f"🔄 Processing {len(test_records)} test records...")
    
    results = []
    
    for i, (_, row) in enumerate(test_records.iterrows(), 1):
        product_name = str(row['Барааны нэр'])
        purpose = str(row['Зориулалт']) if pd.notna(row['Зориулалт']) else None
        mark = str(row['Марк']) if pd.notna(row['Марк']) else None
        foreign_name = str(row['Гадаад нэр']) if pd.notna(row['Гадаад нэр']) else None
        category = str(row['Ангилал']) if pd.notna(row['Ангилал']) else None
        
        print(f"\n{i:2d}/20: {product_name}")
        
        # Create prompt
        prompt = brand_filler.create_cosmetics_brand_prompt(
            product_name=product_name,
            purpose=purpose,
            mark=mark,
            foreign_name=foreign_name,
            category=category
        )
        
        # Get brand prediction
        predicted_brand = brand_filler.call_deepseek_api(prompt)
        
        print(f"      → {predicted_brand}")
        
        results.append({
            'Product': product_name,
            'Purpose': purpose,
            'Mark': mark,
            'Foreign_Name': foreign_name,
            'Predicted_Brand': predicted_brand
        })
        
        # Small delay
        time.sleep(1.5)
        
        # Progress update
        if i % 5 == 0:
            print(f"    Progress: {i}/{test_count} completed")
    
    # Show results summary
    print(f"\n📊 TEST RESULTS SUMMARY:")
    print("-" * 40)
    
    brand_counts = {}
    for result in results:
        brand = result['Predicted_Brand']
        brand_counts[brand] = brand_counts.get(brand, 0) + 1
    
    print(f"Brand distribution:")
    for brand, count in sorted(brand_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {brand}: {count} products")
    
    # Show detailed results
    print(f"\n📝 DETAILED RESULTS:")
    print("-" * 60)
    for i, result in enumerate(results, 1):
        product_short = result['Product'][:30] + "..." if len(result['Product']) > 30 else result['Product']
        print(f"{i:2d}. {product_short} → {result['Predicted_Brand']}")
    
    # Ask if user wants to proceed
    print(f"\n🤔 EVALUATION:")
    print("Do the brand predictions look reasonable for cosmetics products?")
    proceed = input("Proceed with full processing of all 191 records? (y/n): ").strip().lower()
    
    if proceed == 'y':
        return True
    else:
        print("Test completed. Adjust parameters if needed.")
        return False

def main():
    """Main function for cosmetics brand filling"""
    
    print("🧴 COSMETICS BRAND FILLING - DEEPSEEK AI")
    print("=" * 60)
    
    # Analyze the file
    df = analyze_cosmetics_file()
    
    if df is None:
        return
    
    # Test on 20 records
    proceed = test_cosmetics_brands(df, test_count=20)
    
    if proceed:
        print(f"\n🚀 Ready to process all {len(df)} records!")
        print("Set your API key and run the full processing script.")
        print("Estimated cost for 191 records: ~$0.04 USD")
        print("Estimated time: ~6 minutes")
    else:
        print(f"\n✅ Test completed. Review results and adjust if needed.")

if __name__ == "__main__":
    main()
