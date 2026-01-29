# Team Setup Instructions

**For team members running CodeGuardian Pro for the first time**

---

## 🚀 Quick Setup (5 minutes)

### **Step 1: Clone the Repository**

```bash
# Clone from GitHub
git clone https://github.com/kinghoys/CodeGuardian-Pro.git
cd CodeGuardian-Pro
```

---

### **Step 2: Install Python Dependencies**

**Requirements**: Python 3.8 or higher

```bash
# Install all dependencies
pip install -r requirements.txt

# Optional: Install GitHub integration dependencies
pip install -r requirements-github.txt

# Optional: Install API server dependencies
pip install -r requirements-api.txt
```

**If you get errors**, try:
```bash
pip install --upgrade pip
pip install -r requirements.txt --user
```

---

### **Step 3: Install Semgrep**

```bash
pip install semgrep
```

**Verify installation**:
```bash
semgrep --version
```

You should see something like: `semgrep 1.x.x`

---

### **Step 4: Get Google API Key (Shared)**

**You can use the shared team API key!**

Ask your team lead for the `GOOGLE_API_KEY` value.

**Or create your own** (free):
1. Go to: https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key (starts with `AIzaSy...`)

---

### **Step 5: Configure Environment**

```bash
# Create .env file from example
cp .env.example .env

# Edit the file
notepad .env  # Windows
# OR
nano .env     # Mac/Linux
```

**Add your API key**:
```bash
GOOGLE_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

**Save and close the file.**

---

### **Step 6: Run the Application**

```bash
streamlit run app.py
```

**You should see**:
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

**Open your browser** to: **http://localhost:8501**

---

## ✅ Verify Everything Works

### **Test 1: Basic Review**

1. In the Streamlit UI, paste this code:
```python
def calculate_average(numbers):
    total = sum(numbers)
    return total / len(numbers)
```

2. Click **"🔍 Analyze Code"**

3. **Expected results**:
   - Language: Python
   - Issues Found: 2-3 (division by zero, missing type hints)
   - AI Confidence: 60%
   - Refactored code provided

### **Test 2: Security Detection**

1. Paste this vulnerable code:
```python
user_id = request.GET['id']
query = f"SELECT * FROM users WHERE id = {user_id}"
cursor.execute(query)
```

2. Click **"🔍 Analyze Code"**

3. **Expected results**:
   - **Critical: SQL Injection** detected
   - Event graph shows data flow
   - Visual diagram displayed
   - AI suggests parameterized queries

---

## 🐛 Troubleshooting

### **Issue: "Module not found" error**

**Solution**:
```bash
pip install -r requirements.txt
pip install semgrep
```

---

### **Issue: "API key not found" error**

**Solution**:
1. Check `.env` file exists in project root
2. Verify `GOOGLE_API_KEY=...` line is present
3. Make sure there are no spaces around `=`
4. Restart the Streamlit app

**Correct format**:
```bash
GOOGLE_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXX
```

**Wrong format** ❌:
```bash
GOOGLE_API_KEY = AIzaSyXXXXXXXXXXXXXXXXXXXXXXX  # Extra spaces
```

---

### **Issue: "Semgrep command not found"**

**Solution**:
```bash
pip install semgrep

# Verify
semgrep --version
```

---

### **Issue: Port 8501 already in use**

**Solution**:
```bash
# Use a different port
streamlit run app.py --server.port 8502
```

Then open: http://localhost:8502

---

### **Issue: "Visual diagrams not showing"**

**Solution**:
```bash
# Install streamlit-mermaid
pip install streamlit-mermaid

# Restart app
streamlit run app.py
```

---

## 🔑 Using Shared Team API Key

**If your team lead provides a shared API key:**

1. Open `.env` file
2. Replace `your_google_api_key_here` with the shared key
3. Save the file
4. Restart Streamlit: `streamlit run app.py`

**Important**:
- Don't commit the `.env` file to Git (it's in `.gitignore`)
- Don't share the API key publicly
- Free tier: 60 requests/minute (should be enough for team testing)

---

## 📊 Features You Should Test

### **1. Multi-Language Support**
Try code in: Python, JavaScript, Java, Go, etc.

### **2. Event Graphs** 🌊
Look for the "Visual Data Flow" section with colored diagrams.

### **3. AI Confidence**
Check the metrics at the top - shows 60-100% confidence.

### **4. Deduplicated Issues** 🎯
See "All Issues (Deduplicated)" section - merges findings from multiple sources.

### **5. Refactored Code** ✨
Scroll down to see improved version of your code.

---

## 🚀 Advanced: API Server (Optional)

If you want to test the API server or GitHub integration:

```bash
# Install API dependencies
pip install -r requirements-api.txt

# Start API server
python api_server.py

# Test in another terminal
curl http://localhost:8000/
```

**You should see**:
```json
{
  "service": "CodeGuardian Pro",
  "version": "2.0.0",
  "status": "healthy"
}
```

---

## 📁 Project Structure (What's What)

```
codeguardian/
├── app.py                  # ← Main UI (start here!)
├── api_server.py           # API for GitHub integration
├── orchestrator.py         # Review pipeline
├── .env                    # ← YOUR API KEY GOES HERE
├── requirements.txt        # ← Install dependencies from here
└── github/                 # GitHub integration code
```

---

## 💡 Tips

1. **First time?** Start with simple Python code
2. **Want examples?** Check `test_samples/` directory
3. **Need help?** Ask in team chat or create GitHub issue
4. **Found a bug?** Note it down - we're iterating fast!

---

## 🎯 What to Report Back

After testing, please report:

✅ Setup completed successfully or stuck at step X  
✅ Sample code review worked (yes/no)  
✅ SQL injection detection worked (yes/no)  
✅ Visual diagrams appeared (yes/no)  
✅ Any errors or issues encountered  

---

## 📞 Get Help

- **Slack/Teams**: #codeguardian channel
- **GitHub Issues**: Create an issue with `[setup-help]` tag
- **Team Lead**: Direct message for API key

---

**You're all set! Happy testing! 🎉**
