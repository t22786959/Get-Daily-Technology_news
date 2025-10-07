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

def fetch_news_by_keyword(api_key, keyword, num_articles=5):
    """
    使用 News API 根據關鍵字搜尋新聞
    
    Args:
        api_key: News API 金鑰
        keyword: 搜尋關鍵字
        num_articles: 要取得的新聞數量
    
    Returns:
        list: 新聞列表
    """
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": keyword,
        "language": "en",
        "sortBy": "popularity",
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
        "sortBy": "popularity",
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


def fetch_reddit_hot_posts(subreddit="technology", num_posts=5):
    """
    使用 Reddit 公開 API 取得熱門文章
    
    Args:
        subreddit: 子版名稱
        num_posts: 要取得的文章數量
    
    Returns:
        list: Reddit 文章列表
    """
    url = f"https://www.reddit.com/r/{subreddit}/hot.json"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    params = {
        'limit': num_posts
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        posts = []
        for post_data in data['data']['children']:
            post = post_data['data']
            posts.append({
                'title': post.get('title', '無標題'),
                'selftext': post.get('selftext', ''),
                'url': f"https://www.reddit.com{post.get('permalink', '')}",
                'author': post.get('author', '未知作者'),
                'subreddit': post.get('subreddit', subreddit),
                'score': post.get('score', 0),
                'num_comments': post.get('num_comments', 0),
                'created_utc': post.get('created_utc', 0)
            })
        
        return posts
    except requests.exceptions.RequestException as e:
        st.error(f"Reddit API 請求錯誤: {str(e)}")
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
        
        # 使用 Gemini Pro 模型（較穩定的模型名稱）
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


def display_news_articles(articles, search_term=""):
    """
    顯示新聞文章列表
    
    Args:
        articles: 新聞文章列表
        search_term: 搜尋關鍵字（用於顯示）
    """
    if not articles:
        st.error("❌ 無法取得新聞，請檢查您的 News API 金鑰或網路連線")
        return
    
    if search_term:
        st.success(f"✅ 成功獲取 {len(articles)} 則關於「{search_term}」的新聞")
    else:
        st.success(f"✅ 成功獲取 {len(articles)} 則新聞")
    
    st.markdown("---")
    
    # 處理每則新聞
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
            with st.spinner(f"正在生成摘要 ({idx}/{len(articles)})..."):
                summary = summarize_with_gemini(title, description)
            
            st.markdown(f"**📝 摘要：**")
            st.info(summary)
            
            # 顯示原始描述（可摺疊）
            if description:
                with st.expander("查看原始內容"):
                    st.write(description)
            
            st.markdown("---")


def display_reddit_posts(posts):
    """
    顯示 Reddit 文章列表
    
    Args:
        posts: Reddit 文章列表
    """
    if not posts:
        st.error("❌ 無法取得 Reddit 文章，請檢查網路連線")
        return
    
    st.success(f"✅ 成功獲取 {len(posts)} 則 Reddit 熱門文章")
    st.markdown("---")
    
    # 處理每則文章
    for idx, post in enumerate(posts, 1):
        title = post.get("title", "無標題")
        selftext = post.get("selftext", "")
        url = post.get("url", "#")
        author = post.get("author", "未知作者")
        subreddit = post.get("subreddit", "")
        score = post.get("score", 0)
        num_comments = post.get("num_comments", 0)
        created_utc = post.get("created_utc", 0)
        
        # 格式化發布時間
        if created_utc:
            try:
                pub_date = datetime.fromtimestamp(created_utc)
                formatted_date = pub_date.strftime("%Y-%m-%d %H:%M")
            except:
                formatted_date = "未知時間"
        else:
            formatted_date = "未知時間"
        
        # 顯示文章卡片
        with st.container():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"### {idx}. {title}")
                st.caption(f"📅 {formatted_date} | 👤 u/{author} | 📍 r/{subreddit}")
                st.caption(f"⬆️ {score:,} 讚 | 💬 {num_comments:,} 則留言")
            
            with col2:
                st.link_button("🔗 閱讀更多", url, use_container_width=True)
            
            # 使用 Gemini 生成摘要
            with st.spinner(f"正在生成摘要 ({idx}/{len(posts)})..."):
                summary = summarize_with_gemini(title, selftext)
            
            st.markdown(f"**📝 摘要：**")
            st.info(summary)
            
            # 顯示原始內容（可摺疊）
            if selftext and len(selftext) > 50:
                with st.expander("查看原始內容"):
                    st.write(selftext[:500] + ("..." if len(selftext) > 500 else ""))
            
            st.markdown("---")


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
    
    # ==================== 功能選擇區 ====================
    st.markdown("### 🎯 選擇新聞類型")
    
    # 使用 tabs 來分隔不同功能
    tab1, tab2, tab3, tab4 = st.tabs(["📱 科技巨頭", "🔍 自定義搜尋", "🌐 今日科技頭條", "🔥 Reddit 熱門"])
    
    # Tab 1: 科技巨頭快速選擇
    with tab1:
        st.markdown("#### 點擊按鈕獲取各大科技公司的最新新聞")
        
        # 定義科技巨頭公司
        tech_companies = {
            "Apple": {"icon": "🍎", "keyword": "Apple"},
            "Google": {"icon": "🔍", "keyword": "Google"},
            "Meta": {"icon": "👥", "keyword": "Meta OR Facebook"},
            "Microsoft": {"icon": "🪟", "keyword": "Microsoft"},
            "Amazon": {"icon": "📦", "keyword": "Amazon"},
            "Tesla": {"icon": "🚗", "keyword": "Tesla"},
            "NVIDIA": {"icon": "🎮", "keyword": "NVIDIA"},
            "OpenAI": {"icon": "🤖", "keyword": "OpenAI"},
        }
        
        # 創建按鈕網格 (4 columns)
        cols = st.columns(4)
        clicked_company = None  # 用來記錄被點擊的公司

        for idx, (company, info) in enumerate(tech_companies.items()):
            with cols[idx % 4]:
                if st.button(
                    f"{info['icon']} {company}",
                    key=f"btn_{company}",
                    use_container_width=True
                ):
                    clicked_company = company  # 記錄被點擊

        # ✅ 把新聞顯示移出欄位區塊，改為全寬顯示
        if clicked_company:
            with st.spinner(f"正在獲取 {clicked_company} 的最新新聞..."):
                info = tech_companies[clicked_company]
                articles = fetch_news_by_keyword(
                    NEWS_API_KEY, 
                    info['keyword'], 
                    num_articles=5
                )
                display_news_articles(articles, clicked_company)
    
    # Tab 2: 自定義關鍵字搜尋
    with tab2:
        st.markdown("#### 輸入關鍵字搜尋相關新聞")
        
        # 預設關鍵字建議
        st.markdown("**💡 熱門關鍵字建議：**")
        keyword_suggestions = ["半導體", "人工智慧", "AI", "關稅", "股市", "加密貨幣", "5G", "電動車", "量子計算"]
        
        # 快速選擇關鍵字
        cols_keywords = st.columns(5)
        for idx, keyword in enumerate(keyword_suggestions):
            with cols_keywords[idx % 5]:
                if st.button(keyword, key=f"keyword_{keyword}", use_container_width=True):
                    st.session_state.custom_keyword = keyword
        
        # 自定義輸入框
        col_input, col_btn = st.columns([3, 1])
        with col_input:
            custom_keyword = st.text_input(
                "或輸入自定義關鍵字：",
                placeholder="例如：semiconductor, tariff, stock market...",
                key="keyword_input",
                value=st.session_state.get('custom_keyword', '')
            )
        
        with col_btn:
            st.markdown("<div style='height: 28px'></div>", unsafe_allow_html=True)
            search_clicked = st.button("🔍 搜尋", type="primary", use_container_width=True)
        
        # 執行搜尋
        if search_clicked and custom_keyword:
            with st.spinner(f"正在搜尋「{custom_keyword}」相關新聞..."):
                articles = fetch_news_by_keyword(NEWS_API_KEY, custom_keyword, num_articles=5)
                display_news_articles(articles, custom_keyword)
        elif search_clicked and not custom_keyword:
            st.warning("⚠️ 請輸入搜尋關鍵字")
    
    # Tab 3: 今日科技頭條（原本的功能）
    with tab3:
        st.markdown("#### 獲取今日最熱門的科技新聞")
        
        if st.button("🔄 獲取今日科技頭條", type="primary", use_container_width=True):
            with st.spinner("正在獲取最新科技新聞..."):
                articles = fetch_tech_news(NEWS_API_KEY, num_articles=5)
                display_news_articles(articles)
    
    # Tab 4: Reddit 熱門文章
    with tab4:
        st.markdown("#### 獲取 Reddit 熱門科技討論")
        
        # 提供多個子版選擇
        col_subreddit, col_btn = st.columns([3, 1])
        
        with col_subreddit:
            subreddit_options = {
                "r/technology": "technology",
                "r/tech": "tech",
                "r/gadgets": "gadgets",
                "r/programming": "programming",
                "r/artificial": "artificial",
                "r/futurology": "futurology"
            }
            
            selected_subreddit = st.selectbox(
                "選擇子版：",
                options=list(subreddit_options.keys()),
                key="subreddit_select"
            )
        
        with col_btn:
            st.markdown("<div style='height: 28px'></div>", unsafe_allow_html=True)
            reddit_clicked = st.button("🔥 獲取熱門文章", type="primary", use_container_width=True)
        
        if reddit_clicked:
            subreddit_name = subreddit_options[selected_subreddit]
            with st.spinner(f"正在獲取 {selected_subreddit} 的熱門文章..."):
                posts = fetch_reddit_hot_posts(subreddit_name, num_posts=5)
                display_reddit_posts(posts)
    
    # 頁面底部資訊
    st.markdown("---")
    st.caption("💡 提示：選擇上方的分頁來使用不同的新聞搜尋功能")
    st.caption("🔧 技術支援：News API + Google Gemini AI + Reddit API")


if __name__ == "__main__":
    main()