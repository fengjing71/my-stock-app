import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(page_title="我的自选股", page_icon="📈", layout="wide")
st.title("📈 我的专属股票面板")

with st.sidebar:
    st.header("自选股设置")
    stock_code = st.text_input("输入 A 股代码（如 600519）", "600519")
    stock_name = st.text_input("输入股票名称", "贵州茅台")

@st.cache_data(ttl=60)
def get_data(code):
    if code.startswith("6"):
        ticker = f"{code}.SS"
    else:
        ticker = f"{code}.SZ"
    df = yf.download(ticker, period="3mo", interval="1d")
    if df.empty:
        return df
    df = df.reset_index()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df

st.subheader(f"{stock_name} ({stock_code}) 近期行情")

try:
    df = get_data(stock_code)
    if df.empty:
        st.warning("没找到数据")
    else:
        # 计算涨跌
        latest_price = df['Close'].iloc[-1]
        prev_price = df['Close'].iloc[-2]
        change = latest_price - prev_price
        pct_change = (change / prev_price) * 100
        
        # 用 HTML 和 CSS 实现红绿颜色
        color = "#FF4B4B" if change >= 0 else "#00CC96" # 红涨绿跌
        st.markdown(f"<h2 style='color: {color};'>最新价: {latest_price:.2f} ({pct_change:+.2f}%)</h2>", unsafe_allow_html=True)
        
        # 画 K 线图
        fig = go.Figure(data=[go.Candlestick(
            x=df['Date'],
            open=df['Open'], high=df['High'],
            low=df['Low'], close=df['Close'],
            increasing_line_color='red', 
            decreasing_line_color='green'
        )])
        fig.update_layout(xaxis_rangeslider_visible=False, height=500)
        st.plotly_chart(fig, use_container_width=True)

except Exception as e:
    st.error(f"获取数据失败: {e}")
