# W14 Category Analysis Report

**Generated:** 2025-07-10 14:17:57
**Data Source:** weekly_data/trade_data_2025_W14.csv
**Records Analyzed:** 47,655
**Date Range:** April 1-6, 2025 (Week 14)

## Overview

Since the original 'Ангилал' (Category) column was empty, we created two new category systems:
1. **HS_Category** - Based on international HS (Harmonized System) codes
2. **Mongolian_Category** - Based on Mongolian product names

## HS Code Categories

| Rank | Category | Records | Percentage |
|------|----------|---------|------------|
| 1 | Mineral Fuels, Oils | 9,271 | 19.5% |
| 2 | Vehicles | 5,045 | 10.6% |
| 3 | Machinery and Mechanical Appliances | 4,210 | 8.8% |
| 4 | Iron/Steel Articles | 3,163 | 6.6% |
| 5 | Electrical Machinery | 2,186 | 4.6% |
| 6 | Plastics | 1,657 | 3.5% |
| 7 | Rubber | 1,466 | 3.1% |
| 8 | Knitted/Crocheted Apparel | 1,409 | 3.0% |
| 9 | Essential Oils and Cosmetics | 1,278 | 2.7% |
| 10 | Woven Apparel | 1,167 | 2.4% |
| 11 | Furniture | 1,167 | 2.4% |
| 12 | Glass and Glassware | 1,029 | 2.2% |
| 13 | Optical, Measuring Instruments | 881 | 1.8% |
| 14 | Beverages, Spirits and Vinegar | 847 | 1.8% |
| 15 | Cereal/Flour/Starch Preparations | 796 | 1.7% |

## Mongolian Product Categories

| Rank | Category | Records | Percentage |
|------|----------|---------|------------|
| 1 | Бусад (Other) | 37,085 | 77.8% |
| 2 | Нүүрс (Coal) | 8,921 | 18.7% |
| 3 | Тос (Oil Products) | 696 | 1.5% |
| 4 | Зэсийн баяжмал (Copper Concentrate) | 424 | 0.9% |
| 5 | Хүдэр (Ore) | 233 | 0.5% |
| 6 | Баяжмал (Mineral Concentrate) | 158 | 0.3% |
| 7 | Мах (Meat Products) | 104 | 0.2% |
| 8 | Арьс шир (Leather/Hides) | 20 | 0.0% |
| 9 | Ноос (Wool/Cashmere) | 14 | 0.0% |

## Key Insights

- **Dominant HS Category:** Mineral Fuels, Oils (19.5% of all records)
- **Dominant Product Type:** Бусад (Other) (77.8% of all records)
- **Category Diversity:** 82 unique HS categories, 9 unique product categories

## Usage

The enhanced dataset with categories is saved as:
`weekly_data/trade_data_2025_W14_with_categories.csv`

```python
import pandas as pd
df = pd.read_csv('weekly_data/trade_data_2025_W14_with_categories.csv')
print(df['HS_Category'].value_counts())
print(df['Mongolian_Category'].value_counts())
```
