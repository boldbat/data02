#!/usr/bin/env python3
"""
High-Quality English Brand Extraction with DeepSeek API
Focus on accuracy and quality over cost optimization
"""

import pandas as pd
import requests
import json
import time
import re
from typing import Optional, Dict, Set
import warnings
warnings.filterwarnings('ignore')

class QualityBrandExtractor:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # Cache for API responses
        self.cache = {}
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 0.2  # Slower for better quality
        
        # Comprehensive brand translations (Cyrillic to English)
        self.brand_translations = {
            # Popular international brands
            'лейз': 'Lays', 'кока-кола': 'Coca-Cola', 'пепси': 'Pepsi',
            'русский стандарт': 'Russian Standard', 'персил': 'Persil',
            'фейри': 'Fairy', 'хэд энд шолдерс': 'Head & Shoulders',
            'колгейт': 'Colgate', 'гарньер': 'Garnier', 'дав': 'Dove',
            'нивея': 'Nivea', 'лореаль': 'L\'Oreal', 'орео': 'Oreo',
            
            # Technology brands
            'самсунг': 'Samsung', 'эппл': 'Apple', 'сони': 'Sony',
            'панасоник': 'Panasonic', 'филипс': 'Philips',
            
            # Automotive brands
            'тойота': 'Toyota', 'хонда': 'Honda', 'мерседес': 'Mercedes',
            'бмв': 'BMW', 'фольксваген': 'Volkswagen', 'ауди': 'Audi',
            
            # Fashion brands
            'адидас': 'Adidas', 'найк': 'Nike', 'пума': 'Puma',
            'зара': 'Zara', 'хм': 'H&M',
            
            # Food brands
            'макдоналдс': 'McDonalds', 'кфс': 'KFC', 'старбакс': 'Starbucks',
            'нестле': 'Nestle', 'данон': 'Danone',
            
            # Alcohol brands
            'абсолют': 'Absolut', 'смирнофф': 'Smirnoff', 'джонни уокер': 'Johnnie Walker',
            'хеннесси': 'Hennessy', 'мартини': 'Martini',
            
            # Cosmetics brands
            'макс фактор': 'Max Factor', 'мейбеллин': 'Maybelline',
            'ревлон': 'Revlon', 'эсте лаудер': 'Estee Lauder'
        }
        
        # Generic terms that are NOT brands (expanded list)
        self.non_brand_terms = {
            # Russian/Cyrillic generic terms
            'крем', 'мыло', 'шампунь', 'паста', 'порошок', 'средство', 'напиток',
            'сок', 'вода', 'чай', 'кофе', 'пиво', 'вино', 'водка', 'молоко',
            'масло', 'сахар', 'соль', 'мука', 'рис', 'крупа', 'макароны',
            'хлеб', 'печенье', 'конфеты', 'шоколад', 'торт', 'пирог',
            'мясо', 'рыба', 'курица', 'говядина', 'свинина', 'колбаса',
            'сыр', 'творог', 'йогурт', 'кефир', 'сметана', 'масло',
            'овощи', 'фрукты', 'ягоды', 'орехи', 'семечки',
            'одежда', 'обувь', 'сумка', 'часы', 'очки', 'украшения',
            'телефон', 'компьютер', 'планшет', 'наушники', 'зарядка',
            'автомобиль', 'машина', 'мотоцикл', 'велосипед',
            'дом', 'квартира', 'мебель', 'стол', 'стул', 'кровать',
            'холодильник', 'плита', 'микроволновка', 'стиральная',
            'пылесос', 'утюг', 'фен', 'бритва', 'зубная', 'щетка',
            
            # English generic terms
            'cream', 'soap', 'shampoo', 'paste', 'powder', 'product', 'drink',
            'juice', 'water', 'tea', 'coffee', 'beer', 'wine', 'vodka', 'milk',
            'oil', 'sugar', 'salt', 'flour', 'rice', 'bread', 'cookies',
            'chocolate', 'cake', 'meat', 'fish', 'chicken', 'beef', 'cheese',
            'yogurt', 'butter', 'vegetables', 'fruits', 'nuts', 'seeds',
            'clothes', 'shoes', 'bag', 'watch', 'glasses', 'jewelry',
            'phone', 'computer', 'tablet', 'headphones', 'charger',
            'car', 'motorcycle', 'bicycle', 'house', 'apartment', 'furniture',
            'table', 'chair', 'bed', 'refrigerator', 'stove', 'microwave',
            'washing', 'vacuum', 'iron', 'hair', 'razor', 'toothbrush',
            'bottle', 'can', 'box', 'package', 'container', 'bag', 'pack',
            'organic', 'natural', 'fresh', 'frozen', 'dried', 'liquid',
            'solid', 'powder', 'gel', 'cream', 'lotion', 'spray',
            'premium', 'deluxe', 'standard', 'classic', 'original', 'new',
            'improved', 'advanced', 'professional', 'commercial', 'industrial',
            'domestic', 'imported', 'local', 'foreign', 'international',
            'brand', 'product', 'item', 'goods', 'merchandise', 'commodity',
            'material', 'substance', 'ingredient', 'component', 'element',
            'body', 'face', 'skin', 'hair', 'nail', 'eye', 'lip', 'hand',
            'foot', 'leg', 'arm', 'head', 'neck', 'back', 'chest'
        }

    def extract_brand_with_ai(self, description: str) -> Optional[str]:
        """Extract brand using high-quality AI prompting"""
        if not description or pd.isna(description):
            return None
            
        # Check cache first
        cache_key = str(description).strip()
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Rate limiting for quality
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        
        # High-quality prompt with examples and strict rules
        prompt = f"""You are a brand identification expert. Extract the BRAND NAME from this product description and return it in ENGLISH only.

STRICT RULES:
1. Return ONLY the actual brand name (company/manufacturer name)
2. Convert Cyrillic/Russian brand names to English
3. Do NOT return generic product terms like "cream", "soap", "shampoo", "hair", "body"
4. Do NOT return descriptive words like "organic", "natural", "premium"
5. Do NOT return packaging terms like "bottle", "can", "box"
6. If no clear brand exists, return "NONE"
7. Use the most common English spelling for international brands

EXAMPLES:
- "Лейз чипсы картофельные 150г" → "Lays"
- "Крем для лица увлажняющий 50мл" → "NONE" (no brand mentioned)
- "Шампунь Head & Shoulders против перхоти" → "Head & Shoulders"
- "Водка Русский Стандарт премиум" → "Russian Standard"
- "Мыло туалетное Dove красота и уход" → "Dove"
- "Стиральный порошок Persil Color" → "Persil"
- "Органический крем для рук" → "NONE" (no brand mentioned)

Product description: "{description}"

Brand name in English (or NONE if no brand):"""

        try:
            payload = {
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 30,
                "temperature": 0.0,  # Zero temperature for consistency
                "stream": False
            }
            
            response = requests.post(
                self.base_url,
                headers=self.headers,
                json=payload,
                timeout=20
            )
            
            self.last_request_time = time.time()
            
            if response.status_code == 200:
                result = response.json()
                brand = result['choices'][0]['message']['content'].strip()
                
                # High-quality cleaning
                brand = self.clean_brand_response(brand)
                
                # Apply translations if needed
                brand = self.translate_to_english(brand)
                
                # Final validation
                brand = self.validate_brand_quality(brand)
                
                # Cache the result
                self.cache[cache_key] = brand
                return brand
            else:
                print(f"API Error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            print(f"Error calling API: {e}")
            return None

    def clean_brand_response(self, brand: str) -> Optional[str]:
        """High-quality brand response cleaning"""
        if not brand:
            return None
            
        # Remove formatting
        brand = brand.replace('**', '').replace('*', '').replace('"', '').replace("'", "")
        
        # Remove common AI response prefixes
        prefixes = [
            'Brand name in English (or NONE if no brand):',
            'Brand name in English:',
            'The brand name is:',
            'Brand name:',
            'Brand:',
            'English brand name:',
            'The brand is:',
            'Answer:'
        ]
        
        for prefix in prefixes:
            if brand.startswith(prefix):
                brand = brand[len(prefix):].strip()
                break
        
        # Clean whitespace and newlines
        brand = ' '.join(brand.split())
        
        # Remove trailing punctuation
        brand = brand.rstrip('.,!?:')
        
        return brand if brand else None

    def translate_to_english(self, brand: str) -> Optional[str]:
        """Translate Cyrillic brand names to English"""
        if not brand:
            return None
            
        # Check direct translations
        brand_lower = brand.lower()
        if brand_lower in self.brand_translations:
            return self.brand_translations[brand_lower]
        
        # Check partial matches
        for cyrillic, english in self.brand_translations.items():
            if cyrillic in brand_lower or brand_lower in cyrillic:
                return english
        
        return brand

    def validate_brand_quality(self, brand: str) -> Optional[str]:
        """Validate that the extracted text is actually a brand name"""
        if not brand:
            return None
            
        brand_lower = brand.lower().strip()
        
        # Check for "NONE" responses
        if brand_lower in ['none', 'no brand', 'unknown', 'n/a', 'not found', 'no brand found']:
            return None
        
        # Check if it's a generic term
        if brand_lower in self.non_brand_terms:
            return None
        
        # Check for partial matches with generic terms
        for generic_term in self.non_brand_terms:
            if brand_lower == generic_term or (len(generic_term) > 3 and generic_term in brand_lower):
                return None
        
        # Length validation
        if len(brand) < 2 or len(brand) > 50:
            return None
        
        # Check if it's all numbers
        if brand.isdigit():
            return None
        
        # Check if it's mostly punctuation
        if len(re.sub(r'[^\w\s]', '', brand)) < 2:
            return None
        
        return brand

    def process_sample_with_quality_focus(self, input_file: str, sample_size: int = 500, output_file: str = None):
        """Process sample data with focus on quality"""
        print(f"🎯 HIGH-QUALITY English Brand Extraction")
        print(f"📊 Processing {sample_size} random records with quality focus")
        print("=" * 60)
        
        # Load data
        df = pd.read_excel(input_file)
        print(f"Loaded {len(df)} total records")
        
        # Random sample
        if len(df) > sample_size:
            df_sample = df.sample(n=sample_size, random_state=42)
        else:
            df_sample = df.copy()
        
        print(f"Selected {len(df_sample)} records for processing")
        
        # Get unique descriptions
        unique_descriptions = df_sample['Марк'].dropna().unique()
        print(f"Unique descriptions: {len(unique_descriptions)}")
        
        # Process with AI for quality
        brand_mapping = {}
        successful_extractions = 0
        
        print("\nProcessing brands with AI for maximum quality...")
        for i, desc in enumerate(unique_descriptions):
            if i % 25 == 0:
                print(f"  Processed {i}/{len(unique_descriptions)} descriptions...")
            
            brand = self.extract_brand_with_ai(desc)
            brand_mapping[desc] = brand
            if brand:
                successful_extractions += 1
        
        # Apply mapping to sample
        df_sample['AI_Брэнд'] = df_sample['Марк'].map(brand_mapping)
        df_sample['Original_Брэнд'] = df_sample['Брэнд']
        df_sample['Брэнд'] = df_sample['AI_Брэнд'].fillna(df_sample['Original_Брэнд'])
        
        # Quality statistics
        total_with_brands = df_sample['Брэнд'].notna().sum()
        ai_extracted = df_sample['AI_Брэнд'].notna().sum()
        quality_score = ai_extracted / len(unique_descriptions) * 100
        
        print(f"\n📈 Quality Results:")
        print(f"  AI extractions: {ai_extracted}/{len(unique_descriptions)} ({quality_score:.1f}%)")
        print(f"  Total with brands: {total_with_brands}/{len(df_sample)} ({total_with_brands/len(df_sample)*100:.1f}%)")
        print(f"  Quality focus: Maximum accuracy over cost")
        
        # Show top quality brands
        print(f"\n🏆 Top Quality English Brands:")
        top_brands = df_sample[df_sample['AI_Брэнд'].notna()]['AI_Брэнд'].value_counts().head(15)
        for i, (brand, count) in enumerate(top_brands.items(), 1):
            print(f"  {i:2d}. {brand}: {count} products")
        
        # Quality validation
        print(f"\n✅ Quality Validation:")
        ai_brands = df_sample[df_sample['AI_Брэнд'].notna()]['AI_Брэнд'].unique()
        cyrillic_count = sum(1 for brand in ai_brands if any(ord(char) > 127 for char in brand))
        generic_count = sum(1 for brand in ai_brands if brand.lower() in self.non_brand_terms)
        
        print(f"  English brands: {len(ai_brands) - cyrillic_count}/{len(ai_brands)} ({(len(ai_brands) - cyrillic_count)/len(ai_brands)*100:.1f}%)")
        print(f"  Non-generic terms: {len(ai_brands) - generic_count}/{len(ai_brands)} ({(len(ai_brands) - generic_count)/len(ai_brands)*100:.1f}%)")
        
        # Save results
        if output_file is None:
            output_file = f"quality_english_brands_{sample_size}.xlsx"
        
        df_sample.to_excel(output_file, index=False)
        print(f"\n💾 High-quality results saved to: {output_file}")
        
        # Estimated cost
        estimated_cost = len(unique_descriptions) * 0.003  # Higher cost for quality
        print(f"💰 Estimated cost: ${estimated_cost:.2f}")
        
        return df_sample

def main():
    """Main function for quality-focused extraction"""
    API_KEY = "sk-b1ff89e6b1594aecaf98159bb1033736"
    INPUT_FILE = "processed_import_data.xlsx"
    
    extractor = QualityBrandExtractor(API_KEY)
    
    print("🎯 HIGH-QUALITY English Brand Extraction")
    print("=" * 60)
    print("🔍 Focus: Maximum accuracy and quality")
    print("📝 Features:")
    print("  ✓ Comprehensive generic term filtering")
    print("  ✓ Advanced Cyrillic→English translation")
    print("  ✓ Strict brand validation")
    print("  ✓ Zero temperature for consistency")
    print("  ✓ Detailed quality examples in prompts")
    print()
    
    # Process 500 records with quality focus
    result_df = extractor.process_sample_with_quality_focus(
        INPUT_FILE, 
        sample_size=500, 
        output_file="quality_english_brands_500.xlsx"
    )
    
    print(f"\n✅ Quality extraction complete!")
    print(f"📊 Check 'quality_english_brands_500.xlsx' for high-quality results")

if __name__ == "__main__":
    main()
