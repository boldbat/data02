import pandas as pd

# Load the 2023 data
df = pd.read_excel('2023.xlsx')

print(f"📊 2023.XLSX ӨГӨГДЛИЙН ШИНЖИЛГЭЭ")
print(f"=" * 60)
print(f"\n📈 НИЙТ МЭДЭЭЛЭЛ:")
print(f"  Нийт мөр: {len(df):,}")
print(f"  Нийт багана: {len(df.columns)}")

# Find brand column
brand_col = None
for col in df.columns:
    col_str = str(col).lower()
    if 'brand' in col_str or 'брэнд' in col_str:
        brand_col = col
        break

if brand_col:
    print(f"\n🏷️  БРЭНД БАГАНЫ МЭДЭЭЛЭЛ:")
    print(f"  Багана: '{brand_col}'")
    
    brand_data = df[brand_col]
    
    # Count different types of values
    total = len(brand_data)
    filled = brand_data.count()
    na_values = brand_data.isna().sum()
    empty_values = (brand_data.astype(str) == '').sum()
    nan_text = (brand_data.astype(str) == 'nan').sum()
    
    needs_filling = brand_data.isna() | (brand_data.astype(str) == '') | (brand_data.astype(str) == 'nan')
    needs_count = needs_filling.sum()
    
    print(f"  Нийт бичлэг: {total:,}")
    print(f"  Брэндтэй: {filled:,}")
    print(f"  NaN утга: {na_values:,}")
    print(f"  Хоосон утга: {empty_values:,}")
    print(f"  'nan' текст: {nan_text:,}")
    print(f"  БӨГЛӨХ ШААРДЛАГАТАЙ: {needs_count:,}")
    
    # Calculate cost
    print(f"\n💰 DEEPSEEK API ӨРТӨГ ТООЦОО:")
    
    # Cost per record (based on previous tests)
    cost_per_500 = 0.11  # $0.11 for 500 records
    cost_per_record = cost_per_500 / 500
    
    total_cost = needs_count * cost_per_record
    
    print(f"  Бөглөх бичлэг: {needs_count:,}")
    print(f"  Нэг бичлэгийн өртөг: ${cost_per_record:.6f}")
    print(f"  НИЙТ ӨРТӨГ: ${total_cost:.2f} USD")
    
    # Time estimate
    records_per_minute = 500 / 17  # 500 records in 17 minutes
    total_minutes = needs_count / records_per_minute
    total_hours = total_minutes / 60
    
    print(f"\n⏱️  ЦАГ ХУГАЦААНЫ ТООЦОО:")
    print(f"  Минутанд: ~{records_per_minute:.1f} бичлэг")
    print(f"  Нийт минут: ~{total_minutes:.1f} минут")
    print(f"  Нийт цаг: ~{total_hours:.1f} цаг")
    
    if total_hours < 1:
        print(f"  ХУГАЦАА: ~{total_minutes:.0f} минут")
    elif total_hours < 24:
        print(f"  ХУГАЦАА: ~{total_hours:.1f} цаг")
    else:
        days = total_hours / 24
        print(f"  ХУГАЦАА: ~{days:.1f} өдөр")
    
    # Show sample of data that needs filling
    print(f"\n📋 ЖИШЭЭ ӨГӨГДӨЛ (Брэнд хоосон):")
    sample_needs_filling = df[needs_filling].head(5)
    
    # Find product name column
    product_col = None
    for col in df.columns:
        col_str = str(col).lower()
        if 'барааны нэр' in col_str or 'product' in col_str:
            product_col = col
            break
    
    if product_col:
        for idx, row in sample_needs_filling.iterrows():
            product = str(row[product_col])[:60]
            brand = str(row[brand_col])
            print(f"  {idx+1}. {product}... → Брэнд: '{brand}'")
    
else:
    print(f"\n❌ 'Brand' эсвэл 'Брэнд' багана олдсонгүй!")
    print(f"\nБаганууд:")
    for i, col in enumerate(df.columns, 1):
        print(f"  {i}. {col}")

print(f"\n" + "=" * 60)

