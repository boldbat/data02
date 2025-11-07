#!/usr/bin/env python3
"""
Quick test of AI brand extraction on sample data
"""

import pandas as pd
import requests
import json
import time

def extract_brand_ai(description, api_key):
    """Extract brand using DeepSeek API"""
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    prompt = f"""Extract the brand name from this product description and return it in ENGLISH only.

Rules:
1. Return ONLY the brand name in English
2. If the brand is in Cyrillic/Russian, translate it to English
3. Use the most common English spelling of international brands
4. If no clear brand exists, return "None"

Examples:
- "Лейз чипсы" → "Lays"
- "Кока-Кола напиток" → "Coca-Cola"
- "Русский Стандарт водка" → "Russian Standard"

Product: "{description}"

English brand name:"""

    payload = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 20,
        "temperature": 0.1
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=15)
        if response.status_code == 200:
            result = response.json()
            brand = result['choices'][0]['message']['content'].strip()

            # Remove markdown formatting
            brand = brand.replace('**', '').replace('*', '')

            # Remove quotes
            brand = brand.replace('"', '').replace("'", "")

            # Remove common prefixes
            prefixes = [
                'The English brand name is:',
                'English brand name:',
                'The brand name in English is:',
                'Brand name:',
                'Brand:',
                'The brand is',
                'The brand name is'
            ]
            for prefix in prefixes:
                if brand.startswith(prefix):
                    brand = brand[len(prefix):].strip()
                    break

            # Remove trailing punctuation
            brand = brand.rstrip('.,!?:')

            # Remove extra whitespace and newlines
            brand = ' '.join(brand.split())

            if brand.lower() in ['none', 'unknown', 'n/a', 'no brand', 'not found']:
                return None

            # If too long, likely not a brand
            if len(brand) > 50:
                return None

            return brand
        else:
            print(f"API Error: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_brand_extraction():
    """Test AI brand extraction on sample data"""
    API_KEY = "sk-b1ff89e6b1594aecaf98159bb1033736"
    
    print("Testing AI Brand Extraction")
    print("=" * 50)
    
    # Load sample data
    try:
        df = pd.read_excel('processed_import_data.xlsx')
        print(f"Loaded {len(df)} records")
        
        # Get some interesting samples
        sample_data = df[df['Марк'].notna()].head(20)
        
        print("\nTesting on sample product descriptions:")
        print("-" * 80)
        
        for i, row in sample_data.iterrows():
            description = row['Марк']
            original_brand = row['Брэнд']
            
            print(f"\n{i+1}. Description: {description[:100]}...")
            print(f"   Original Brand: {original_brand}")
            
            # Extract with AI
            ai_brand = extract_brand_ai(description, API_KEY)
            print(f"   AI Brand: {ai_brand}")
            
            # Compare
            if ai_brand and original_brand and not pd.isna(original_brand):
                if ai_brand.lower() == str(original_brand).lower():
                    print("   ✓ MATCH")
                else:
                    print("   ⚠ DIFFERENT")
            elif ai_brand and (not original_brand or pd.isna(original_brand)):
                print("   ✓ NEW BRAND FOUND")
            elif not ai_brand and original_brand and not pd.isna(original_brand):
                print("   ⚠ AI MISSED")
            else:
                print("   - NO BRAND")
            
            # Small delay
            time.sleep(0.5)
            
    except FileNotFoundError:
        print("Error: processed_import_data.xlsx not found")
        return
    except Exception as e:
        print(f"Error: {e}")
        return

def test_specific_examples():
    """Test on specific challenging examples"""
    API_KEY = "sk-b1ff89e6b1594aecaf98159bb1033736"
    
    test_cases = [
        "Пивной напиток Эсса светлое 0,5л банка",
        "Лейз чипсы картофельные со вкусом сыра 150г",
        "Средство для мытья посуды Fairy лимон 500мл",
        "Шампунь Head & Shoulders против перхоти 400мл",
        "Водка Русский Стандарт Платинум 40% 0,7л",
        "Сок яблочный Rich натуральный 1л",
        "Мыло туалетное Dove красота и уход 90г",
        "Стиральный порошок Persil Color 3кг",
        "Зубная паста Colgate Total 12 75мл",
        "Крем для лица Garnier увлажняющий 50мл",
        "Кока-Кола классик 330мл банка",
        "Пепси напиток газированный 0,5л",
        "Самсунг Galaxy телефон",
        "Найк кроссовки спортивные",
        "БМВ автомобиль седан"
    ]
    
    print("\n" + "=" * 50)
    print("Testing Specific Examples")
    print("=" * 50)
    
    for i, description in enumerate(test_cases, 1):
        print(f"\n{i}. {description}")
        brand = extract_brand_ai(description, API_KEY)
        print(f"   Extracted Brand: {brand}")
        time.sleep(0.5)

if __name__ == "__main__":
    # Test specific examples first
    test_specific_examples()

    # Ask if user wants to test on actual data
    print("\n" + "=" * 80)
    choice = input("Test on actual data? (y/n): ").strip().lower()
    if choice == 'y':
        test_brand_extraction()
