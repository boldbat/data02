#!/usr/bin/env python3
"""
Run AI brand extraction on import data
"""

from ai_brand_extractor import enhance_brand_extraction, test_api_connection

def main():
    API_KEY = "sk-b1ff89e6b1594aecaf98159bb1033736"
    INPUT_FILE = "processed_import_data.xlsx"
    
    print("🤖 AI-Enhanced Brand Extraction")
    print("=" * 50)
    
    # Test API connection
    if not test_api_connection(API_KEY):
        print("❌ API connection failed. Please check your API key.")
        return
    
    print("\nChoose an option:")
    print("1. 🧪 Test on 50 records (recommended first)")
    print("2. 📊 Process 500 records (medium test)")
    print("3. 🚀 Process full dataset (32,523 records)")
    print("4. ❌ Cancel")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        print("\n🧪 Running test on 50 records...")
        result = enhance_brand_extraction(INPUT_FILE, "ai_test_50.xlsx", API_KEY, sample_size=50)
        if result is not None:
            print("\n✅ Test completed! Check 'ai_test_50.xlsx' for results.")
            
    elif choice == "2":
        print("\n📊 Processing 500 records...")
        result = enhance_brand_extraction(INPUT_FILE, "ai_test_500.xlsx", API_KEY, sample_size=500)
        if result is not None:
            print("\n✅ Processing completed! Check 'ai_test_500.xlsx' for results.")
            
    elif choice == "3":
        print("\n⚠️  WARNING: This will process all 32,523 records!")
        print("This may take 2-3 hours and will use significant API credits.")
        confirm = input("Are you sure? Type 'YES' to continue: ").strip()
        
        if confirm == "YES":
            print("\n🚀 Processing full dataset...")
            result = enhance_brand_extraction(INPUT_FILE, "ai_enhanced_import_data.xlsx", API_KEY)
            if result is not None:
                print("\n🎉 Full processing completed! Check 'ai_enhanced_import_data.xlsx' for results.")
        else:
            print("❌ Cancelled.")
            
    elif choice == "4":
        print("❌ Cancelled.")
        
    else:
        print("❌ Invalid choice.")

if __name__ == "__main__":
    main()
