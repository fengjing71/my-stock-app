import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="我的自选股", page_icon="📈")

st.title("📈 我的专属股票面板")

with st.sidebar:
    st.header("自选股设置")
    stock_code = st.text_input("输入 A 股代码（如 600519）", "600519")
    stock_name = st.text_input("输入股票名称", "贵州茅台")

@st.cache_data(ttl=60)
def get_data(code):
    import time
    time.sleep(1)
    
    prefix = "sh" if code.startswith("6") else "sz"
    url = f"http://web.ifzq.gtimg.cn/appstock/app/fqkline/get?param={prefix}{code},day,,,320,qfq"
    
    # 增加请求头伪装
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    response = requests.get(url, headers=headers)
    data = response.json()
    
    try:
        raw_data = data["data"][f"{prefix}{code}"]["qfqday"]
    except KeyError:
        raw_data = data["data"][f"{prefix}{code}"]["day"]
        
    df = pd.DataFrame(raw_data, columns=["日期", "开盘", "收盘", "最高", "最低", "成交量"])
    df = df[["日期", "收盘"]]
    return df

st.subheader(f"{stock_name} ({stock_code}) 近期行情")

try:
    df = get_data(stock_code)
    if df.empty:
        st.warning("没找到该股票的数据，请检查代码。")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(df.tail(10), use_container_width=True)
        with col2:
            st.line_chart(df.set_index('日期')['收盘'].tail(30))
except Exception as e:
    st.error(f"数据获取失败，请检查代码或稍后再试。")
