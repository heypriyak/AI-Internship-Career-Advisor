# 🎥 Video Recording Guide

## Video Requirements

- **Duration**: 5-10 minutes
- **Format**: MP4, MOV, or any common format
- **Upload**: YouTube (unlisted), Google Drive, or include in repo

---

## 📝 Suggested Script/Flow

### 1. Introduction (1 minute)

**What to say:**

- "Hi, I'm [Your Name], and I've built an AI-powered career guidance chatbot for the Inarva Solutions internship assessment."
- "The problem I'm solving is helping students navigate the confusing world of internships, skills, and career preparation."
- "As someone going through this process myself, I know how overwhelming it is to find clear, actionable information."

**What to show:**

- Show your face or screen with project open
- Display the frontend UI

---

### 2. Problem Statement Deep Dive (1-2 minutes)

**What to say:**

- "Students face three main problems:"
  - "Information overload - blogs, YouTube, LinkedIn posts all say different things"
  - "No single source of truth for internship prep"
  - "Generic advice that doesn't apply to AI/ML roles specifically"
- "My chatbot solves this by providing instant, contextual answers from a curated knowledge base."

**What to show:**

- Quick demo: ask a question like "What skills do I need for ML internship?"
- Show the response with sources

---

### 3. Architecture Walkthrough (2-3 minutes)

**What to explain:**

- "This is a standard RAG - Retrieval Augmented Generation - architecture"
- Walk through the flow:
  1. "User asks a question"
  2. "I convert it to an embedding using Azure OpenAI's text-embedding-ada-002"
  3. "Vector search in Azure AI Search finds the top 3 most relevant documents"
  4. "These documents plus the user's question go to GPT-4o"
  5. "The LLM generates a contextual, accurate response"

**What to show:**

- Open `README.md` and point to the architecture diagram
- Open `rag_pipeline.py` and briefly show key functions:
  - `generate_query_embedding()`
  - `search()`
  - `generate_response()`

---

### 4. Tech Stack & Azure Services (1-2 minutes)

**What to say:**

- "I chose Azure AI Foundry because of its integrated ecosystem"
- "I'm using three main Azure services:"
  1. "Azure OpenAI for both embeddings and chat completions"
  2. "Azure AI Search as my vector database with HNSW indexing"
  3. "FastAPI for the backend REST API"

**What to show:**

- Open Azure Portal and show:
  - OpenAI resource with deployed models
  - AI Search resource with index containing your documents
- Show `.env` file (blur out keys!)

---

### 5. Bonus Implementation (1 minute)

**What to say:**

- "For the bonus, I integrated a CSV file containing structured internship guidance"
- "Each row covers skills, projects, resume tips, or interview prep"
- "I chunked this data, embedded it, and stored it in the vector database"
- "This makes the bot's answers more specific and actionable"

**What to show:**

- Open `data/internship_guidance.csv` quickly
- Show a query that retrieves this data: "Give me project ideas"
- Point out the source tags showing which document was used

---

### 6. Live Demo (1-2 minutes)

**What to do:**

- Ask 3-4 different types of questions:
  1. Skills: "What Python libraries should I learn?"
  2. Projects: "Suggest an intermediate-level ML project"
  3. Resume: "What mistakes should I avoid in my resume?"
  4. Career: "When should I start applying for internships?"
- Show the responses are contextual and cite sources

---

### 7. Key Learnings & Challenges (1 minute)

**What to say:**

- "Three key things I learned:"

  1. "How chunking strategy affects retrieval quality - I settled on 500 tokens with 50 overlap"
  2. "The importance of prompt engineering for maintaining chatbot personality"
  3. "Azure's ecosystem is powerful but has a learning curve for quotas and regions"

- "Challenges I faced:"
  1. "Initial setup of Azure services was confusing"
  2. "Understanding vector search configuration"
  3. "Staying within free tier limits while testing"

---

### 8. Closing (30 seconds)

**What to say:**

- "This project taught me how to build production-grade AI systems with cloud services"
- "I'm excited about the potential to extend this with more data sources"
- "Thank you to Inarva Solutions for this opportunity!"
- "Looking forward to discussing this further"

---

## 🎬 Recording Tips

### Setup:

- Use Zoom, OBS Studio, or Windows Game Bar (Win + G)
- Good lighting if showing face
- Clear audio (use earphones mic or external mic)
- Close unnecessary tabs/notifications

### Dos:

✅ Speak clearly and at a moderate pace
✅ Show enthusiasm for the project
✅ Pause if you need to collect thoughts (you can edit later)
✅ Show actual code, not just slides
✅ Demonstrate the working chatbot

### Don'ts:

❌ Don't read from a script robotically
❌ Don't skip the architecture explanation
❌ Don't forget to blur API keys in .env
❌ Don't exceed 10 minutes (8-9 is ideal)

---

## 📤 After Recording

1. **Review the video:**

   - Check audio is clear
   - Ensure no sensitive info is visible
   - Trim any unnecessary pauses

2. **Upload:**

   - YouTube (Unlisted): Best option, get shareable link
   - Google Drive: Make sure link is "Anyone with the link can view"
   - Repository: If file is small (<100MB)

3. **Add to repo:**
   - Create `demo_video_link.txt` with the link
   - Or add to README.md under "Demo Video" section

---

## 🎯 What Evaluators Look For

They want to see:

1. **Clear thinking** - Can you explain WHY you made choices?
2. **Technical depth** - Do you understand RAG, embeddings, vector search?
3. **Practical implementation** - Does it actually work?
4. **Communication** - Can you articulate complex concepts simply?

Remember: Authentic explanation > Polished presentation

---

Good luck! 🚀
