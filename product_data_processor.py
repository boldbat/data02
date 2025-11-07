#!/usr/bin/env python3
"""
Automated Data Processing Tool for Import 202201_03.xlsx
Categorizes products and extracts brand names based on product codes
"""

import pandas as pd
import numpy as np
import re
import warnings
warnings.filterwarnings('ignore')

class ProductDataProcessor:
    def __init__(self):
        # Define product code mappings
        self.product_codes = {
            # Food Products
            '2005': 'Chips',
            '1904': 'Cereal (corn flakes)',
            '2501': 'Salt',
            '1701': 'Sugar',
            '1101': 'Flour',
            '1006': 'Rice',
            '2009': 'Juice',
            '0401': 'Milk (UHT/flavored)',
            '0402': 'Milk (UHT/flavored)',
            '0902': 'Tea',
            '0901': 'Coffee',
            
            # Consumer Goods
            '3401': 'Soap',
            '3306': 'Toothpaste',
            '3305': 'Shampoo',
            '9619': 'Sanitary pads',
            '3402': 'Laundry detergent',  # Also dishwashing liquid
            '2828': 'Bleach',
            '4818': 'Toilet paper',  # Also tissues and paper towels
            
            # Cosmetics
            '3304': 'Skincare products',  # Also makeup
            
            # Alcoholic Beverages
            '2203': 'Beer',
            '2204': 'Wine',
            '2208': 'Vodka/spirits'
        }
        
        # Brand extraction patterns (common brand indicators)
        self.brand_patterns = [
            r'\b([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*)\b',  # Capitalized words
            r'"([^"]+)"',  # Quoted text
            r"'([^']+)'",  # Single quoted text
            r'\b([А-Я][а-я]+(?:\s+[А-Я][а-я]+)*)\b',  # Cyrillic capitalized words
        ]
        
        # Common non-brand words to filter out
        self.exclude_words = {
            'the', 'and', 'or', 'with', 'without', 'from', 'to', 'in', 'on', 'at',
            'beer', 'wine', 'vodka', 'juice', 'milk', 'tea', 'coffee', 'soap', 'shampoo',
            'cans', 'bottles', 'pack', 'package', 'box', 'bag', 'kg', 'gram', 'liter',
            'frozen', 'fresh', 'dried', 'liquid', 'powder', 'organic', 'natural',
            'пиво', 'вино', 'водка', 'сок', 'молоко', 'чай', 'кофе', 'мыло', 'шампунь',
            'банки', 'бутылки', 'упаковка', 'коробка', 'пакет', 'кг', 'грамм', 'литр'
        }
    
    def load_data(self, filepath, sheet_name='2022.01-03'):
        """Load the Excel data"""
        try:
            print(f"Loading data from {filepath}...")
            df = pd.read_excel(filepath, sheet_name=sheet_name)
            print(f"Loaded {len(df)} rows and {len(df.columns)} columns")
            return df
        except Exception as e:
            print(f"Error loading data: {e}")
            return None
    
    def filter_by_product_codes(self, df):
        """Filter data to include only rows with matching product codes"""
        if 'Код4' not in df.columns:
            print("Error: 'Код4' column not found")
            return None
        
        # Convert Код4 to string and extract first 4 digits
        df['Код4_str'] = df['Код4'].astype(str).str[:4]
        
        # Filter rows that match our product codes
        matching_codes = list(self.product_codes.keys())
        filtered_df = df[df['Код4_str'].isin(matching_codes)].copy()
        
        print(f"Filtered from {len(df)} to {len(filtered_df)} rows based on product codes")
        print(f"Found products with codes: {sorted(filtered_df['Код4_str'].unique())}")
        
        return filtered_df
    
    def categorize_products(self, df):
        """Populate the Ангилал column based on product codes"""
        if 'Код4_str' not in df.columns:
            print("Error: Product codes not processed. Run filter_by_product_codes first.")
            return df
        
        # Map product codes to categories
        df['Ангилал'] = df['Код4_str'].map(self.product_codes)
        
        # Handle special cases for 3402 (detergent vs dishwashing liquid)
        mask_3402 = df['Код4_str'] == '3402'
        if mask_3402.any():
            # Check product descriptions for dishwashing indicators
            dishwashing_keywords = ['dish', 'посуда', 'мытье посуды', 'dishwashing']
            for keyword in dishwashing_keywords:
                mask_dish = df['Марк'].str.contains(keyword, case=False, na=False)
                df.loc[mask_3402 & mask_dish, 'Ангилал'] = 'Dishwashing liquid'
        
        # Handle special cases for 4818 (toilet paper vs tissues vs paper towels)
        mask_4818 = df['Код4_str'] == '4818'
        if mask_4818.any():
            tissue_keywords = ['tissue', 'салфетка', 'tissues']
            towel_keywords = ['towel', 'полотенце', 'towels']
            
            for keyword in tissue_keywords:
                mask_tissue = df['Марк'].str.contains(keyword, case=False, na=False)
                df.loc[mask_4818 & mask_tissue, 'Ангилал'] = 'Tissues'
            
            for keyword in towel_keywords:
                mask_towel = df['Марк'].str.contains(keyword, case=False, na=False)
                df.loc[mask_4818 & mask_towel, 'Ангилал'] = 'Paper towels'
        
        # Handle special cases for 3304 (skincare vs makeup)
        mask_3304 = df['Код4_str'] == '3304'
        if mask_3304.any():
            makeup_keywords = ['makeup', 'cosmetic', 'lipstick', 'foundation', 'mascara', 'косметика', 'помада']
            for keyword in makeup_keywords:
                mask_makeup = df['Марк'].str.contains(keyword, case=False, na=False)
                df.loc[mask_3304 & mask_makeup, 'Ангилал'] = 'Makeup'
        
        print(f"Categorized products:")
        category_counts = df['Ангилал'].value_counts()
        for category, count in category_counts.items():
            print(f"  {category}: {count} items")
        
        return df
    
    def extract_brand_names(self, df):
        """Extract brand names from the Марк column"""
        if 'Марк' not in df.columns:
            print("Error: 'Марк' column not found")
            return df
        
        def extract_brand(description):
            if pd.isna(description):
                return None
            
            description = str(description)
            potential_brands = []
            
            # Try different patterns
            for pattern in self.brand_patterns:
                matches = re.findall(pattern, description)
                potential_brands.extend(matches)
            
            # Filter out common non-brand words and short words
            filtered_brands = []
            for brand in potential_brands:
                brand = brand.strip()
                if (len(brand) >= 3 and 
                    brand.lower() not in self.exclude_words and
                    not brand.isdigit() and
                    not re.match(r'^[0-9\s\-\.]+$', brand)):
                    filtered_brands.append(brand)
            
            # Return the first valid brand found, or try to find the most likely one
            if filtered_brands:
                # Prefer brands that appear early in the description
                return filtered_brands[0]
            
            return None
        
        # Apply brand extraction
        df['Брэнд'] = df['Марк'].apply(extract_brand)
        
        # Show brand extraction results
        brand_counts = df['Брэнд'].value_counts().head(10)
        print(f"\nTop extracted brands:")
        for brand, count in brand_counts.items():
            print(f"  {brand}: {count} items")
        
        print(f"\nBrand extraction summary:")
        print(f"  Total products: {len(df)}")
        print(f"  Products with extracted brands: {df['Брэнд'].notna().sum()}")
        print(f"  Products without brands: {df['Брэнд'].isna().sum()}")
        
        return df
    
    def process_data(self, filepath, output_filepath=None):
        """Main processing function"""
        print("="*60)
        print("AUTOMATED PRODUCT DATA PROCESSING")
        print("="*60)
        
        # Load data
        df = self.load_data(filepath)
        if df is None:
            return None
        
        # Filter by product codes
        filtered_df = self.filter_by_product_codes(df)
        if filtered_df is None or len(filtered_df) == 0:
            print("No matching products found!")
            return None
        
        # Categorize products
        categorized_df = self.categorize_products(filtered_df)
        
        # Extract brand names
        final_df = self.extract_brand_names(categorized_df)
        
        # Save results
        if output_filepath is None:
            output_filepath = 'processed_product_data.xlsx'
        
        try:
            final_df.to_excel(output_filepath, index=False)
            print(f"\nProcessed data saved to: {output_filepath}")
        except Exception as e:
            print(f"Error saving file: {e}")
            # Try saving as CSV instead
            csv_filepath = output_filepath.replace('.xlsx', '.csv')
            final_df.to_csv(csv_filepath, index=False)
            print(f"Saved as CSV instead: {csv_filepath}")
        
        return final_df

def main():
    processor = ProductDataProcessor()
    result = processor.process_data('Import 202201_03.xlsx', 'processed_import_data.xlsx')
    
    if result is not None:
        print("\n" + "="*60)
        print("PROCESSING COMPLETED SUCCESSFULLY")
        print("="*60)
        print(f"Final dataset shape: {result.shape}")
        print(f"Columns: {list(result.columns)}")

if __name__ == "__main__":
    main()
