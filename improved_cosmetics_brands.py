#!/usr/bin/env python3
"""
Improved cosmetics brand identification using pattern matching and AI
Uses ALL available data columns for better brand recognition
"""

import pandas as pd
import requests
import time
import os
import re

class ImprovedCosmeticsBrandFiller:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://api.deepseek.com/v1/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        # Brand patterns for direct matching
        self.brand_patterns = {
            'Nivea': ['nivea', 'нивеа', 'beiersdorf'],
            'Dove': ['dove', 'дав', 'unilever'],
            'Rexona': ['rexona', 'рексона'],
            'Old Spice': ['old spice', 'олд спайс'],
            'Axe': ['axe', 'lynx', 'акс'],
            'L\'Oréal': ['loreal', 'l\'oreal', 'лореаль'],
            'P&G': ['procter', 'gamble', 'p&g'],
            'GUCCI': ['gucci', 'гуччи'],
            'Ersag': ['ersag', 'эрсаг'],
            'Eva': ['eva', 'эва'],
            'Coty': ['coty', 'коти'],
            'Gillette': ['gillette', 'жиллетт'],
            'Head & Shoulders': ['head', 'shoulders', 'хэд'],
            'Pantene': ['pantene', 'пантин'],
            'Garnier': ['garnier', 'гарньер'],
            'Maybelline': ['maybelline', 'мейбеллин'],
            'Max Factor': ['max factor', 'макс фактор'],
            'Revlon': ['revlon', 'ревлон'],
            'CoverGirl': ['covergirl', 'кавергерл'],
            'Estée Lauder': ['estee lauder', 'эсте лаудер'],
            'Clinique': ['clinique', 'клиник'],
            'MAC': ['mac cosmetics', 'мак'],
            'Urban Decay': ['urban decay', 'урбан дикей'],
            'Too Faced': ['too faced', 'ту фейсд'],
            'Benefit': ['benefit', 'бенефит'],
            'Sephora': ['sephora', 'сефора'],
            'The Body Shop': ['body shop', 'боди шоп'],
            'Lush': ['lush', 'лаш'],
            'Kiehl\'s': ['kiehls', 'кильс'],
            'Origins': ['origins', 'ориджинс'],
            'Shiseido': ['shiseido', 'шисейдо'],
            'SK-II': ['sk-ii', 'ск-2'],
            'Lancôme': ['lancome', 'ланком'],
            'Yves Saint Laurent': ['ysl', 'yves saint laurent', 'ив сен лоран'],
            'Dior': ['dior', 'диор'],
            'Chanel': ['chanel', 'шанель'],
            'Tom Ford': ['tom ford', 'том форд'],
            'Giorgio Armani': ['armani', 'армани'],
            'Versace': ['versace', 'версаче'],
            'Dolce & Gabbana': ['dolce', 'gabbana', 'дольче'],
            'Calvin Klein': ['calvin klein', 'кальвин кляйн'],
            'Hugo Boss': ['hugo boss', 'хуго босс'],
            'Burberry': ['burberry', 'барберри'],
            'Prada': ['prada', 'прада'],
            'Hermès': ['hermes', 'эрмес'],
            'Bulgari': ['bulgari', 'булгари'],
            'Tiffany & Co.': ['tiffany', 'тиффани']
        }
    
    def extract_brand_from_patterns(self, text_data):
        """Extract brand using pattern matching from all text fields"""
        
        # Combine all text data
        combined_text = ' '.join([str(field).lower() for field in text_data if pd.notna(field)])
        
        # Check each brand pattern
        for brand, patterns in self.brand_patterns.items():
            for pattern in patterns:
                if pattern.lower() in combined_text:
                    return brand
        
        return None
    
    def create_enhanced_prompt(self, product_name, purpose, mark, foreign_name, category, skin_care):
        """Create enhanced prompt with all available data"""
        
        prompt = f"""You are an expert cosmetics brand identifier. Analyze ALL the information below to identify the brand:

PRODUCT INFORMATION:
- Product Name (Mongolian): {product_name}
- Purpose/Description: {purpose}
- Mark/Model: {mark}
- Foreign Name/Company: {foreign_name}
- Category: {category}
- Skin Care Type: {skin_care}

BRAND IDENTIFICATION RULES:
1. Look for brand names in ANY of the fields above
2. Company names often contain the brand (e.g., "Ersag" company = "Ersag" brand)
3. Foreign names may contain brand clues
4. Mark/Model fields often have brand information
5. Return ONLY the brand name, nothing else
6. If multiple brands are mentioned, return the main/primary brand
7. For unclear cases, return "Unknown"

COMMON COSMETICS BRANDS TO LOOK FOR:
- Deodorants: Nivea, Dove, Rexona, Old Spice, Axe, Gillette
- Skincare: L'Oréal, Olay, Neutrogena, Clinique, Estée Lauder
- Fragrances: GUCCI, Dior, Chanel, Calvin Klein, Hugo Boss
- Turkish brands: Ersag
- Russian brands: Eva

EXAMPLES:
- If foreign name contains "Ersag" → return "Ersag"
- If foreign name contains "Eva" → return "Eva"  
- If mark contains "Nivea" → return "Nivea"
- If company is "Procter & Gamble" → return "P&G"

Brand name:"""
        
        return prompt
    
    def get_brand_from_api(self, prompt):
        """Get brand from API with improved prompt"""
        try:
            payload = {
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 20,
                "temperature": 0.1
            }
            
            response = requests.post(self.base_url, headers=self.headers, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                brand = result['choices'][0]['message']['content'].strip()
                # Clean the response
                brand = re.sub(r'["\']', '', brand).strip()
                
                # If response is too long, it's probably not a brand name
                if len(brand) > 25:
                    return "Unknown"
                
                return brand
            else:
                return "Unknown"
                
        except Exception as e:
            print(f"API Error: {e}")
            return "Unknown"

def improve_cosmetics_brands():
    """Improve brand identification for all cosmetics records"""
    
    print("🚀 IMPROVED COSMETICS BRAND IDENTIFICATION")
    print("=" * 60)
    
    # Load current data
    input_file = "cos_AI_with_brands_cleaned.xlsx"
    output_file = "cos_AI_brands_improved.xlsx"
    
    try:
        df = pd.read_excel(input_file)
        print(f"✅ Loaded {len(df)} records")
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return
    
    # Initialize improved brand filler
    api_key = os.getenv('DEEPSEEK_API_KEY') or 'sk-f1627c62e7ae4ba7ad28de6f67474a98'
    brand_filler = ImprovedCosmeticsBrandFiller(api_key)
    
    # Focus on Unknown and poorly identified brands
    needs_improvement = df[(df['Брэнд'] == 'Unknown') | (df['Брэнд'].str.len() > 20)].copy()
    
    print(f"🔄 Found {len(needs_improvement)} records needing improvement")
    print(f"📊 Processing with enhanced pattern matching + AI...")
    
    improved_count = 0
    pattern_matches = 0
    api_calls = 0
    
    for i, (idx, row) in enumerate(needs_improvement.iterrows()):
        product_name = str(row['Барааны нэр'])
        purpose = str(row['Зориулалт'])
        mark = str(row['Марк'])
        foreign_name = str(row['Гадаад нэр'])
        category = str(row['Ангилал'])
        skin_care = str(row['НҮҮР АРЧИЛГАА'])
        
        print(f"\n{i+1:3d}/{len(needs_improvement)}: {product_name[:30]}...")
        
        # First try pattern matching
        text_fields = [product_name, purpose, mark, foreign_name, category, skin_care]
        pattern_brand = brand_filler.extract_brand_from_patterns(text_fields)
        
        if pattern_brand:
            final_brand = pattern_brand
            pattern_matches += 1
            print(f"      → {final_brand} (pattern match)")
        else:
            # Use enhanced AI prompt
            prompt = brand_filler.create_enhanced_prompt(
                product_name, purpose, mark, foreign_name, category, skin_care
            )
            final_brand = brand_filler.get_brand_from_api(prompt)
            api_calls += 1
            print(f"      → {final_brand} (AI prediction)")
            
            # Small delay for API calls
            time.sleep(1.0)
        
        # Update the dataframe
        df.loc[idx, 'Брэнд'] = final_brand
        improved_count += 1
        
        # Progress update
        if (i + 1) % 10 == 0:
            print(f"    Progress: {i+1}/{len(needs_improvement)} - Pattern: {pattern_matches}, API: {api_calls}")
    
    # Save improved results
    print(f"\n💾 Saving improved results...")
    df.to_excel(output_file, index=False)
    
    # Show final statistics
    print(f"\n🎉 IMPROVEMENT COMPLETE!")
    print("=" * 50)
    print(f"📊 Records improved: {improved_count}")
    print(f"🎯 Pattern matches: {pattern_matches}")
    print(f"🤖 AI predictions: {api_calls}")
    print(f"💾 Output file: {output_file}")
    
    # Show final brand distribution
    print(f"\n📈 IMPROVED BRAND DISTRIBUTION:")
    brand_counts = df['Брэнд'].value_counts()
    unknown_count = brand_counts.get('Unknown', 0)
    
    print(f"Unknown brands: {unknown_count} ({unknown_count/len(df)*100:.1f}%) - Reduced from 100!")
    
    for brand, count in brand_counts.head(15).items():
        pct = (count / len(df)) * 100
        print(f"  {brand}: {count:3d} ({pct:5.1f}%)")
    
    # Show sample improvements
    print(f"\n👀 SAMPLE IMPROVEMENTS:")
    improved_records = df.loc[needs_improvement.index[:5]]
    for i, (_, row) in enumerate(improved_records.iterrows(), 1):
        product = str(row['Барааны нэр'])[:25] + "..." if len(str(row['Барааны нэр'])) > 25 else str(row['Барааны нэр'])
        foreign = str(row['Гадаад нэр'])[:25] + "..." if len(str(row['Гадаад нэр'])) > 25 else str(row['Гадаад нэр'])
        print(f"  {i}. {product:<28} | {foreign:<28} → {row['Брэнд']}")

if __name__ == "__main__":
    improve_cosmetics_brands()
