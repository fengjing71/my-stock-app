import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="我的自选股", page_icon="📈")
st.title("📈 我的专属股票面板")

with st.sidebar:
    st.header("自选股设置")
    stock_code = st.text_input("输入 A 股代码（如 600519）", "600519")
    stock_name = st.text_input("输入股票名称", "贵州茅台")

@st.cache_data(ttl=60)
def get_data(code):
    # 雅虎财经的 A 股代码规则：6开头加 .SS（上交所），0或3开头加 .SZ（深交所）
    if code.startswith("6"):
        ticker = f"{code}.SS"
    else:
        ticker = f"{code}.SZ"
        
    # 获取最近 3 个月的数据，修复 2026 年问题
    df = yf.download(ticker, period="3mo", interval="1d")
    
    if df.empty:
        return df
        
    # 整理数据格式
    df = df.reset_index()
    df['Date'] = df['Date'].dt.strftime('%Y-%m-%d')
    
    # 修复雅虎返回的数据结构（如果是多级列名，扁平化它）
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
        
    df = df.rename(columns={'Date': '日期', 'Close': '收盘'})
    return df[['日期', '收盘']]

st.subheader(f"{stock_name} ({stock_code}) 近期行情")

try:
    df = get_data(stock_code)
    if df.empty:
        st.warning("没找到该股票的数据，请检查代码是否正确。")
    else:
        # 计算最新的涨跌幅
        latest_price = df['收盘'].iloc[-1]
        prev_price = df['收盘'].iloc[-2]
        change = latest_price - prev_price
        pct_change = (change / prev_price) * 100
        
        # 展示三个大数字指标（类似股票软件的顶部）
        col1, col2, col3 = st.columns(3)
        col1.metric("最新收盘价", f"{latest_price:.2f}")
        col2.metric("涨跌额", f"{change:+.2f}")
        col3.metric("涨跌幅", f"{pct_change:+.2f}%")
        
        st.divider() # 加一条分割线

        col_left, col_right = st.columns([1, 2])
        with col_left:
            st.dataframe(df.tail(10).iloc[::-1], use_container_width=True, hide_index=True)
        with col_right:
            chart_data = df.set_index('日期')['收盘'].tail(30)
            st.line_chart(chart_data)
except Exception as e:
    st.error(f"获取数据失败: {e}")
