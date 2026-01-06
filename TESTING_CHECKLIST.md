# ✅ Testing Checklist

Use this checklist to verify everything works before recording your video and submitting.

---

## 🔧 Pre-Testing Setup

- [ ] Python 3.9+ installed
- [ ] Virtual environment created and activated
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file configured with Azure credentials
- [ ] Azure OpenAI resource created and models deployed
- [ ] Azure AI Search resource created

---

## 📊 Data Ingestion Tests

- [ ] **Run ingestion script:**
  ```powershell
  cd backend
  python embeddings.py
  ```
- [ ] Verify output shows:
  - [ ] "Generated X chunks from CSV"
  - [ ] "Generated X embeddings"
  - [ ] "Upload complete! X documents indexed"
- [ ] Check Azure Portal → Search resource → Indexes:
  - [ ] Index "internship-guidance" exists
  - [ ] Document count matches your data
- [ ] Test Search Explorer in Azure Portal:
  - [ ] Query: `*` returns all documents
  - [ ] Query: `skills` returns relevant documents

---

## 🚀 Backend API Tests

- [ ] **Start backend server:**
  ```powershell
  cd backend
  python main.py
  ```
- [ ] Backend starts without errors
- [ ] Visit http://localhost:8000
  - [ ] Shows health status
- [ ] Visit http://localhost:8000/docs
  - [ ] Swagger UI loads correctly
- [ ] **Test `/health` endpoint:**
  - [ ] Returns status "healthy"
- [ ] **Test `/chat` endpoint via Swagger:**
  - [ ] Try: `{"query": "What skills do I need for ML?", "conversation_history": []}`
  - [ ] Response contains answer + sources
  - [ ] Response is relevant to the query
- [ ] **Test error handling:**
  - [ ] Empty query returns error message
  - [ ] Invalid request returns 400/422 status

---

## 🌐 Frontend Tests

- [ ] **Start frontend server:**
  ```powershell
  cd frontend
  python -m http.server 3000
  ```
- [ ] Visit http://localhost:3000
- [ ] **UI Checks:**
  - [ ] Page loads with no console errors
  - [ ] Welcome message displays
  - [ ] Quick question buttons are visible
- [ ] **Interaction Tests:**
  - [ ] Click quick question button → message appears in chat
  - [ ] Bot responds with relevant answer
  - [ ] Source tags appear below bot response
  - [ ] Type custom question → send → bot responds
  - [ ] Typing indicator shows while waiting
  - [ ] Multiple messages maintain conversation flow
- [ ] **Responsive Tests:**
  - [ ] Try different browser window sizes
  - [ ] Mobile view works (if applicable)

---

## 🧪 Functional Tests

Test with these specific queries and verify responses:

### Skills Questions

- [ ] "What skills do I need for an ML internship?"
  - [ ] Response mentions Python, ML frameworks, DSA
  - [ ] Sources include Skills category
- [ ] "How do I learn deep learning?"
  - [ ] Response mentions neural networks, TensorFlow/PyTorch
  - [ ] Practical advice provided

### Project Questions

- [ ] "Give me project ideas for my portfolio"
  - [ ] Response lists 2-3 project ideas
  - [ ] Includes difficulty levels
  - [ ] Sources include Projects category
- [ ] "What is a RAG chatbot project?"
  - [ ] Response explains RAG concept
  - [ ] Mentions relevant technologies

### Resume Questions

- [ ] "How should I format my resume?"
  - [ ] Response mentions structure, ATS-friendly tips
  - [ ] Sources include Resume category
- [ ] "What mistakes should I avoid in my resume?"
  - [ ] Response lists common mistakes
  - [ ] Actionable advice provided

### Interview Questions

- [ ] "How do I prepare for technical interviews?"
  - [ ] Response mentions LeetCode, DSA practice
  - [ ] Sources include Interview category
- [ ] "What are behavioral interview questions?"
  - [ ] Response explains STAR method
  - [ ] Example questions provided

### Career Questions

- [ ] "When should I start applying for internships?"
  - [ ] Response mentions timeline (6 months before)
  - [ ] Sources include Career category
- [ ] "Where can I find internship opportunities?"
  - [ ] Response lists platforms (LinkedIn, Internshala, etc.)

### Edge Cases

- [ ] "Tell me about yourself" (non-career question)
  - [ ] Bot stays in character as career advisor
- [ ] "asdfghjkl" (gibberish)
  - [ ] Bot handles gracefully
- [ ] Very long question (200+ words)
  - [ ] Response is still relevant
- [ ] Question outside knowledge base ("quantum physics")
  - [ ] Bot acknowledges limitation politely

---

## 🎯 RAG Quality Checks

- [ ] **Retrieval Accuracy:**
  - [ ] Sources shown match the query topic
  - [ ] Top 3 sources are actually relevant
- [ ] **Response Quality:**
  - [ ] Answers are specific, not generic
  - [ ] Technical terms are used correctly
  - [ ] Advice is actionable
  - [ ] Tone is encouraging but realistic
- [ ] **Context Usage:**
  - [ ] Response clearly uses retrieved context
  - [ ] Information matches what's in the CSV
  - [ ] Bot doesn't hallucinate facts

---

## 🔐 Security & Configuration

- [ ] `.env` file is NOT committed to git
- [ ] `.gitignore` includes `.env`
- [ ] API keys are not exposed in frontend code
- [ ] CORS is configured (currently allows all origins)

---

## 📝 Documentation Checks

- [ ] **README.md:**
  - [ ] Problem statement is clear
  - [ ] Architecture diagram/explanation is present
  - [ ] AI services used are listed
  - [ ] Setup instructions are complete
  - [ ] Key learnings section is filled
- [ ] **SETUP_GUIDE.md:**
  - [ ] Step-by-step Azure setup is clear
  - [ ] All commands are copy-pasteable
  - [ ] Troubleshooting section is helpful
- [ ] **.env.example:**
  - [ ] All required variables are listed
  - [ ] Placeholder values are shown
- [ ] **requirements.txt:**
  - [ ] All dependencies are listed with versions

---

## 🎥 Video Recording Prep

- [ ] Chatbot is working perfectly
- [ ] Azure Portal is accessible (for demo)
- [ ] Code is clean and readable
- [ ] `.env` file has dummy values OR will be blurred
- [ ] Have 3-4 test questions ready
- [ ] Know your talking points (see VIDEO_GUIDE.md)

---

## 🚀 Pre-Submission Checklist

- [ ] All code is committed to git
- [ ] Git repo has descriptive commit messages
- [ ] README is finalized
- [ ] Video is recorded and uploaded
- [ ] `demo_video_link.txt` has the correct link
- [ ] Repo is pushed to GitHub
- [ ] GitHub repo is public
- [ ] Test cloning repo to a new folder and running it

---

## 🎉 Ready to Submit!

Once all checkboxes are ticked:

1. Get GitHub repo URL
2. Get video link (YouTube/Drive)
3. Fill Zoho form: https://forms.zohopublic.in/inarvasolutionsout1/form/InternshipAssessmentAssignmentAIML/formperma/41MaqUU9RhnPcfPDhvZuU4nxP72-yQzIzPJSsisNCjY
4. Submit!

---

**Good luck! 🍀**
