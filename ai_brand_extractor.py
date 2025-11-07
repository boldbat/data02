#!/usr/bin/env python3
"""
AI-Enhanced Brand Extraction using DeepSeek API
Extracts brand names from product descriptions with high accuracy
"""

import pandas as pd
import requests
import json
import time
import re
from typing import Optional, List, Dict
import warnings
warnings.filterwarnings('ignore')

class AIBrandExtractor:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Cache for API responses to avoid duplicate calls
        self.cache = {}

        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.1  # 100ms between requests

        # Common brand translations (Cyrillic to English)
        self.brand_translations = {
            'Лейз': 'Lays',
            'Кока-Кола': 'Coca-Cola',
            'Пепси': 'Pepsi',
            'Русский Стандарт': 'Russian Standard',
            'Персил': 'Persil',
            'Фейри': 'Fairy',
            'Хэд энд Шолдерс': 'Head & Shoulders',
            'Колгейт': 'Colgate',
            'Гарньер': 'Garnier',
            'Дав': 'Dove',
            'Нивея': 'Nivea',
            'Лореаль': 'L\'Oreal',
            'Самсунг': 'Samsung',
            'Эппл': 'Apple',
            'Сони': 'Sony',
            'Панасоник': 'Panasonic',
            'Тойота': 'Toyota',
            'Хонда': 'Honda',
            'Мерседес': 'Mercedes',
            'БМВ': 'BMW',
            'Фольксваген': 'Volkswagen',
            'Адидас': 'Adidas',
            'Найк': 'Nike',
            'Пума': 'Puma'
        }
        
    def extract_brand_with_ai(self, product_description: str) -> Optional[str]:
        """Extract brand name using DeepSeek API"""
        if not product_description or pd.isna(product_description):
            return None

        # Check cache first
        cache_key = str(product_description).strip()
        if cache_key in self.cache:
            return self.cache[cache_key]

        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)

        # Optimized prompt for English brand names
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
- "Head & Shoulders шампунь" → "Head & Shoulders"

Product: "{product_description}"

English brand name:"""

        try:
            payload = {
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 20,
                "temperature": 0.1,
                "stream": False
            }

            response = requests.post(
                self.base_url,
                headers=self.headers,
                json=payload,
                timeout=15
            )

            self.last_request_time = time.time()

            if response.status_code == 200:
                result = response.json()
                brand = result['choices'][0]['message']['content'].strip()

                # Enhanced cleaning
                # Remove markdown formatting
                brand = brand.replace('**', '').replace('*', '')

                # Remove quotes
                brand = brand.replace('"', '').replace("'", "")

                # Remove common prefixes (comprehensive list)
                prefixes = [
                    'The English brand name is:',
                    'English brand name:',
                    'The brand name in English is:',
                    'Brand name:',
                    'Brand:',
                    'The brand is',
                    'The brand name is',
                    'Brand name (one word or phrase only):'
                ]
                for prefix in prefixes:
                    if brand.startswith(prefix):
                        brand = brand[len(prefix):].strip()
                        break

                # Remove trailing punctuation
                brand = brand.rstrip('.,!?:')

                # Remove extra whitespace and newlines
                brand = ' '.join(brand.split())

                # Clean up the response
                brand = self.clean_brand_name(brand)

                # Apply brand translations
                brand = self.translate_brand_to_english(brand)

                # Cache the result
                self.cache[cache_key] = brand
                return brand
            else:
                print(f"API Error {response.status_code}")
                return None

        except Exception as e:
            print(f"API Error: {str(e)[:50]}...")
            return None
    
    def clean_brand_name(self, brand: str) -> Optional[str]:
        """Clean and validate the extracted brand name"""
        if not brand:
            return None
            
        # Remove common prefixes/suffixes
        brand = re.sub(r'^(Brand name:|Brand:|The brand is:|Answer:)', '', brand, flags=re.IGNORECASE).strip()
        brand = re.sub(r'["\']', '', brand)  # Remove quotes
        
        # If it's "Unknown" or similar, return None
        if brand.lower() in ['unknown', 'none', 'n/a', 'not found', 'no brand', 'generic', 'no brand found']:
            return None
            
        # If it's too long (likely not a brand name), return None
        if len(brand) > 50:  # Increased for compound brands like "Head & Shoulders"
            return None
            
        # If it contains common non-brand words, return None
        non_brand_words = [
            'product', 'item', 'goods', 'merchandise', 'commodity',
            'bottle', 'can', 'box', 'package', 'container',
            'organic', 'natural', 'premium', 'deluxe', 'standard'
        ]
        
        if any(word in brand.lower() for word in non_brand_words):
            return None
            
        return brand.strip()

    def translate_brand_to_english(self, brand: str) -> Optional[str]:
        """Translate brand name to English if it's in Cyrillic"""
        if not brand:
            return None

        # Check direct translations first
        if brand in self.brand_translations:
            return self.brand_translations[brand]

        # Check case-insensitive matches
        for cyrillic, english in self.brand_translations.items():
            if brand.lower() == cyrillic.lower():
                return english

        # If already in English or no translation found, return as is
        return brand

    def process_batch(self, descriptions: List[str], batch_size: int = 10) -> List[Optional[str]]:
        """Process multiple descriptions in batches"""
        results = []
        total = len(descriptions)
        
        for i in range(0, total, batch_size):
            batch = descriptions[i:i + batch_size]
            batch_results = []
            
            print(f"Processing batch {i//batch_size + 1}/{(total + batch_size - 1)//batch_size}")
            
            for desc in batch:
                brand = self.extract_brand_with_ai(desc)
                batch_results.append(brand)
                
                # Small delay between requests in batch
                time.sleep(0.05)
            
            results.extend(batch_results)
            
            # Longer delay between batches
            if i + batch_size < total:
                time.sleep(1)
                
        return results

def enhance_brand_extraction(input_file: str, output_file: str, api_key: str, sample_size: Optional[int] = None):
    """
    Enhance brand extraction for the entire dataset
    
    Args:
        input_file: Path to the processed import data Excel file
        output_file: Path to save the enhanced data
        api_key: DeepSeek API key
        sample_size: If provided, only process this many records (for testing)
    """
    print("Loading data...")
    df = pd.read_excel(input_file)
    
    if sample_size:
        print(f"Processing sample of {sample_size} records for testing...")
        df = df.head(sample_size)
    
    print(f"Total records to process: {len(df)}")
    
    # Initialize AI extractor
    extractor = AIBrandExtractor(api_key)
    
    # Get unique product descriptions to minimize API calls
    unique_descriptions = df['Марк'].dropna().unique()
    print(f"Unique product descriptions: {len(unique_descriptions)}")

    # Process unique descriptions
    print("Extracting brands using AI...")
    brand_mapping = {}

    for i, desc in enumerate(unique_descriptions):
        if i % 10 == 0:
            print(f"Processed {i}/{len(unique_descriptions)} descriptions...")

        brand = extractor.extract_brand_with_ai(desc)
        brand_mapping[desc] = brand

        # Save progress every 50 items
        if i % 50 == 0 and i > 0:
            print(f"  Saving progress... ({i} completed)")
            temp_file = f"temp_brand_mapping_{i}.json"
            with open(temp_file, 'w', encoding='utf-8') as f:
                json.dump(brand_mapping, f, ensure_ascii=False, indent=2)
    
    # Apply the mapping to the full dataset
    print("Applying brand mapping to dataset...")
    df['AI_Брэнд'] = df['Марк'].map(brand_mapping)
    
    # Compare with original brand extraction
    df['Original_Брэнд'] = df['Брэнд']  # Keep original for comparison
    
    # Use AI brand if available, otherwise fall back to original
    df['Брэнд'] = df['AI_Брэнд'].fillna(df['Original_Брэнд'])
    
    # Statistics
    ai_extracted = df['AI_Брэнд'].notna().sum()
    original_extracted = df['Original_Брэнд'].notna().sum()
    total_extracted = df['Брэнд'].notna().sum()
    
    print(f"\nBrand Extraction Results:")
    print(f"  AI extracted: {ai_extracted} ({ai_extracted/len(df)*100:.1f}%)")
    print(f"  Original extracted: {original_extracted} ({original_extracted/len(df)*100:.1f}%)")
    print(f"  Total with brands: {total_extracted} ({total_extracted/len(df)*100:.1f}%)")
    print(f"  Improvement: +{ai_extracted - original_extracted} brands")
    
    # Show some examples
    print(f"\nSample AI-extracted brands:")
    ai_brands = df[df['AI_Брэнд'].notna()]['AI_Брэнд'].value_counts().head(10)
    for brand, count in ai_brands.items():
        print(f"  {brand}: {count} products")
    
    # Save enhanced data
    print(f"\nSaving enhanced data to {output_file}...")
    df.to_excel(output_file, index=False)
    
    # Save brand mapping for future use
    mapping_file = output_file.replace('.xlsx', '_brand_mapping.json')
    with open(mapping_file, 'w', encoding='utf-8') as f:
        json.dump(brand_mapping, f, ensure_ascii=False, indent=2)
    
    print(f"Brand mapping saved to {mapping_file}")
    print("Enhancement complete!")
    
    return df

def test_api_connection(api_key: str):
    """Test the DeepSeek API connection with a sample request"""
    print("Testing DeepSeek API connection...")
    
    extractor = AIBrandExtractor(api_key)
    test_description = "Coca-Cola Classic 330ml can"
    
    result = extractor.extract_brand_with_ai(test_description)
    
    if result:
        print(f"✓ API test successful!")
        print(f"  Test input: '{test_description}'")
        print(f"  Extracted brand: '{result}'")
        return True
    else:
        print("✗ API test failed!")
        return False

def main():
    """Main function to run the enhanced brand extraction"""
    API_KEY = "sk-b1ff89e6b1594aecaf98159bb1033736"
    INPUT_FILE = "processed_import_data.xlsx"
    OUTPUT_FILE = "ai_enhanced_import_data.xlsx"
    
    # Test API connection first
    if not test_api_connection(API_KEY):
        print("Please check your API key and internet connection.")
        return
    
    # Ask user for confirmation
    print(f"\nThis will process the entire dataset ({INPUT_FILE})")
    print("This may take a while and will use API credits.")
    print("Would you like to:")
    print("1. Run a small test (100 records)")
    print("2. Process the full dataset")
    print("3. Cancel")
    
    choice = input("Enter your choice (1/2/3): ").strip()
    
    if choice == "1":
        enhance_brand_extraction(INPUT_FILE, "test_" + OUTPUT_FILE, API_KEY, sample_size=100)
    elif choice == "2":
        enhance_brand_extraction(INPUT_FILE, OUTPUT_FILE, API_KEY)
    else:
        print("Operation cancelled.")

if __name__ == "__main__":
    main()
