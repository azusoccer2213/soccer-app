import streamlit as st
import pandas as pd
import altair as alt
from datetime import date, datetime
import os

# データの保存先設定
DATA_FILE = "soccer_log_mobile.csv"

st.set_page_config(page_title="Soccer Log Mobile", layout="centered") # スマホ用にcentered

# --- タイトル ---
st.markdown("<h2 style='text-align: center;'>⚽ Mobile Soccer Log</h2>", unsafe_allow_html=True)

# メインタブ構成（スマホの下部メニューのような使い勝手）
tab_input, tab_chart, tab_history = st.tabs(["📝 入力", "📈 分析", "📜 履歴"])

# --- 1. 入力タブ ---
with tab_input:
    with st.form("mobile_form", clear_on_submit=True):
        # セクション1：試合基本情報
        with st.expander("📅 試合基本情報", expanded=True):
            selected_date = st.date_input("日付", date.today())
            match_type = st.selectbox("種別", ["公式戦", "練習試合", "トレーニング"])
            event_name = st.text_input("大会名・相手チーム")
            result_score = st.text_input("スコア (例: 2-1)", placeholder="0-0")

        # セクション2：自己評価（スライダー）
        with st.expander("📊 自己評価 (1:低 - 5:高)", expanded=True):
            stamina = st.select_slider("体力残量", options=["1", "2", "3", "4", "5"], value="3")
            sprint = st.select_slider("スプリント", options=["1", "2", "3", "4", "5"], value="3")
            accuracy = st.select_slider("正確性", options=["1", "2", "3", "4", "5"], value="3")

        # セクション3：メモ
        with st.expander("📝 振り返り"):
            notes = st.text_area("メモ・コーチの助言")

        submitted = st.form_submit_button("保存する", use_container_width=True)

        if submitted:
            new_data = pd.DataFrame([[
                selected_date, match_type, event_name, result_score, 
                stamina, sprint, accuracy, notes
            ]], columns=["Date", "Type", "Event", "Result", "Stamina", "Sprint", "Accuracy", "Notes"])
            
            if os.path.exists(DATA_FILE):
                df = pd.read_csv(DATA_FILE)
                df = pd.concat([df, new_data], ignore_index=True)
            else:
                df = new_data
            df.to_csv(DATA_FILE, index=False)
            st.success("保存完了！")
            st.rerun()

# --- 2. 分析タブ ---
with tab_chart:
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        df["Date"] = pd.to_datetime(df["Date"])
        df = df.sort_values("Date").reset_index(drop=True)
        df.index += 1
        
        st.subheader("パフォーマンス推移")
        df_chart = df[["Stamina", "Sprint", "Accuracy"]].apply(pd.to_numeric).reset_index()
        df_melted = df_chart.melt('index', var_name='Metric', value_name='Score')

        chart = alt.Chart(df_melted).mark_line(point=True).encode(
            x=alt.X('index:Q', title='試合数'),
            y=alt.Y('Score:Q', scale=alt.Scale(domain=[1, 5]), title='スコア'),
            color=alt.Color('Metric:N', legend=alt.Legend(orient='top'))
        ).properties(height=300).interactive()
        
        st.altair_chart(chart, use_container_width=True)
    else:
        st.info("データがまだありません")

# --- 3. 履歴タブ ---
with tab_history:
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE).sort_index(ascending=False)
        for idx, row in df.iterrows():
            with st.container(border=True):
                st.write(f"**{row['Date']} | {row['Event']}**")
                st.write(f"結果: {row['Result']} | 評価: {row['Stamina']}-{row['Sprint']}-{row['Accuracy']}")
                if pd.notna(row['Notes']):
                    st.caption(row['Notes'])
    else:
        st.info("データがありません")