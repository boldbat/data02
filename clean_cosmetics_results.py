#!/usr/bin/env python3
"""
Clean up the cosmetics brand results by fixing overly long API responses
"""

import pandas as pd
import re

def clean_brand_responses():
    """Clean up brand responses that are too long"""
    
    print("🧹 CLEANING COSMETICS BRAND RESULTS")
    print("=" * 50)
    
    # Load the results
    input_file = "cos_AI_with_brands_filled.xlsx"
    output_file = "cos_AI_with_brands_cleaned.xlsx"
    
    try:
        df = pd.read_excel(input_file)
        print(f"✅ Loaded {len(df)} records")
    except Exception as e:
        print(f"❌ Error loading file: {e}")
        return
    
    brand_col = 'Брэнд'
    
    # Clean up brand responses
    print(f"\n🔧 Cleaning brand responses...")
    
    cleaned_count = 0
    
    for i in range(len(df)):
        brand = str(df.iloc[i, df.columns.get_loc(brand_col)])
        
        # If brand response is too long, try to extract the actual brand
        if len(brand) > 20:
            cleaned_count += 1
            
            # Look for common brand patterns in the response
            if "Procter & Gamble" in brand or "P&G" in brand:
                # P&G owns Old Spice, Head & Shoulders, etc.
                if "Old Spice" in brand:
                    new_brand = "Old Spice"
                elif "Head & Shoulders" in brand:
                    new_brand = "Head & Shoulders"
                elif "Pantene" in brand:
                    new_brand = "Pantene"
                else:
                    new_brand = "P&G"
            elif "Coty" in brand:
                new_brand = "Coty"
            elif "Beiersdorf" in brand or "Nivea" in brand:
                new_brand = "Nivea"
            elif "Unilever" in brand:
                if "Dove" in brand:
                    new_brand = "Dove"
                elif "Rexona" in brand:
                    new_brand = "Rexona"
                elif "Axe" in brand:
                    new_brand = "Axe"
                else:
                    new_brand = "Unilever"
            elif "GUCCI" in brand:
                new_brand = "GUCCI"
            elif "L'Oréal" in brand or "Loreal" in brand:
                new_brand = "L'Oréal"
            else:
                new_brand = "Unknown"
            
            df.iloc[i, df.columns.get_loc(brand_col)] = new_brand
            
            print(f"  Cleaned: '{brand[:30]}...' → '{new_brand}'")
    
    print(f"\n📊 Cleaned {cleaned_count} overly long responses")
    
    # Save cleaned results
    df.to_excel(output_file, index=False)
    
    # Show final brand distribution
    print(f"\n📈 FINAL BRAND DISTRIBUTION:")
    brand_counts = df[brand_col].value_counts()
    
    for brand, count in brand_counts.items():
        pct = (count / len(df)) * 100
        print(f"  {brand}: {count:3d} ({pct:5.1f}%)")
    
    print(f"\n💾 Cleaned results saved to: {output_file}")
    
    # Show sample results
    print(f"\n👀 SAMPLE CLEANED RESULTS:")
    sample = df[['Барааны нэр', 'Гадаад нэр', 'Брэнд']].head(10)
    for i, (_, row) in enumerate(sample.iterrows(), 1):
        product = str(row['Барааны нэр'])[:20] + "..." if len(str(row['Барааны нэр'])) > 20 else str(row['Барааны нэр'])
        foreign = str(row['Гадаад нэр'])[:25] + "..." if len(str(row['Гадаад нэр'])) > 25 else str(row['Гадаад нэр'])
        print(f"  {i:2d}. {product:<23} | {foreign:<28} → {row['Брэнд']}")

if __name__ == "__main__":
    clean_brand_responses()
