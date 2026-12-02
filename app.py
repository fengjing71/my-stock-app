import streamlit as st
import akshare as ak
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
    time.sleep(1) # 延迟 1 秒
    
    try:
        # 使用东财的新接口（带 _em），获取历史数据
        df = ak.stock_zh_a_hist_em(symbol=code, period="daily", start_date="20240101", end_date="20241231", adjust="qfq")
        return df
    except Exception as e:
        raise e

st.subheader(f"{stock_name} ({stock_code}) 近期行情")

try:
    df = get_data(stock_code)
    if df.empty:
        st.warning("没找到该股票的数据，请检查代码。")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(df[['日期', '收盘']].tail(10), use_container_width=True)
        with col2:
            st.line_chart(df.set_index('日期')['收盘'].tail(30))
except Exception as e:
    # 为了让报错信息更清晰，直接显示错误
    st.error(f"获取数据失败: {e}")
