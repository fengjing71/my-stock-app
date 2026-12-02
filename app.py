import streamlit as st
import yfinance as yf
import pandas as pd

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
        
    # 获取最近半年的数据
    df = yf.download(ticker, period="6mo", interval="1d")
    
    if df.empty:
        return df
        
    # 整理数据格式，方便展示
    df = df.reset_index()
    df['Date'] = df['Date'].dt.strftime('%Y-%m-%d')
    df = df.rename(columns={'Date': '日期', 'Close': '收盘'})
    return df[['日期', '收盘']]

st.subheader(f"{stock_name} ({stock_code}) 近期行情")

try:
    df = get_data(stock_code)
    if df.empty:
        st.warning("没找到该股票的数据，请检查代码是否正确。")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.dataframe(df.tail(10), use_container_width=True)
        with col2:
            # 注意：雅虎的数据有两层列名，需要 flatten
            chart_data = df.set_index('日期')['收盘'].tail(30)
            if isinstance(chart_data, pd.DataFrame):
                chart_data = chart_data.iloc[:, 0]
            st.line_chart(chart_data)
except Exception as e:
    st.error(f"获取数据失败: {e}")
