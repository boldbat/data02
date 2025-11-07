#!/usr/bin/env python3
"""
Setup and check script for brand filling automation
"""

import pandas as pd
import os
import requests

def check_sample_file():
    """Check the sample file and brand column status"""
    
    print("📊 CHECKING SAMPLE FILE STATUS")
    print("=" * 50)
    
    file_path = "/Users/paami/Documents/github/sharewallet/W14_random_sample_500_rows.csv"
    
    if not os.path.exists(file_path):
        print(f"❌ Sample file not found: {file_path}")
        return False
    
    try:
        df = pd.read_csv(file_path)
        print(f"✅ File loaded successfully")
        print(f"📊 Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
        
        # Check brand column
        brand_col = 'Брэнд'
        if brand_col not in df.columns:
            print(f"❌ Brand column '{brand_col}' not found")
            print(f"Available columns: {list(df.columns)}")
            return False
        
        print(f"✅ Brand column found: '{brand_col}'")
        
        # Analyze brand column
        total_records = len(df)
        null_brands = df[brand_col].isnull().sum()
        empty_brands = (df[brand_col] == '').sum()
        missing_brands = null_brands + empty_brands
        filled_brands = total_records - missing_brands
        
        print(f"\n📈 BRAND COLUMN ANALYSIS:")
        print(f"Total records: {total_records:,}")
        print(f"Missing/empty brands: {missing_brands:,} ({(missing_brands/total_records)*100:.1f}%)")
        print(f"Filled brands: {filled_brands:,} ({(filled_brands/total_records)*100:.1f}%)")
        
        if filled_brands > 0:
            print(f"\n🏷️  EXISTING BRANDS (top 10):")
            existing_brands = df[df[brand_col].notna() & (df[brand_col] != '')][brand_col].value_counts().head(10)
            for i, (brand, count) in enumerate(existing_brands.items(), 1):
                print(f"  {i:2d}. {brand}: {count} records")
        
        # Show sample products that need brands
        if missing_brands > 0:
            print(f"\n📝 SAMPLE PRODUCTS NEEDING BRANDS:")
            needs_brands = df[df[brand_col].isnull() | (df[brand_col] == '')]['Барааны нэр'].head(5)
            for i, product in enumerate(needs_brands, 1):
                product_name = str(product)[:60] + "..." if len(str(product)) > 60 else str(product)
                print(f"  {i}. {product_name}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        return False

def check_api_setup():
    """Check DeepSeek API setup"""
    
    print(f"\n🤖 CHECKING DEEPSEEK API SETUP")
    print("=" * 50)
    
    # Check environment variable
    api_key = os.getenv('DEEPSEEK_API_KEY')
    
    if not api_key:
        print(f"❌ DEEPSEEK_API_KEY environment variable not set")
        print(f"\n📋 TO SET UP API KEY:")
        print(f"1. Get your API key from: https://platform.deepseek.com/")
        print(f"2. Set environment variable:")
        print(f"   export DEEPSEEK_API_KEY='your-api-key-here'")
        print(f"3. Or add to your ~/.bashrc or ~/.zshrc file")
        return False
    
    print(f"✅ API key found in environment")
    print(f"🔑 Key: {api_key[:8]}...{api_key[-4:]} (masked)")
    
    # Test API connection
    print(f"\n🔗 Testing API connection...")
    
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
                    "content": "Hello, this is a test. Please respond with just 'OK'."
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
            print(f"✅ API connection successful!")
            print(f"📝 Test response: '{test_response}'")
            return True
        else:
            print(f"❌ API connection failed: {response.status_code}")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

def estimate_costs():
    """Estimate API costs for brand filling"""
    
    print(f"\n💰 COST ESTIMATION")
    print("=" * 50)
    
    file_path = "/Users/paami/Documents/github/sharewallet/W14_random_sample_500_rows.csv"
    
    try:
        df = pd.read_csv(file_path)
        brand_col = 'Брэнд'
        
        if brand_col in df.columns:
            missing_brands = df[brand_col].isnull().sum() + (df[brand_col] == '').sum()
            
            # DeepSeek pricing estimates (approximate)
            tokens_per_request = 150  # Estimated average
            cost_per_1k_tokens = 0.0014  # USD (approximate)
            
            total_tokens = missing_brands * tokens_per_request
            estimated_cost = (total_tokens / 1000) * cost_per_1k_tokens
            
            print(f"📊 Records needing brands: {missing_brands:,}")
            print(f"🔢 Estimated tokens: {total_tokens:,}")
            print(f"💵 Estimated cost: ${estimated_cost:.4f} USD")
            print(f"⏱️  Estimated time: {missing_brands * 2 / 60:.1f} minutes (with 2s delays)")
            
            print(f"\n⚠️  IMPORTANT NOTES:")
            print(f"• Costs are estimates and may vary")
            print(f"• Processing includes delays to respect rate limits")
            print(f"• You can stop the process at any time")
            print(f"• Results will be saved incrementally")
        
    except Exception as e:
        print(f"❌ Could not estimate costs: {e}")

def show_usage_instructions():
    """Show how to use the brand filling script"""
    
    print(f"\n📋 USAGE INSTRUCTIONS")
    print("=" * 50)
    
    print(f"1. 🔑 SET UP API KEY:")
    print(f"   export DEEPSEEK_API_KEY='your-api-key'")
    print(f"")
    print(f"2. 🚀 RUN BRAND FILLING:")
    print(f"   python3 fill_brand_with_deepseek.py")
    print(f"")
    print(f"3. 📊 CHECK RESULTS:")
    print(f"   The script will create 'W14_sample_with_brands_filled.csv'")
    print(f"")
    print(f"4. 🔍 VERIFY OUTPUT:")
    print(f"   import pandas as pd")
    print(f"   df = pd.read_csv('W14_sample_with_brands_filled.csv')")
    print(f"   print(df['Брэнд'].value_counts())")
    print(f"")
    print(f"⚠️  SAFETY FEATURES:")
    print(f"• Confirmation prompt before starting")
    print(f"• Rate limiting (2 second delays)")
    print(f"• Error handling and retries")
    print(f"• Progress tracking")

def main():
    """Main setup and check function"""
    
    print("🔧 DEEPSEEK BRAND FILLING SETUP & CHECK")
    print("=" * 60)
    
    # Check sample file
    file_ok = check_sample_file()
    
    if not file_ok:
        print(f"\n❌ Cannot proceed without valid sample file")
        return
    
    # Check API setup
    api_ok = check_api_setup()
    
    # Estimate costs
    estimate_costs()
    
    # Show usage instructions
    show_usage_instructions()
    
    # Final status
    print(f"\n🎯 SETUP STATUS:")
    print(f"Sample file: {'✅ Ready' if file_ok else '❌ Not ready'}")
    print(f"API setup: {'✅ Ready' if api_ok else '❌ Not ready'}")
    
    if file_ok and api_ok:
        print(f"\n🚀 You're ready to run: python3 fill_brand_with_deepseek.py")
    else:
        print(f"\n⚠️  Please fix the issues above before proceeding")

if __name__ == "__main__":
    main()
