# 🤖 AI-Powered Web Agent

A comprehensive, AI-driven tool for website analysis, health monitoring, and local folder exploration. Powered by **OpenAI GPT-4o** and built with **Streamlit**, this agent provides intelligent insights directly from the web and your local environment.

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-412991?style=for-the-badge&logo=OpenAI&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=Python&logoColor=white)

---

## 🚀 Features

### 🌐 AI Website Analyzer
- **Deep Content Extraction**: Fetches and parses website content, removing noise like scripts and styles.
- **Intelligent Q&A**: Ask any question about a website (e.g., "Summarize this page", "What are the main products?").
- **Automatic Truncation**: Handles large pages by intelligently managing token limits.

### 💚 Health Check & Performance
- **Live Status Monitoring**: Real-time checks for website availability (Status Code, Response Time).
- **AI Insights**: GPT-4o explains what the status code and latency mean for your site's health.

### 📁 Folder Browser & Analyzer
- **System Exploration**: Browse local directories and view file metadata.
- **AI File Analysis**: Ask questions about your file structure (e.g., "How many Python files are here?", "Summarize the project structure").

### 💬 Conversational Chat Agent
- **Unified Interface**: A chat-based assistant that can discuss web content, folders, and general queries in one place.
- **Session Memory**: Remembers your previous questions for a seamless conversation flow.

---

## 🛠️ Tech Stack

- **Frontend**: [Streamlit](https://streamlit.io/)
- **AI Engine**: [OpenAI GPT-4o](https://openai.com/index/gpt-4o-mini/)
- **Scraping**: BeautifulSoup4 & Requests
- **Environment**: Python-dotenv

---

## ⚙️ Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd AGENT_PROJECT
   ```

2. **Create a Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**:
   Create a `.env` file in the root directory and add your OpenAI API Key:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

---

## 🖥️ Usage

Run the web application using Streamlit:

```bash
streamlit run web_agent.py
```

Once running, navigate to the URL provided (usually `http://localhost:8501`) to interact with the agent.

---

## 📸 Interface Preview

- **Analyze Website**: Enter a URL and a prompt to get deep insights.
- **Health Check**: Monitor uptime and response speeds.
- **Browse Folder**: Provide a path to analyze local files.
- **Chat**: Talk to the agent for general assistance.

---

## 📝 License

This project is licensed under the MIT License.
