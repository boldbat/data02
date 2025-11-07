#!/usr/bin/env python3
"""
Quick fix to manually update the first 100 brands since the API processing completed
but the DataFrame update failed
"""

import pandas as pd
import requests
import os

def get_brand_for_product(product_name, api_key):
    """Get brand prediction for a single product"""
    
    prompt = f"""You are an expert in identifying product brands from trade data.

Analyze this product and predict the most likely BRAND name:

Product Name: {product_name}

Rules:
1. Return ONLY the brand name, nothing else
2. If no clear brand is identifiable, return "Unknown"
3. Use the most common/standard brand name format
4. For generic products without clear brands, return "Generic"

Examples:
- "Toyota Prius" → "Toyota"
- "iPhone 15" → "Apple"
- "Нүүрс, коксжих" → "Generic"

Brand name:"""
    
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 50,
            "temperature": 0.1
        }
        
        response = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            brand = result['choices'][0]['message']['content'].strip()
            return brand.replace('"', '').replace("'", "").strip()
        else:
            return "Unknown"
            
    except Exception as e:
        print(f"Error for {product_name}: {e}")
        return "Unknown"

def quick_fix_brands():
    """Quick fix to fill the first 100 brands"""
    
    print("🔧 QUICK FIX: Filling first 100 brands")
    print("=" * 50)
    
    # Load the original file
    input_file = "/Users/paami/Documents/github/sharewallet/W14_random_sample_500_rows.csv"
    output_file = "W14_sample_with_100_brands_filled.csv"
    
    try:
        df = pd.read_csv(input_file)
        print(f"✅ Loaded {len(df)} records")
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return
    
    # Get API key
    api_key = os.getenv('DEEPSEEK_API_KEY') or 'sk-f1627c62e7ae4ba7ad28de6f67474a98'
    
    # Process first 100 records
    print(f"🔄 Processing first 100 records...")
    
    brand_col = 'Брэнд'
    
    for i in range(min(100, len(df))):
        product_name = str(df.iloc[i]['Барааны нэр'])
        
        if pd.isna(df.iloc[i][brand_col]) or df.iloc[i][brand_col] == '':
            print(f"  {i+1:3d}/100: Processing '{product_name[:40]}...'")
            
            brand = get_brand_for_product(product_name, api_key)
            df.iloc[i, df.columns.get_loc(brand_col)] = brand
            
            print(f"         → {brand}")
            
            # Small delay
            import time
            time.sleep(1)
        else:
            print(f"  {i+1:3d}/100: Already has brand")
        
        # Progress update
        if (i + 1) % 25 == 0:
            print(f"    Progress: {i+1}/100 completed")
    
    # Save results
    print(f"\n💾 Saving results to {output_file}...")
    df.to_csv(output_file, index=False)
    
    # Show results
    filled_brands = df[brand_col].head(100).value_counts()
    
    print(f"\n🎉 QUICK FIX COMPLETE!")
    print("=" * 50)
    print(f"📊 First 100 brands filled")
    print(f"💾 Output file: {output_file}")
    
    print(f"\n📈 BRAND DISTRIBUTION (first 100):")
    for brand, count in filled_brands.head(10).items():
        print(f"  {brand}: {count} records")
    
    print(f"\n👀 SAMPLE RESULTS:")
    sample = df[['Барааны нэр', brand_col]].head(5)
    for _, row in sample.iterrows():
        product = str(row['Барааны нэр'])[:40] + "..." if len(str(row['Барааны нэр'])) > 40 else str(row['Барааны нэр'])
        print(f"  {product} → {row[brand_col]}")

if __name__ == "__main__":
    quick_fix_brands()
