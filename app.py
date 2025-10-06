import streamlit as st
import requests
import google.generativeai as genai
from datetime import datetime

# ==================== API 金鑰設定 ====================
# 請在這裡填入您的 API 金鑰
NEWS_API_KEY = "d5c06e4cc39d46f3bcac39205ea5fef9"  # 從 https://newsapi.org/ 取得
GEMINI_API_KEY = "AIzaSyB-cx00RDVtLZajkb2N0lTmE3jXATUkwkM"  # 從 https://aistudio.google.com/app/apikey 取得

# 設定 Gemini API
genai.configure(api_key=GEMINI_API_KEY)

# ==================== 函數定義 ====================

def fetch_tech_news(api_key, num_articles=5):
    """
    使用 News API 取得科技類新聞
    
    Args:
        api_key: News API 金鑰
        num_articles: 要取得的新聞數量
    
    Returns:
        list: 新聞列表
    """
    url = "https://newsapi.org/v2/top-headlines"
    params = {
        "category": "technology",
        "language": "en",
        "pageSize": num_articles,
        "apiKey": api_key
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if data["status"] == "ok":
            return data["articles"]
        else:
            st.error(f"News API 錯誤: {data.get('message', '未知錯誤')}")
            return []
    except requests.exceptions.RequestException as e:
        st.error(f"網路請求錯誤: {str(e)}")
        return []
    except Exception as e:
        st.error(f"發生錯誤: {str(e)}")
        return []


def summarize_with_gemini(title, description):
    """
    使用 Gemini API 摘要新聞
    
    Args:
        title: 新聞標題
        description: 新聞描述
    
    Returns:
        str: 摘要文字（2 句話）
    """
    try:
        # 檢查 API 金鑰
        if not GEMINI_API_KEY or GEMINI_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
            return "⚠️ 請設定 Gemini API 金鑰"
        
        # 使用 Gemini 
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # 準備提示詞
        prompt = f"""請將以下新聞內容摘要成 2 句簡短的中文說明：

標題: {title}
內容: {description if description else '無詳細內容'}

請用繁體中文回答，只要 2 句話的摘要，不要有其他說明。"""
        
        # 呼叫 API
        response = model.generate_content(prompt)
        
        # 取得摘要文字
        if response and response.text:
            summary = response.text.strip()
            return summary
        else:
            return "⚠️ API 無回應"
    
    except Exception as e:
        error_msg = str(e)
        # 提供更詳細的錯誤訊息
        if "API key not valid" in error_msg:
            return "❌ API 金鑰無效，請檢查 .env 檔案"
        elif "quota" in error_msg.lower() or "429" in error_msg:
            return "❌ API 配額已用完，請稍後再試"
        elif "timeout" in error_msg.lower():
            return "❌ API 連線逾時"
        elif "not found" in error_msg.lower():
            return "❌ 模型不可用，請更新 google-generativeai 套件"
        else:
            return f"❌ 摘要生成失敗: {error_msg[:100]}"


# ==================== Streamlit 網頁介面 ====================

def main():
    # 設定頁面配置
    st.set_page_config(
        page_title="今日科技新聞摘要",
        page_icon="📰",
        layout="wide"
    )
    
    # 頁面標題
    st.title("📰 今日科技新聞摘要")
    st.markdown("---")
    
    # 顯示當前日期
    current_date = datetime.now().strftime("%Y年%m月%d日")
    st.subheader(f"🗓️ {current_date}")
    
    # 檢查 API 金鑰是否設定
    if NEWS_API_KEY == "YOUR_NEWS_API_KEY_HERE" or GEMINI_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
        st.warning("⚠️ 請先在程式碼中設定您的 API 金鑰")
        st.info("""
        **如何取得 API 金鑰：**
        - News API: https://newsapi.org/register
        - Gemini API: https://aistudio.google.com/app/apikey
        """)
        return
    
    # 獲取新聞按鈕
    if st.button("🔄 獲取今日新聞", type="primary", use_container_width=True):
        with st.spinner("正在獲取最新科技新聞..."):
            # 1. 抓取新聞
            articles = fetch_tech_news(NEWS_API_KEY, num_articles=5)
            
            if not articles:
                st.error("❌ 無法取得新聞，請檢查您的 News API 金鑰或網路連線")
                return
            
            st.success(f"✅ 成功獲取 {len(articles)} 則新聞")
            st.markdown("---")
            
            # 2. 處理每則新聞
            for idx, article in enumerate(articles, 1):
                title = article.get("title", "無標題")
                description = article.get("description", "")
                url = article.get("url", "#")
                source = article.get("source", {}).get("name", "未知來源")
                published_at = article.get("publishedAt", "")
                
                # 格式化發布時間
                if published_at:
                    try:
                        pub_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                        formatted_date = pub_date.strftime("%Y-%m-%d %H:%M")
                    except:
                        formatted_date = published_at
                else:
                    formatted_date = "未知時間"
                
                # 顯示新聞卡片
                with st.container():
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.markdown(f"### {idx}. {title}")
                        st.caption(f"📅 {formatted_date} | 📰 {source}")
                    
                    with col2:
                        st.link_button("🔗 閱讀更多", url, use_container_width=True)
                    
                    # 使用 Gemini 生成摘要
                    with st.spinner(f"正在生成摘要 ({idx}/5)..."):
                        summary = summarize_with_gemini(title, description)
                    
                    st.markdown(f"**📝 摘要：**")
                    st.info(summary)
                    
                    # 顯示原始描述（可摺疊）
                    if description:
                        with st.expander("查看原始內容"):
                            st.write(description)
                    
                    st.markdown("---")
    
    # 頁面底部資訊
    st.markdown("---")
    st.caption("💡 提示：點擊「獲取今日新聞」按鈕來載入最新的科技新聞")
    st.caption("🔧 技術支援：News API + Google Gemini AI")


if __name__ == "__main__":
    main()