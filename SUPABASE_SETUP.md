# 🗄️ Supabase Setup Guide for Personal Chatbot

## Why Supabase?
- **Free Tier**: 500MB database, 2GB bandwidth/month
- **Real-time**: Updates across devices instantly  
- **PostgreSQL**: Robust, reliable database
- **Auto-scaling**: Handles traffic spikes
- **Dashboard**: Easy data management

## 🚀 Quick Setup (5 minutes)

### Step 1: Create Supabase Account
1. Go to [supabase.com](https://supabase.com)
2. Sign up with GitHub (recommended)
3. Click **"New project"**

### Step 2: Create Project
1. **Organization**: Select or create
2. **Name**: `personal-chatbot`
3. **Database Password**: Generate a strong password
4. **Region**: Choose closest to your users
5. Click **"Create new project"**

### Step 3: Create Database Table
1. Go to **SQL Editor** in the left sidebar
2. Click **"New query"**
3. Paste this SQL:

```sql
-- Create the chat checkpoints table
CREATE TABLE chat_checkpoints (
    id SERIAL PRIMARY KEY,
    thread_id TEXT UNIQUE NOT NULL,
    messages JSONB NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create index for faster queries
CREATE INDEX idx_chat_checkpoints_thread_id ON chat_checkpoints(thread_id);

-- Create updated_at trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_chat_checkpoints_updated_at 
    BEFORE UPDATE ON chat_checkpoints 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();
```

4. Click **"Run"** ✅

### Step 4: Get API Keys
1. Go to **Settings** > **API**
2. Copy these values:
   - **Project URL** → `SUPABASE_URL`
   - **anon public key** → `SUPABASE_ANON_KEY`

### Step 5: Configure Row Level Security (Optional)
For production apps, add RLS policies:

```sql
-- Enable RLS
ALTER TABLE chat_checkpoints ENABLE ROW LEVEL SECURITY;

-- Allow all operations for now (customize based on your auth)
CREATE POLICY "Allow all operations" 
ON chat_checkpoints 
FOR ALL 
USING (true);
```

## 🔧 Integration with Your App

### Environment Variables
Add to your `.env` file:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your_anon_key_here
```

### Streamlit Cloud Secrets
In Streamlit Cloud settings, add:
```toml
SUPABASE_URL = "https://your-project.supabase.co"
SUPABASE_ANON_KEY = "your_anon_key_here"
```

## 📊 Database Schema

### chat_checkpoints table
| Column | Type | Description |
|--------|------|-------------|
| `id` | SERIAL | Primary key |
| `thread_id` | TEXT | Unique conversation ID |
| `messages` | JSONB | Serialized conversation messages |
| `metadata` | JSONB | Additional conversation metadata |
| `created_at` | TIMESTAMP | When conversation started |
| `updated_at` | TIMESTAMP | Last message timestamp |

## 🎯 Features You Get

✅ **Persistent Conversations**: Never lose chat history  
✅ **Cross-Device Sync**: Access chats from anywhere  
✅ **Real-time Updates**: See changes instantly  
✅ **Backup & Export**: Download your data anytime  
✅ **Analytics**: Track usage patterns  
✅ **Scalability**: Handles growth automatically  

## 🛡️ Security Best Practices

1. **Use Environment Variables**: Never commit API keys
2. **Enable RLS**: Implement row-level security
3. **Rotate Keys**: Change keys periodically
4. **Monitor Usage**: Watch for unusual activity
5. **Backup Data**: Regular exports recommended

## 📈 Monitoring Your Database

### Supabase Dashboard
- **Table Editor**: View/edit conversations
- **SQL Editor**: Run custom queries  
- **Logs**: Monitor database activity
- **Usage**: Track storage/bandwidth

### Useful Queries
```sql
-- Count total conversations
SELECT COUNT(*) FROM chat_checkpoints;

-- Find recent conversations
SELECT thread_id, updated_at 
FROM chat_checkpoints 
ORDER BY updated_at DESC 
LIMIT 10;

-- Conversation statistics
SELECT 
    COUNT(*) as total_conversations,
    AVG(jsonb_array_length(messages)) as avg_messages_per_chat
FROM chat_checkpoints;
```

## 🆘 Troubleshooting

### Common Issues

**Connection Failed**
- Check SUPABASE_URL format
- Verify SUPABASE_ANON_KEY is correct
- Ensure table exists

**Permission Denied**
- Check RLS policies
- Verify anon key permissions
- Review table policies

**Slow Performance**
- Check database indexes
- Monitor query performance
- Consider upgrading plan

### Support
- 📚 [Supabase Docs](https://supabase.com/docs)
- 💬 [Discord Community](https://discord.supabase.com)
- 📧 [Support Email](mailto:support@supabase.com)

---
**🎉 Your chatbot now has enterprise-grade persistent storage!**