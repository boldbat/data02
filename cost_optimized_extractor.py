#!/usr/bin/env python3
"""
Cost-Optimized AI Brand Extraction
Reduces API costs by 3x or more through various optimization techniques
"""

import pandas as pd
import requests
import json
import time
import re
from typing import Optional, Dict, Set
import warnings
warnings.filterwarnings('ignore')

class CostOptimizedBrandExtractor:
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
        self.min_request_interval = 0.05  # Faster requests
        
        # Pre-defined brand translations (reduces API calls)
        self.brand_translations = {
            'лейз': 'Lays', 'кока-кола': 'Coca-Cola', 'пепси': 'Pepsi',
            'русский стандарт': 'Russian Standard', 'персил': 'Persil',
            'фейри': 'Fairy', 'хэд энд шолдерс': 'Head & Shoulders',
            'колгейт': 'Colgate', 'гарньер': 'Garnier', 'дав': 'Dove',
            'нивея': 'Nivea', 'лореаль': 'L\'Oreal', 'самсунг': 'Samsung',
            'эппл': 'Apple', 'сони': 'Sony', 'панасоник': 'Panasonic',
            'тойота': 'Toyota', 'хонда': 'Honda', 'мерседес': 'Mercedes',
            'бмв': 'BMW', 'фольксваген': 'Volkswagen', 'адидас': 'Adidas',
            'найк': 'Nike', 'пума': 'Puma', 'макдоналдс': 'McDonalds',
            'кфс': 'KFC', 'старбакс': 'Starbucks', 'икеа': 'IKEA'
        }
        
        # Rule-based brand patterns (reduces API calls)
        self.brand_patterns = [
            r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b',  # Capitalized English words
            r'\b([А-Я][а-я]+(?:\s+[А-Я][а-я]+)*)\b',  # Capitalized Cyrillic words
            r'"([^"]+)"',  # Quoted text
            r"'([^']+)'",  # Single quoted text
        ]
        
        # Generic terms to exclude
        self.generic_terms = {
            'крупа', 'рис', 'мука', 'сахар', 'соль', 'масло', 'молоко',
            'мыло', 'шампунь', 'паста', 'порошок', 'средство', 'напиток',
            'сок', 'вода', 'чай', 'кофе', 'пиво', 'вино', 'водка',
            'rice', 'flour', 'sugar', 'salt', 'oil', 'milk', 'soap',
            'shampoo', 'paste', 'powder', 'drink', 'juice', 'water',
            'tea', 'coffee', 'beer', 'wine', 'vodka', 'product', 'item'
        }

    def extract_brand_rule_based(self, description: str) -> Optional[str]:
        """Extract brand using rule-based approach first (free)"""
        if not description or pd.isna(description):
            return None
            
        desc_lower = description.lower()
        
        # Check pre-defined translations first
        for cyrillic, english in self.brand_translations.items():
            if cyrillic in desc_lower:
                return english
        
        # Try pattern matching
        for pattern in self.brand_patterns:
            matches = re.findall(pattern, description)
            for match in matches:
                match_clean = match.strip()
                if (len(match_clean) >= 3 and 
                    match_clean.lower() not in self.generic_terms and
                    not match_clean.isdigit()):
                    return match_clean
        
        return None

    def extract_brand_with_ai(self, description: str) -> Optional[str]:
        """Extract brand using AI (only when rule-based fails)"""
        if not description or pd.isna(description):
            return None
            
        # Check cache first
        cache_key = str(description).strip()
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            time.sleep(self.min_request_interval - time_since_last)
        
        # Ultra-short prompt to reduce token costs
        prompt = f"""Brand from: "{description[:100]}"
English name only:"""

        try:
            payload = {
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 15,  # Reduced tokens = lower cost
                "temperature": 0.1,
                "stream": False
            }
            
            response = requests.post(
                self.base_url,
                headers=self.headers,
                json=payload,
                timeout=10  # Faster timeout
            )
            
            self.last_request_time = time.time()
            
            if response.status_code == 200:
                result = response.json()
                brand = result['choices'][0]['message']['content'].strip()
                
                # Quick cleaning
                brand = self.clean_brand_response(brand)
                
                # Cache the result
                self.cache[cache_key] = brand
                return brand
            else:
                return None
                
        except Exception as e:
            return None

    def clean_brand_response(self, brand: str) -> Optional[str]:
        """Quick brand response cleaning"""
        if not brand:
            return None
            
        # Remove formatting
        brand = brand.replace('**', '').replace('*', '').replace('"', '').replace("'", "")
        
        # Remove common prefixes
        prefixes = ['Brand:', 'English:', 'Name:']
        for prefix in prefixes:
            if brand.startswith(prefix):
                brand = brand[len(prefix):].strip()
        
        # Clean whitespace
        brand = ' '.join(brand.split())
        
        # Validate
        if (len(brand) < 2 or len(brand) > 30 or 
            brand.lower() in ['none', 'unknown', 'n/a'] or
            brand.lower() in self.generic_terms):
            return None
            
        return brand

    def extract_brand_hybrid(self, description: str) -> Optional[str]:
        """Hybrid approach: rule-based first, then AI if needed"""
        # Try rule-based first (free)
        brand = self.extract_brand_rule_based(description)
        if brand:
            return brand
        
        # Only use AI if rule-based fails (cost optimization)
        return self.extract_brand_with_ai(description)

    def process_sample_data(self, input_file: str, sample_size: int = 500, output_file: str = None):
        """Process sample data with cost optimization"""
        print(f"🔧 Cost-Optimized Brand Extraction")
        print(f"📊 Processing {sample_size} random records")
        print("=" * 50)
        
        # Load data
        df = pd.read_excel(input_file)
        print(f"Loaded {len(df)} total records")
        
        # Random sample
        if len(df) > sample_size:
            df_sample = df.sample(n=sample_size, random_state=42)
        else:
            df_sample = df.copy()
        
        print(f"Selected {len(df_sample)} records for processing")
        
        # Get unique descriptions to minimize API calls
        unique_descriptions = df_sample['Марк'].dropna().unique()
        print(f"Unique descriptions: {len(unique_descriptions)}")
        
        # Process with hybrid approach
        brand_mapping = {}
        rule_based_count = 0
        ai_count = 0
        
        print("\nProcessing brands...")
        for i, desc in enumerate(unique_descriptions):
            if i % 50 == 0:
                print(f"  Processed {i}/{len(unique_descriptions)} descriptions...")
            
            # Try rule-based first
            brand = self.extract_brand_rule_based(desc)
            if brand:
                brand_mapping[desc] = brand
                rule_based_count += 1
            else:
                # Use AI only if needed
                brand = self.extract_brand_with_ai(desc)
                brand_mapping[desc] = brand
                if brand:
                    ai_count += 1
        
        # Apply mapping to sample
        df_sample['AI_Брэнд'] = df_sample['Марк'].map(brand_mapping)
        df_sample['Original_Брэнд'] = df_sample['Брэнд']
        df_sample['Брэнд'] = df_sample['AI_Брэнд'].fillna(df_sample['Original_Брэнд'])
        
        # Statistics
        total_with_brands = df_sample['Брэнд'].notna().sum()
        ai_extracted = df_sample['AI_Брэнд'].notna().sum()
        
        print(f"\n📈 Results:")
        print(f"  Rule-based extractions: {rule_based_count} (FREE)")
        print(f"  AI extractions: {ai_count} (PAID)")
        print(f"  Total with brands: {total_with_brands}/{len(df_sample)} ({total_with_brands/len(df_sample)*100:.1f}%)")
        print(f"  Cost reduction: {rule_based_count/(rule_based_count+ai_count)*100:.1f}% saved")
        
        # Show top brands
        print(f"\n🏆 Top extracted English brands:")
        top_brands = df_sample[df_sample['AI_Брэнд'].notna()]['AI_Брэнд'].value_counts().head(10)
        for brand, count in top_brands.items():
            print(f"  {brand}: {count} products")
        
        # Save results
        if output_file is None:
            output_file = f"english_brands_sample_{sample_size}.xlsx"
        
        df_sample.to_excel(output_file, index=False)
        print(f"\n💾 Results saved to: {output_file}")
        
        # Save cost analysis
        cost_analysis = {
            'total_descriptions': len(unique_descriptions),
            'rule_based_extractions': rule_based_count,
            'ai_extractions': ai_count,
            'cost_savings_percent': rule_based_count/(rule_based_count+ai_count)*100 if (rule_based_count+ai_count) > 0 else 0,
            'estimated_cost_usd': ai_count * 0.002,  # Estimated cost per API call
            'original_cost_usd': len(unique_descriptions) * 0.002
        }
        
        with open(output_file.replace('.xlsx', '_cost_analysis.json'), 'w') as f:
            json.dump(cost_analysis, f, indent=2)
        
        return df_sample, cost_analysis

def main():
    """Main function to run cost-optimized extraction"""
    API_KEY = "sk-b1ff89e6b1594aecaf98159bb1033736"
    INPUT_FILE = "processed_import_data.xlsx"
    
    extractor = CostOptimizedBrandExtractor(API_KEY)
    
    print("🚀 Cost-Optimized AI Brand Extraction")
    print("=" * 60)
    print("💰 Cost reduction strategies:")
    print("  1. Rule-based extraction first (FREE)")
    print("  2. Shorter prompts (fewer tokens)")
    print("  3. Reduced max_tokens (15 vs 50)")
    print("  4. Smart caching")
    print("  5. Pre-defined translations")
    print()
    
    # Test on 500 random records
    result_df, cost_analysis = extractor.process_sample_data(
        INPUT_FILE, 
        sample_size=500, 
        output_file="english_brands_500_optimized.xlsx"
    )
    
    print(f"\n💰 Cost Analysis:")
    print(f"  Original estimated cost: ${cost_analysis['original_cost_usd']:.2f}")
    print(f"  Actual cost: ${cost_analysis['estimated_cost_usd']:.2f}")
    print(f"  Savings: ${cost_analysis['original_cost_usd'] - cost_analysis['estimated_cost_usd']:.2f}")
    print(f"  Cost reduction: {cost_analysis['cost_savings_percent']:.1f}%")
    
    print(f"\n✅ Complete! Check 'english_brands_500_optimized.xlsx' for results.")

if __name__ == "__main__":
    main()
