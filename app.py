# app.py
import streamlit as st
import scoring_logic as logic
from datetime import datetime

st.set_page_config(page_title="綜合評分程式", page_icon="🌟", layout="centered")

st.title("🌟 綜合評分程式 (線上版)")
st.write("這是一個基於台灣社會價值觀的趣味評分模型。 (截至 2025年9月)")

if 'last_inputs' not in st.session_state:
    st.session_state.last_inputs = {}
if 'last_score' not in st.session_state:
    st.session_state.last_score = 0.0
if 'gender' not in st.session_state:
    st.session_state.gender = "女性"

with st.form(key="scoring_form"):
    st.subheader("1. 請選擇性別")
    st.session_state.gender = st.radio("", ["女性", "男性"], horizontal=True, label_visibility="collapsed")
    
    st.divider()
    st.subheader("2. 請輸入您的條件")
    
    col1, col2 = st.columns(2)
    with col1:
        age = st.number_input("年齡 (歲)", min_value=15, max_value=99, value=25)
        height = st.number_input("身高 (cm)", min_value=100.0, max_value=250.0, value=165.0)
        weight = st.number_input("體重 (kg)", min_value=30.0, max_value=200.0, value=55.0)
    with col2:
        education = st.selectbox("最高學歷", ["博士", "碩士(台清交成)", "碩士(中字輩)", "碩士(國立)", "碩士(私立)", "學士(台清交成)", "學士(中字輩)", "學士(國立)", "學士(私立)", "學士(私立科大)", "專科/高中"])
        if st.session_state.gender == "女性":
            cup = st.text_input("罩杯 (A-F)", "C").upper()
            family_value = st.selectbox("家庭觀念", ["嚮往家庭", "順其自然", "事業為重", "堅決不生"])
        else:
            income = st.number_input("年收 (萬)", min_value=0, value=100)
            property_val = st.selectbox("名下房產", ["是，無貸款", "是，有貸款", "否"])

    submit_button = st.form_submit_button(label="🚀 開始評分")

if submit_button:
    try:
        if st.session_state.gender == "女性":
            st.session_state.last_inputs = {'age': age, 'height': height, 'weight': weight, 'cup': cup, 'education': education, 'family_value': family_value}
            scores = logic.get_female_scores(**st.session_state.last_inputs)
        else:
            st.session_state.last_inputs = {'age': age, 'height': height, 'weight': weight, 'income': income, 'education': education, 'property': property_val}
            scores = logic.get_male_scores(**st.session_state.last_inputs)
        
        final_score = sum(scores.values()) / len(scores)
        st.session_state.last_score = final_score
        
        st.subheader(f"📊 評分結果 ({st.session_state.gender})")
        st.metric(label="綜合分數", value=f"{final_score:.2f} / 100")
        with st.expander("查看詳細分數"):
            st.json(scores)
    except Exception as e:
        st.error(f"發生錯誤：{e}")

if st.session_state.last_score > 0:
    st.divider()
    st.subheader("🗣️ 您覺得評分準嗎？")
    with st.form(key="feedback_form"):
        feedback_rating = st.slider("請給予準確度評分 (1=失準, 5=準確)", 1, 5, 3)
        feedback_comment = st.text_input("您的建議 (選填)")
        feedback_submit = st.form_submit_button("提交回饋")
        if feedback_submit:
            feedback_data = {'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"), 'gender': st.session_state.gender, 'final_score': f"{st.session_state.last_score:.2f}", 'feedback_rating': feedback_rating, 'feedback_comment': feedback_comment,
                             'input_age': st.session_state.last_inputs.get('age'), 'input_height': st.session_state.last_inputs.get('height'), 'input_weight': st.session_state.last_inputs.get('weight'), 'input_education': st.session_state.last_inputs.get('education'),
                             'input_cup': st.session_state.last_inputs.get('cup', 'N/A'), 'input_family_value': st.session_state.last_inputs.get('family_value', 'N/A'), 'input_income': st.session_state.last_inputs.get('income', 'N/A'), 'input_property': st.session_state.last_inputs.get('property', 'N/A')}
            try:
                logic.save_feedback_to_csv(feedback_data)
                st.success("感謝您的回饋，我們已成功儲存！")
                st.session_state.last_score = 0 # 避免重複顯示回饋區
            except Exception as e:
                st.error(f"儲存失敗：{e}")