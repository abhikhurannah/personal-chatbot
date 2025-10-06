# Personal AI Chatbot

A production-ready personal AI chatbot built with LangGraph, Streamlit, and Groq API. Features include intelligent conversation management, tool integration, and persistent memory.

## 🚀 Features

- **Intelligent Conversations**: Powered by Groq's Gemma 2 model
- **Tool Integration**: 
  - 🔍 Web Search (DuckDuckGo)
  - 🧮 Calculator 
  - 📈 Stock Prices (Alpha Vantage API)
- **Persistent Memory**: SQLite-based conversation storage
- **Smart Thread Management**: Auto-naming threads based on first query
- **Professional UI**: Ghost-themed interface with streaming responses
- **Real-time Tool Status**: Visual feedback when tools are running

## 📁 Project Structure

```
personal_chatbot/
├── app.py                 # Main Streamlit frontend
├── chatbot_backend.py     # LangGraph backend with tools
├── .env.example          # Environment variables template
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── run.sh              # Production startup script
└── config/
    └── deploy.yaml     # Deployment configuration
```

## 🛠 Setup Instructions

### 1. Clone and Navigate
```bash
cd personal_chatbot
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 4. Required API Keys
- **Groq API**: Get from [console.groq.com](https://console.groq.com)
- **Alpha Vantage**: Get from [alphavantage.co](https://www.alphavantage.co/support/#api-key)
- **LangChain** (optional): For monitoring at [smith.langchain.com](https://smith.langchain.com)

### 5. Run Locally
```bash
streamlit run app.py
```

## 🚀 Production Deployment

### Option 1: Streamlit Cloud
1. Push to GitHub repository
2. Connect to [share.streamlit.io](https://share.streamlit.io)
3. Add environment variables in Streamlit Cloud settings

### Option 2: Docker Deployment
```bash
# Build image
docker build -t personal-chatbot .

# Run container
docker run -p 8501:8501 --env-file .env personal-chatbot
```

### Option 3: Traditional Server
```bash
# Make run script executable
chmod +x run.sh

# Start with production settings
./run.sh
```

## 🔧 Configuration

### Environment Variables (.env)
```env
GROQ_API_KEY=your_groq_api_key_here
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here
LANGCHAIN_API_KEY=your_langchain_key_here
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=personal_chatbot
```

### Customization
- **Model**: Change `model="gemma2-9b-it"` in `chatbot_backend.py`
- **Tools**: Add new tools in the tools section
- **UI**: Modify CSS styles in `app.py`
- **Branding**: Update headers and footers

## 📊 Features Overview

### Chat Management
- ✅ Multiple conversation threads
- ✅ Auto-naming based on first query
- ✅ Persistent conversation history
- ✅ Thread switching with context preservation

### Tool Integration
- ✅ Real-time web search
- ✅ Mathematical calculations
- ✅ Live stock market data
- ✅ Visual tool execution feedback

### UI/UX
- ✅ Ghost-themed professional design
- ✅ Streaming responses
- ✅ Mobile-responsive layout
- ✅ Tool status indicators

## 🔧 Technical Stack

- **Frontend**: Streamlit with custom CSS
- **Backend**: LangGraph for conversation flow
- **LLM**: Groq Gemma 2-9B model
- **Database**: SQLite for conversation persistence
- **Tools**: DuckDuckGo Search, Alpha Vantage Stock API
- **Monitoring**: LangChain Smith (optional)

## 📝 Usage Examples

### Stock Prices
```
User: "What's the current price of TSLA?"
Bot: 🔧 Using get_stock_price...
     ✅ The current price of TSLA is $429.83 (-$6.17, -1.4151%)
```

### Calculations
```
User: "Calculate 25.5 * 12"
Bot: 🔧 Using calculator...
     ✅ 25.5 × 12 = 306.0
```

### Web Search
```
User: "Latest news about AI"
Bot: 🔧 Using search_tool...
     ✅ Here are the latest AI developments...
```

## 🛡 Security Notes

- Store API keys securely in environment variables
- Use HTTPS in production
- Regularly rotate API keys
- Monitor API usage and costs
- Implement rate limiting if needed

## 📈 Performance

- **Response Time**: ~2-3 seconds for tool calls
- **Concurrent Users**: Scales with hosting platform
- **Memory Usage**: ~200MB base + conversation history
- **Database**: SQLite suitable for moderate usage

## 🚀 Deployment Checklist

- [ ] API keys configured in production environment
- [ ] Database file writable by application
- [ ] HTTPS certificate configured
- [ ] Health check endpoint added
- [ ] Logging configured
- [ ] Backup strategy for conversation data
- [ ] Monitoring and alerting setup

## 🤝 Contributing

This is a personal project, but feel free to:
1. Fork the repository
2. Create feature branches
3. Submit pull requests
4. Report issues

## 📞 Support

Created by **Abhay Kumar**
- GitHub: [Your GitHub Profile]
- Email: [Your Email]
- LinkedIn: [Your LinkedIn]

## 📄 License

This project is for personal use. Modify and distribute as needed.

---

**Powered by** LangGraph • Groq API • Streamlit • Alpha Vantage • DuckDuckGo