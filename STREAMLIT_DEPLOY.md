# 🚀 Streamlit Cloud Deployment Guide

## Quick Deployment Steps

### 1. Prepare Repository
```bash
cd personal_chatbot
git init
git add .
git commit -m "Initial commit: Personal AI Chatbot"
```

### 2. Push to GitHub
```bash
# Create new repository on GitHub first, then:
git remote add origin https://github.com/YOUR_USERNAME/personal-chatbot.git
git branch -M main
git push -u origin main
```

### 3. Deploy on Streamlit Cloud
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click "New app"
4. Select your repository: `personal-chatbot`
5. Set main file path: `app.py`
6. Click "Deploy!"

### 4. Configure Environment Variables
In Streamlit Cloud App Settings > Secrets, add:

```toml
GROQ_API_KEY = "your_groq_api_key_here"
GOOGLE_API_KEY = "your_google_api_key_here"
ACCESS_TOKEN_HF = "your_huggingface_token_here"
LANGCHAIN_API_KEY = "your_langchain_api_key_here"
LANGCHAIN_TRACING_V2 = "true"
LANGCHAIN_ENDPOINT = "https://api.smith.langchain.com"
LANGCHAIN_PROJECT = "personal_chatbot"
```

**Note**: Replace the placeholder values with your actual API keys from your `.env` file.

## 🔗 Your App Will Be Live At:
`https://YOUR_USERNAME-personal-chatbot-app-main.streamlit.app`

## ⚡ Auto-Updates
- Any push to main branch automatically updates your live app
- Changes appear within 1-2 minutes

## 📊 Features Available
✅ Free hosting  
✅ HTTPS encryption  
✅ Custom domain (paid plans)  
✅ Auto-scaling  
✅ GitHub integration  
✅ Environment variables  

Ready to deploy! 🚀