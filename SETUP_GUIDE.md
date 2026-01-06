# 🚀 Quick Setup Guide

Follow these steps to get the AI Internship Career Chatbot running locally.

---

## Prerequisites

- **Python 3.9 or higher**
- **Azure Account** (free tier works perfectly)
- **Git** (for version control)

---

## Step 1: Azure Setup (15 minutes)

### 1.1 Create Azure OpenAI Resource

1. Go to [Azure Portal](https://portal.azure.com)
2. Click "Create a resource" → Search "Azure OpenAI"
3. Click "Create" and fill in:
   - **Resource group**: Create new (e.g., "inarva-chatbot-rg")
   - **Region**: Choose available region (e.g., East US, Sweden Central)
   - **Name**: Your unique name (e.g., "my-openai-resource")
   - **Pricing tier**: Standard S0
4. Click "Review + Create" → "Create"
5. Wait for deployment (2-3 minutes)

### 1.2 Deploy Models in Azure OpenAI Studio

1. Go to your Azure OpenAI resource → Click "Go to Azure OpenAI Studio"
2. Navigate to "Deployments" → "Create new deployment"
3. Deploy **GPT-4o** (or GPT-3.5-turbo if 4o unavailable):
   - Model: `gpt-4o`
   - Deployment name: `gpt-4o` (remember this!)
4. Create another deployment for embeddings:
   - Model: `text-embedding-ada-002`
   - Deployment name: `text-embedding-ada-002`

### 1.3 Get API Keys and Endpoint

1. In Azure OpenAI Studio → "Chat" playground → "View Code"
2. Copy:
   - **Endpoint**: `https://YOUR-RESOURCE.openai.azure.com/`
   - **API Key**: Click "Keys and Endpoint" in portal → Copy Key 1

### 1.4 Create Azure AI Search Resource

1. Azure Portal → "Create a resource" → Search "Azure Cognitive Search"
2. Fill in:
   - **Resource group**: Same as above
   - **Service name**: Your unique name (e.g., "my-search-service")
   - **Location**: Same region as OpenAI resource
   - **Pricing tier**: Basic (or Free if available)
3. Click "Review + Create" → "Create"
4. Go to resource → "Keys" → Copy:
   - **URL**: `https://YOUR-SERVICE.search.windows.net`
   - **Primary admin key**

---

## Step 2: Project Setup (5 minutes)

### 2.1 Clone/Download Repository

```powershell
cd C:\Users\hp\OneDrive\Documents\Desktop\Inarva
```

### 2.2 Create Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate
```

### 2.3 Install Dependencies

```powershell
pip install -r requirements.txt
```

### 2.4 Configure Environment Variables

1. Copy the example file:

```powershell
copy .env.example .env
```

2. Edit `.env` with your Azure credentials (use Notepad or VS Code):

```env
AZURE_OPENAI_ENDPOINT=https://YOUR-RESOURCE.openai.azure.com/
AZURE_OPENAI_API_KEY=your-key-here
AZURE_OPENAI_CHAT_DEPLOYMENT=gpt-4o
AZURE_OPENAI_EMBEDDING_DEPLOYMENT=text-embedding-ada-002
AZURE_OPENAI_API_VERSION=2024-02-01

AZURE_SEARCH_ENDPOINT=https://YOUR-SERVICE.search.windows.net
AZURE_SEARCH_API_KEY=your-admin-key-here
AZURE_SEARCH_INDEX_NAME=internship-guidance
```

---

## Step 3: Data Ingestion (2 minutes)

Run the ingestion script to process CSV data and upload to Azure AI Search:

```powershell
cd backend
python embeddings.py
```

**Expected output:**

```
====================================================
Starting Data Ingestion Pipeline
====================================================

[1/4] Processing CSV data...
Generated 30 chunks from CSV

[2/4] Generating embeddings...
Generated 30 embeddings

[3/4] Preparing documents for upload...

[4/4] Creating index and uploading documents...
Creating index 'internship-guidance'...
Index created successfully!
Uploading 30 documents...
Upload complete! 30 documents indexed.

====================================================
Data Ingestion Complete!
====================================================
```

---

## Step 4: Run Backend (1 minute)

Start the FastAPI server:

```powershell
# Make sure you're in the backend directory
python main.py
```

**Expected output:**

```
============================================================
Starting AI Internship Career Chatbot
============================================================
API docs: http://localhost:8000/docs
Health check: http://localhost:8000/health
============================================================
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Keep this terminal open!

---

## Step 5: Run Frontend (1 minute)

Open **another PowerShell terminal**:

```powershell
cd C:\Users\hp\OneDrive\Documents\Desktop\Inarva\frontend
python -m http.server 3000
```

**Open in browser:**

- Frontend: http://localhost:3000
- API docs: http://localhost:8000/docs

---

## 🎉 You're All Set!

Try asking:

- "What skills do I need for an ML internship?"
- "How do I prepare my resume for AI roles?"
- "Give me project ideas for my portfolio"

---

## 🐛 Troubleshooting

### Issue: Module not found errors

```powershell
pip install -r requirements.txt --upgrade
```

### Issue: Azure API errors

- Double-check your `.env` file has correct values
- Ensure deployment names match exactly
- Verify your Azure subscription has quota for OpenAI

### Issue: Index already exists

- This is fine! Data will still upload
- To recreate: Delete index in Azure Portal → Search resource → Indexes

### Issue: CORS errors in browser

- Make sure backend is running on port 8000
- Check `script.js` has correct API_BASE_URL

---

## 📊 Testing the RAG Pipeline

1. **Check index in Azure Portal:**

   - Go to your Search resource → "Search explorer"
   - Query: `*` (shows all documents)

2. **Test API directly:**

   - Visit http://localhost:8000/docs
   - Try the `/chat` endpoint with: `{"query": "ML skills needed?"}`

3. **Monitor logs:**
   - Backend terminal shows each request
   - Check for any error messages

---

## 📹 Next Steps

1. ✅ Test the chatbot with various questions
2. ✅ Take screenshots for documentation
3. ✅ Record your 5-10 minute explanation video
4. ✅ Push to GitHub
5. ✅ Submit via Zoho form

---

Need help? Check the main README.md for architecture details!
