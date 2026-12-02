import streamlit as st
import akshare as ak

# 设置网页标题和图标
st.set_page_config(page_title="我的自选股", page_icon="📈")

# 加上缓存，避免频繁请求被封IP
@st.cache_data(ttl=60)
def get_data():
    import time
    time.sleep(1)  # 插入的新程序：强制休息1秒，防封
    
    # 获取平安银行近期数据
    df = ak.stock_zh_a_hist_em(symbol="000001", period="daily", start_date="20240101", end_date="20241231", adjust="qfq")
    return df

st.title("📈 我的股票面板")

# 获取数据
df = get_data()

# 网页展示：把原本用 print 打印的数据，用 st.dataframe 展示
st.subheader("平安银行 (000001) 近期行情")
st.dataframe(df[['日期', '收盘']].tail(10), use_container_width=True)

# 你也可以画个折线图（进阶玩法）
st.subheader("收盘价走势")
st.line_chart(df.set_index('日期')['收盘'].tail(30))