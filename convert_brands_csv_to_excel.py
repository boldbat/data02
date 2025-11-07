#!/usr/bin/env python3
"""
Convert the CSV file with filled brands to Excel format
"""

import pandas as pd
import os
from datetime import datetime

def convert_csv_to_excel():
    """Convert CSV file to Excel format"""
    
    print("🔄 CSV TO EXCEL CONVERTER")
    print("=" * 50)
    
    # Input and output files
    csv_file = "cos_AI_brands_filled.csv"
    excel_file = "cos_AI_brands_filled.xlsx"
    
    # Check if CSV file exists
    if not os.path.exists(csv_file):
        print(f"❌ CSV file not found: {csv_file}")
        
        # Try alternative locations
        temp_file = r"C:\Users\User\AppData\Local\Temp\cos_AI_brands_filled.csv"
        if os.path.exists(temp_file):
            print(f"✅ Found CSV file in temp directory: {temp_file}")
            csv_file = temp_file
        else:
            print(f"❌ CSV file not found in temp directory either")
            return
    
    try:
        # Read CSV file
        print(f"📖 Reading CSV file: {csv_file}")
        df = pd.read_csv(csv_file, encoding='utf-8')
        
        print(f"✅ Successfully loaded CSV with {len(df)} rows and {len(df.columns)} columns")
        print(f"Columns: {list(df.columns)}")
        
        # Show sample data
        print(f"\n👀 Sample data:")
        print(df.head(3).to_string())
        
        # Check brand column
        brand_col = 'Брэнд'
        if brand_col in df.columns:
            filled_brands = df[brand_col].notna().sum()
            total_brands = len(df)
            print(f"\n📊 Brand filling status:")
            print(f"  Total records: {total_brands}")
            print(f"  Filled brands: {filled_brands}")
            print(f"  Fill rate: {(filled_brands/total_brands)*100:.1f}%")
            
            # Show brand distribution
            if filled_brands > 0:
                print(f"\n📈 Top brands:")
                brand_counts = df[brand_col].value_counts().head(10)
                for brand, count in brand_counts.items():
                    print(f"  {brand}: {count} records")
        
        # Convert to Excel
        print(f"\n💾 Converting to Excel: {excel_file}")
        
        # Use ExcelWriter for better control
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Cosmetic_Products', index=False)
            
            # Get the workbook and worksheet
            workbook = writer.book
            worksheet = writer.sheets['Cosmetic_Products']
            
            # Auto-adjust column widths
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                
                # Set column width (with some padding)
                adjusted_width = min(max_length + 2, 50)  # Max width of 50
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        print(f"✅ Successfully converted to Excel: {excel_file}")
        
        # Verify the Excel file
        print(f"\n🔍 Verifying Excel file...")
        df_excel = pd.read_excel(excel_file, engine='openpyxl')
        print(f"✅ Excel file verified: {len(df_excel)} rows, {len(df_excel.columns)} columns")
        
        # Show file sizes
        csv_size = os.path.getsize(csv_file) / 1024  # KB
        excel_size = os.path.getsize(excel_file) / 1024  # KB
        
        print(f"\n📁 File sizes:")
        print(f"  CSV: {csv_size:.1f} KB")
        print(f"  Excel: {excel_size:.1f} KB")
        
        print(f"\n🎉 CONVERSION COMPLETE!")
        print(f"📊 Input: {csv_file}")
        print(f"📊 Output: {excel_file}")
        
    except Exception as e:
        print(f"❌ Error during conversion: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    convert_csv_to_excel()
