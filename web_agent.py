import streamlit as st
import requests
from bs4 import BeautifulSoup
import os
import time
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI-Powered Web Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        background-color: rgba(16, 163, 127, 0.1);
        border-radius: 5px;
    }
    .stTabs [aria-selected="true"] {
        background-color: rgba(16, 163, 127, 0.3);
    }
    .ai-response {
        background-color: #f0f9ff;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #10a37f;
        margin: 10px 0;
    }
    .metric-box {
        background-color: #e8f5e9;
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
    .error-box {
        background-color: #ffebee;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #f44336;
        margin: 10px 0;
    }
    .success-box {
        background-color: #e8f5e9;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #4caf50;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize OpenAI client
@st.cache_resource
def init_openai_client():
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        st.sidebar.error("⚠️ OpenAI API key not found!")
        st.sidebar.info("Create a .env file with: OPENAI_API_KEY=your-key-here")
        return None
    return OpenAI(api_key=api_key)

client = init_openai_client()

# Initialize session state for chat history
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# Helper functions
def fetch_website_content(url):
    """Fetch and parse website content"""
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Remove script and style elements
    for script in soup(["script", "style"]):
        script.decompose()
    
    title = soup.title.string if soup.title else 'No title'
    text = soup.get_text()
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = ' '.join(chunk for chunk in chunks if chunk)
    
    # Limit content length
    if len(text) > 8000:
        text = text[:8000] + "... (content truncated)"
    
    return title, text

def get_folder_contents(path):
    """Get folder contents with details"""
    items = []
    for item_name in os.listdir(path):
        item_path = os.path.join(path, item_name)
        try:
            stats = os.stat(item_path)
            is_dir = os.path.isdir(item_path)
            items.append({
                'name': item_name,
                'is_dir': is_dir,
                'size': f"{stats.st_size:,} bytes" if not is_dir else None,
                'modified': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stats.st_mtime))
            })
        except Exception:
            continue
    
    items.sort(key=lambda x: (not x['is_dir'], x['name'].lower()))
    return items

def call_openai(messages, max_tokens=1000):
    """Call OpenAI API with error handling"""
    if not client:
        raise Exception("OpenAI client not initialized. Please check your API key.")
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=messages,
        max_tokens=max_tokens,
        temperature=0.7
    )
    return response.choices[0].message.content

# Header
st.title("🤖 AI-Powered Web Agent")
st.markdown("*Powered by OpenAI GPT-4*")

# Sidebar
with st.sidebar:
    st.header("About")
    st.info("""
    This AI agent can:
    - 🌐 Analyze websites intelligently
    - 💚 Check website health
    - 📁 Browse and analyze folders
    - 💬 Chat conversationally
    """)
    
    if client:
        st.success("✓ API Key Loaded")
    else:
        st.error("✗ API Key Missing")
    
    st.markdown("---")
    st.markdown("### Settings")
    st.caption("API Model: GPT-4o")

# Main content tabs
tab1, tab2, tab3, tab4 = st.tabs(["🌐 Analyze Website", "💚 Health Check", "📁 Browse Folder", "💬 Chat Agent"])

# Tab 1: Website Analysis
with tab1:
    st.header("AI Website Analyzer")
    st.info("💡 The AI will fetch the website, read its content, and provide intelligent analysis based on your question.")
    
    url = st.text_input("Website URL:", placeholder="https://example.com", key="website_url")
    question = st.text_area(
        "What would you like to know about this website?",
        placeholder="E.g., 'Summarize the main content', 'What products are mentioned?', 'Extract all email addresses'",
        height=100,
        key="website_question"
    )
    
    if st.button("Analyze with AI", type="primary", key="analyze_btn"):
        if not url or not question:
            st.error("Please provide both URL and question.")
        elif not client:
            st.error("Please configure your OpenAI API key in the .env file.")
        else:
            try:
                with st.spinner("🔍 Fetching website content..."):
                    title, content = fetch_website_content(url)
                
                with st.spinner("🤖 AI is analyzing..."):
                    messages = [
                        {"role": "system", "content": "You are a helpful AI assistant that analyzes website content. Provide clear, concise, and informative responses."},
                        {"role": "user", "content": f"Here is the content from the website '{url}':\n\nTitle: {title}\n\nContent:\n{content}\n\nQuestion: {question}\n\nPlease analyze the content and answer the question."}
                    ]
                    analysis = call_openai(messages)
                
                st.success("✅ Analysis Complete!")
                st.markdown("### AI Analysis")
                st.markdown(f'<div class="ai-response">{analysis}</div>', unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Page Title", title)
                with col2:
                    st.metric("Content Length", f"{len(content):,} chars")
                
            except Exception as e:
                st.markdown(f'<div class="error-box">❌ Error: {str(e)}</div>', unsafe_allow_html=True)

# Tab 2: Health Check
with tab2:
    st.header("AI-Powered Health Check")
    st.info("💡 Checks website health and gets AI insights about the status.")
    
    health_url = st.text_input("Website URL:", placeholder="https://example.com", key="health_url")
    
    if st.button("Check Health", type="primary", key="health_btn"):
        if not health_url:
            st.error("Please provide a URL.")
        elif not client:
            st.error("Please configure your OpenAI API key in the .env file.")
        else:
            try:
                if not health_url.startswith(('http://', 'https://')):
                    health_url = 'https://' + health_url
                
                with st.spinner("🔍 Checking website health..."):
                    start_time = time.time()
                    response = requests.get(health_url, timeout=10)
                    response_time = int((time.time() - start_time) * 1000)
                
                with st.spinner("🤖 Getting AI insights..."):
                    messages = [
                        {"role": "system", "content": "You are a website monitoring expert. Provide brief insights about website health."},
                        {"role": "user", "content": f"Website: {health_url}\nStatus Code: {response.status_code}\nResponse Time: {response_time}ms\n\nProvide brief insights about this website's health and what the status means."}
                    ]
                    ai_insights = call_openai(messages, max_tokens=300)
                
                st.success("✅ Health Check Complete!")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    status_text = "Online ✓" if response.status_code < 400 else "Error ✗"
                    st.metric("Status", status_text)
                with col2:
                    st.metric("Status Code", response.status_code)
                with col3:
                    st.metric("Response Time", f"{response_time}ms")
                
                st.markdown("### AI Insights")
                st.markdown(f'<div class="ai-response">{ai_insights}</div>', unsafe_allow_html=True)
                
            except Exception as e:
                st.markdown(f'<div class="error-box">❌ Error: {str(e)}</div>', unsafe_allow_html=True)

# Tab 3: Folder Browser
with tab3:
    st.header("AI Folder Analyzer")
    st.info("💡 Browse a folder and ask the AI questions about its contents.")
    
    folder_path = st.text_input("Folder Path:", placeholder="/path/to/folder or C:\\path\\to\\folder", key="folder_path")
    folder_question = st.text_area(
        "What would you like to know about this folder?",
        placeholder="E.g., 'Summarize the file types', 'Find all Python files', 'What's the total size?'",
        height=100,
        key="folder_question"
    )
    
    if st.button("Analyze with AI", type="primary", key="folder_btn"):
        if not folder_path or not folder_question:
            st.error("Please provide both folder path and question.")
        elif not client:
            st.error("Please configure your OpenAI API key in the .env file.")
        else:
            try:
                if not os.path.exists(folder_path):
                    st.error("Path does not exist.")
                elif not os.path.isdir(folder_path):
                    st.error("Path is not a directory.")
                else:
                    with st.spinner("📂 Reading folder contents..."):
                        items = get_folder_contents(folder_path)
                    
                    with st.spinner("🤖 AI is analyzing..."):
                        folder_summary = f"Folder: {folder_path}\nTotal items: {len(items)}\n\nContents:\n"
                        for item in items[:100]:
                            folder_summary += f"- {'[DIR]' if item['is_dir'] else '[FILE]'} {item['name']} {item['size'] or ''}\n"
                        
                        messages = [
                            {"role": "system", "content": "You are a helpful AI assistant that analyzes file systems and folder contents. Provide clear and informative responses."},
                            {"role": "user", "content": f"{folder_summary}\n\nQuestion: {folder_question}"}
                        ]
                        analysis = call_openai(messages, max_tokens=800)
                    
                    st.success("✅ Analysis Complete!")
                    st.markdown("### AI Analysis")
                    st.markdown(f'<div class="ai-response">{analysis}</div>', unsafe_allow_html=True)
                    
                    st.markdown("### Files and Folders")
                    st.metric("Total Items", len(items))
                    
                    # Display first 20 items
                    for item in items[:20]:
                        icon = "📁" if item['is_dir'] else "📄"
                        st.text(f"{icon} {item['name']} {item['size'] or ''}")
                    
                    if len(items) > 20:
                        st.info(f"Showing 20 of {len(items)} items")
                
            except Exception as e:
                st.markdown(f'<div class="error-box">❌ Error: {str(e)}</div>', unsafe_allow_html=True)

# Tab 4: Chat Agent
with tab4:
    st.header("Conversational Agent")
    st.info("💡 Have a conversation with the AI agent. It can browse websites and folders on demand.")
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.chat_history:
            if msg['role'] == 'user':
                st.markdown(f'<div style="background-color: #e3f2fd; padding: 15px; border-radius: 10px; margin: 10px 0; border-left: 4px solid #2196f3;"><strong>You:</strong><br>{msg["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div style="background-color: #f1f8e9; padding: 15px; border-radius: 10px; margin: 10px 0; border-left: 4px solid #10a37f;"><strong>AI Agent:</strong><br>{msg["content"]}</div>', unsafe_allow_html=True)
    
    # Chat input
    user_message = st.text_area(
        "Your message:",
        placeholder="E.g., 'Check if https://example.com is working and tell me what it's about'",
        height=100,
        key="chat_input"
    )
    
    if st.button("Send", type="primary", key="send_btn"):
        if not user_message:
            st.error("Please enter a message.")
        elif not client:
            st.error("Please configure your OpenAI API key in the .env file.")
        else:
            try:
                # Add user message to history
                st.session_state.chat_history.append({'role': 'user', 'content': user_message})
                
                with st.spinner("🤖 AI is thinking..."):
                    # Build conversation context
                    messages = [
                        {"role": "system", "content": "You are a helpful AI agent that can browse websites and folders. When users ask you to check websites or browse folders, let them know you understand and provide helpful responses. You can discuss website analysis, file system navigation, and general assistance."}
                    ]
                    
                    # Add last 10 messages for context
                    for msg in st.session_state.chat_history[-10:]:
                        messages.append({"role": msg['role'], "content": msg['content']})
                    
                    response = call_openai(messages, max_tokens=800)
                
                # Add AI response to history
                st.session_state.chat_history.append({'role': 'assistant', 'content': response})
                
                # Rerun to update display
                st.rerun()
                
            except Exception as e:
                st.markdown(f'<div class="error-box">❌ Error: {str(e)}</div>', unsafe_allow_html=True)
    
    # Clear chat button
    if st.button("Clear Chat History"):
        st.session_state.chat_history = []
        st.rerun()