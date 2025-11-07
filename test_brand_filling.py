#!/usr/bin/env python3
"""
Test script to fill brands for just a few records first
"""

import pandas as pd
import requests
import json
import os

def test_api_key():
    """Test if API key works"""
    
    api_key = input("Enter your DeepSeek API key: ").strip()
    
    if not api_key:
        print("❌ No API key provided")
        return None
    
    print("🔗 Testing API connection...")
    
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "user",
                    "content": "Hello, respond with just 'API_TEST_OK'"
                }
            ],
            "max_tokens": 10,
            "temperature": 0.1
        }
        
        response = requests.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            test_response = result['choices'][0]['message']['content'].strip()
            print(f"✅ API test successful! Response: '{test_response}'")
            return api_key
        else:
            print(f"❌ API test failed: {response.status_code}")
            print(f"Error: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return None

def predict_brand(product_name, api_key):
    """Predict brand for a single product"""
    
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
- "Manitou уул уурхайн сэрээт ачигч" → "Manitou"

Brand name:"""
    
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "deepseek-chat",
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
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
            brand = brand.replace('"', '').replace("'", "").strip()
            return brand
        else:
            print(f"API Error: {response.status_code}")
            return "Unknown"
            
    except Exception as e:
        print(f"Request failed: {e}")
        return "Unknown"

def test_few_records():
    """Test brand prediction on a few records"""
    
    print("🧪 TESTING BRAND PREDICTION ON SAMPLE RECORDS")
    print("=" * 60)
    
    # Load sample file
    file_path = "/Users/paami/Documents/github/sharewallet/W14_random_sample_500_rows.csv"
    
    try:
        df = pd.read_csv(file_path)
        print(f"✅ Loaded {len(df)} records")
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return
    
    # Test API key
    api_key = test_api_key()
    if not api_key:
        return
    
    # Get first 5 products for testing
    test_products = df['Барааны нэр'].head(5).tolist()
    
    print(f"\n🔍 Testing brand prediction on 5 products...")
    print("-" * 50)
    
    results = []
    
    for i, product in enumerate(test_products, 1):
        print(f"\n{i}. Product: {product}")
        
        # Predict brand
        brand = predict_brand(product, api_key)
        print(f"   Predicted Brand: {brand}")
        
        results.append({
            'Product': product,
            'Predicted_Brand': brand
        })
    
    # Show results summary
    print(f"\n📊 TEST RESULTS SUMMARY:")
    print("-" * 30)
    for result in results:
        product_short = result['Product'][:40] + "..." if len(result['Product']) > 40 else result['Product']
        print(f"• {product_short} → {result['Predicted_Brand']}")
    
    # Ask if user wants to proceed with full processing
    print(f"\n🤔 Do the results look reasonable?")
    proceed = input("Proceed with full 500 records? (y/n): ").strip().lower()
    
    if proceed == 'y':
        print(f"\n🚀 Setting up environment variable...")
        print(f"Run this command in your terminal:")
        print(f"export DEEPSEEK_API_KEY='{api_key}'")
        print(f"\nThen run:")
        print(f"python3 fill_brand_with_deepseek.py")
    else:
        print(f"\n✅ Test completed. Adjust the script if needed.")

if __name__ == "__main__":
    test_few_records()
