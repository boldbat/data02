#!/usr/bin/env python3
"""
Debug English brand extraction
"""

import requests
import json

def debug_extract_brand(description, api_key):
    """Debug version to see raw API responses"""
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
        "max_tokens": 30,
        "temperature": 0.1
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=15)
        if response.status_code == 200:
            result = response.json()
            raw_response = result['choices'][0]['message']['content']
            
            print(f"Raw API response: '{raw_response}'")
            
            # Clean step by step
            brand = raw_response.strip()
            print(f"After strip: '{brand}'")

            # Remove markdown formatting
            brand = brand.replace('**', '').replace('*', '')
            print(f"After markdown removal: '{brand}'")

            # Remove quotes
            brand = brand.replace('"', '').replace("'", "")
            print(f"After quote removal: '{brand}'")

            # Remove common prefixes (more comprehensive)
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
                    print(f"After removing '{prefix}': '{brand}'")
                    break

            # Remove trailing punctuation
            brand = brand.rstrip('.,!?:')
            print(f"After punctuation removal: '{brand}'")

            # Remove extra whitespace and newlines
            brand = ' '.join(brand.split())
            print(f"After whitespace cleanup: '{brand}'")

            if brand.lower() in ['none', 'unknown', 'n/a', 'not found', 'no brand', 'generic']:
                print("Filtered out as non-brand")
                return None

            if len(brand) > 50:  # Increased limit for compound brands
                print("Too long, likely not a brand")
                return None
                
            return brand
        else:
            print(f"API Error: {response.status_code}")
            return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_english_extraction():
    """Test English brand extraction with debug output"""
    API_KEY = "sk-b1ff89e6b1594aecaf98159bb1033736"
    
    test_cases = [
        "Лейз чипсы картофельные со вкусом сыра 150г",
        "Средство для мытья посуды Fairy лимон 500мл",
        "Водка Русский Стандарт Платинум 40% 0,7л",
        "Кока-Кола классик 330мл банка",
        "Шампунь Head & Shoulders против перхоти 400мл"
    ]
    
    print("🔍 Debug English Brand Extraction")
    print("=" * 60)
    
    for i, description in enumerate(test_cases, 1):
        print(f"\n{i}. Testing: {description}")
        print("-" * 50)
        
        brand = debug_extract_brand(description, API_KEY)
        print(f"Final result: '{brand}'")
        print()

if __name__ == "__main__":
    test_english_extraction()
