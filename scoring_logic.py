import scipy.stats as st
import csv
import os
from datetime import datetime

# --- 全域設定 ---
FEEDBACK_FILE = 'feedback_data.csv'

# --- 通用計分函式 ---
def get_education_score(level, gender='female'):
    """根據詳細分級計算學歷分數"""
    scores = {
        "博士": 100,
        "碩士(台清交成)": 98, "碩士(中字輩)": 95, "碩士(國立)": 92, "碩士(私立)": 88,
        "學士(台清交成)": 90, "學士(中字輩)": 85, "學士(國立)": 80, "學士(私立)": 75, "學士(私立科大)": 70,
        "專科/高中": 65
    }
    return scores.get(level, 70)

def get_bmi_score(bmi, gender='female'):
    """根據性別計算BMI分數"""
    if gender == 'female':
        if 19 <= bmi <= 21: return 100
        elif 18.5 <= bmi < 19 or 21 < bmi <= 22: return 90
        elif 22 < bmi <= 24: return 75
        elif bmi > 24: return 65
        else: return 70  # 過瘦
    else:  # Male
        if 21 <= bmi <= 23: return 100
        elif 19 <= bmi < 21 or 23 < bmi <= 25: return 85
        elif bmi < 19 or 25 < bmi <= 27: return 70
        else: return 60  # 肥胖

# --- 女性評分模型 ---
FEMALE_HEIGHT_MEAN = 161.5
FEMALE_HEIGHT_STD = 5.5
FEMALE_CUP_PR = {"A": 5, "B": 25, "C": 58, "D": 83, "E": 95, "F": 99}

def get_female_age_score(age):
    if 17 <= age <= 25: return 100
    elif age == 16 or age == 26: return 95
    elif 28 <= age <= 30: return 85
    else: return 80

def get_family_value_score(value):
    scores = {"嚮往家庭": 100, "順其自然": 85, "事業為重": 70, "堅決不生": 60}
    return scores.get(value, 80)

def get_female_scores(age, height, weight, cup, education, family_value):
    """計算並返回女性的所有分項分數"""
    bmi = weight / ((height / 100) ** 2) if height > 0 else 0
    z_score = (height - FEMALE_HEIGHT_MEAN) / FEMALE_HEIGHT_STD
    s_height = round(st.norm.cdf(z_score) * 100)
    
    return {
        "age": get_female_age_score(age),
        "height_pr": s_height,
        "cup_pr": FEMALE_CUP_PR.get(cup.upper(), 50),
        "bmi": get_bmi_score(bmi, 'female'),
        "education": get_education_score(education, 'female'),
        "family_value": get_family_value_score(family_value)
    }

# --- 男性評分模型 ---
MALE_HEIGHT_MEAN = 173.0
MALE_HEIGHT_STD = 6.5
INCOME_PR = {50: 50, 60: 60, 70: 70, 80: 75, 90: 80, 100: 85, 120: 90, 150: 95, 200: 98, 300: 99}

def get_male_age_score(age):
    if 28 <= age <= 35: return 100
    elif 25 <= age <= 27 or 36 <= age <= 38: return 95
    else: return 85

def get_property_score(value):
    scores = {"是，無貸款": 100, "是，有貸款": 85, "否": 70}
    return scores.get(value, 70)

def get_male_scores(age, height, weight, income, education, property): # 修正參數名稱
    """計算並返回男性的所有分項分數"""
    bmi = weight / ((height / 100) ** 2) if height > 0 else 0
    z_score = (height - MALE_HEIGHT_MEAN) / MALE_HEIGHT_STD
    s_height = round(st.norm.cdf(z_score) * 100)

    s_income = 50
    for threshold in sorted(INCOME_PR.keys()):
        if income >= threshold:
            s_income = INCOME_PR[threshold]
        else:
            break
            
    return {
        "age": get_male_age_score(age),
        "height_pr": s_height,
        "income_pr": s_income,
        "bmi": get_bmi_score(bmi, 'male'),
        "education": get_education_score(education, 'male'),
        "property": get_property_score(property) # 修正此處使用的變數
    }

# --- 回饋儲存功能 ---
def save_feedback_to_csv(feedback_data):
    """將單筆回饋資料附加到CSV檔案中"""
    headers = [
        'timestamp', 'gender', 'final_score', 'feedback_rating', 'feedback_comment',
        'input_age', 'input_height', 'input_weight', 'input_education', 
        'input_cup', 'input_family_value', 'input_income', 'input_property'
    ]
    
    file_exists = os.path.isfile(FEEDBACK_FILE)
    
    # 使用 utf-8-sig 編碼確保Excel打開CSV不會亂碼
    with open(FEEDBACK_FILE, mode='a', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        
        if not file_exists:
            writer.writeheader()
            
        writer.writerow(feedback_data)