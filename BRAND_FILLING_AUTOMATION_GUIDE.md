# 🤖 DEEPSEEK API BRAND FILLING AUTOMATION

**Target File:** `/Users/paami/Documents/github/sharewallet/W14_random_sample_500_rows.csv`  
**Goal:** Fill the empty "Брэнд" (Brand) column using AI automation  
**Records to Process:** 500 (all currently empty)  

---

## 🎯 OVERVIEW

This automation uses the DeepSeek API to intelligently predict brand names based on product information. The system analyzes product names, codes, descriptions, and manufacturer data to suggest appropriate brand names.

### **Current Status:**
- ✅ **Sample File:** Ready (500 records, 85 columns)
- ✅ **Brand Column:** Found but 100% empty (500 missing brands)
- ⚠️ **API Setup:** Needs DeepSeek API key
- 💰 **Estimated Cost:** ~$0.11 USD
- ⏱️ **Estimated Time:** ~17 minutes

---

## 📋 STEP-BY-STEP SETUP

### **Step 1: Get DeepSeek API Key**
1. Visit: https://platform.deepseek.com/
2. Sign up/login to your account
3. Navigate to API section
4. Generate a new API key
5. Copy the key (starts with `sk-...`)

### **Step 2: Test the Setup**
```bash
# Run the test script first
python3 test_brand_filling.py
```
This will:
- Test your API key
- Process 5 sample records
- Show you example results
- Confirm if you want to proceed

### **Step 3: Set Environment Variable**
```bash
# Set your API key
export DEEPSEEK_API_KEY='your-api-key-here'

# Verify it's set
echo $DEEPSEEK_API_KEY
```

### **Step 4: Run Full Automation**
```bash
# Run the complete brand filling
python3 fill_brand_with_deepseek.py
```

---

## 🔧 SCRIPTS PROVIDED

### **1. `setup_brand_filling.py`**
- **Purpose:** Check file status and API setup
- **Usage:** `python3 setup_brand_filling.py`
- **Features:**
  - Analyzes current brand column status
  - Checks API connectivity
  - Estimates costs and processing time
  - Shows usage instructions

### **2. `test_brand_filling.py`**
- **Purpose:** Test API with a few records first
- **Usage:** `python3 test_brand_filling.py`
- **Features:**
  - Interactive API key testing
  - Processes 5 sample records
  - Shows prediction quality
  - Confirms before full processing

### **3. `fill_brand_with_deepseek.py`**
- **Purpose:** Main automation script
- **Usage:** `python3 fill_brand_with_deepseek.py`
- **Features:**
  - Processes all 500 records
  - Rate limiting (2-second delays)
  - Error handling and retries
  - Progress tracking
  - Saves results to new file

---

## 🧠 AI PREDICTION LOGIC

### **Input Data Used:**
1. **Product Name** (`Барааны нэр`) - Primary source
2. **Product Code** (`Барааны код`) - Supporting info
3. **Description** (`Зориулалт`) - Additional context
4. **Manufacturer** (`Үйлдвэрлэсэн компани`) - Brand hints

### **Prediction Rules:**
- Returns only the brand name (no extra text)
- Uses "Unknown" for unclear cases
- Uses "Generic" for commodity products
- Focuses on well-known international brands
- Considers product category context

### **Example Predictions:**
```
Input: "Toyota Prius Alpha"
Output: "Toyota"

Input: "Нүүрс, коксжих, боловсруулаагүй"
Output: "Generic"

Input: "Manitou уул уурхайн сэрээт ачигч"
Output: "Manitou"

Input: "iPhone 15 Pro Max"
Output: "Apple"
```

---

## 💰 COST & PERFORMANCE

### **Cost Breakdown:**
- **Records:** 500
- **Estimated Tokens:** 75,000 total
- **Rate:** ~$0.0014 per 1K tokens
- **Total Cost:** ~$0.11 USD

### **Processing Details:**
- **Batch Size:** 5 records per batch
- **Delay:** 2 seconds between requests
- **Total Time:** ~17 minutes
- **Rate Limit:** Respectful to API limits

### **Safety Features:**
- ✅ Confirmation prompt before starting
- ✅ Progress tracking and updates
- ✅ Error handling with retries
- ✅ Graceful interruption (Ctrl+C)
- ✅ Results saved incrementally

---

## 📊 EXPECTED RESULTS

### **Output File:** `W14_sample_with_brands_filled.csv`
- **Structure:** Same as input (500 rows × 85 columns)
- **Changes:** Only "Брэнд" column filled
- **Quality:** AI-predicted brand names

### **Brand Categories Expected:**
1. **Technology Brands:** Apple, Samsung, Toyota, etc.
2. **Industrial Brands:** Manitou, Caterpillar, etc.
3. **Generic Products:** "Generic" for commodities
4. **Unknown Products:** "Unknown" for unclear cases

### **Verification Commands:**
```python
import pandas as pd

# Load results
df = pd.read_csv('W14_sample_with_brands_filled.csv')

# Check brand distribution
print(df['Брэнд'].value_counts())

# Check completion rate
filled = df['Брэнд'].count()
total = len(df)
print(f"Completion: {filled}/{total} ({filled/total*100:.1f}%)")

# Sample results
sample = df[['Барааны нэр', 'Брэнд']].head(10)
print(sample)
```

---

## ⚠️ IMPORTANT NOTES

### **API Usage:**
- Requires valid DeepSeek API account
- Costs real money (though minimal)
- Respects rate limits with delays
- Can be interrupted safely

### **Data Quality:**
- AI predictions may not be 100% accurate
- Review results before using in production
- Some products may get "Generic" or "Unknown"
- Complex product names may need manual review

### **File Safety:**
- Original file is never modified
- Results saved to new file
- Can re-run safely if needed
- Progress is tracked and resumable

---

## 🚀 QUICK START

```bash
# 1. Test everything first
python3 setup_brand_filling.py

# 2. Test with sample records
python3 test_brand_filling.py

# 3. Set your API key (from step 2)
export DEEPSEEK_API_KEY='your-key-here'

# 4. Run full automation
python3 fill_brand_with_deepseek.py

# 5. Check results
python3 -c "
import pandas as pd
df = pd.read_csv('W14_sample_with_brands_filled.csv')
print(f'Brands filled: {df[\"Брэнд\"].count()}/500')
print(df['Брэнд'].value_counts().head())
"
```

---

## 🎉 SUCCESS CRITERIA

✅ **All 500 records processed**  
✅ **Brand column completely filled**  
✅ **Reasonable brand predictions**  
✅ **Output file created successfully**  
✅ **No data loss or corruption**  

---

*This automation will transform your empty brand column into a valuable dataset with AI-predicted brand names, making your trade data much more useful for analysis and insights!*
