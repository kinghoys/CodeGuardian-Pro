# Git Setup & Push Instructions

**For pushing CodeGuardian Pro to GitHub**

---

## 🚀 Quick Push (First Time)

```bash
cd C:\Users\kingsai\.gemini\antigravity\scratch\codeguardian

# Initialize Git (if not already done)
git init

# Add all files
git add .

# Create first commit
git commit -m "Initial commit: CodeGuardian Pro v2.0 - Phase 1 & 2 complete"

# Add remote repository (replace with your repo URL)
git remote add origin https://github.com/yourusername/codeguardian.git

# Push to GitHub
git push -u origin main
```

**If you get "branch main doesn't exist" error**:
```bash
git branch -M main
git push -u origin main
```

---

## 📋 Pre-Push Checklist

Before pushing, make sure:

- [x] `.gitignore` exists (✅ already created)
- [x] `.env` is in `.gitignore` (✅ already added)
- [x] `.env.example` exists (✅ already created)
- [x] `README.md` exists (✅ already created)
- [x] Remove any `*.pem` files from repo
- [x] No API keys in code

**Check for sensitive data**:
```bash
# Search for potential API keys
grep -r "AIzaSy" .
grep -r "sk-" .
grep -r "PRIVATE KEY" .
```

If found, remove them and use `.env` instead!

---

## 🔐 Verify Security

```bash
# Make sure .env is ignored
git status

# You should NOT see:
# - .env
# - *.pem files
# - __pycache__/

# You SHOULD see:
# - .env.example
# - .gitignore
# - *.py files
```

---

## 📤 Detailed Push Steps

### **Step 1: Create GitHub Repository**

1. Go to: https://github.com/new
2. Repository name: `codeguardian` (or your choice)
3. Description: "AI-Powered Code Review System with Multi-LLM Consensus"
4. **Public** or **Private** (your choice for team)
5. **DO NOT** initialize with README (we already have one)
6. Click "Create repository"

### **Step 2: Copy the Repository URL**

After creating, GitHub will show:
```
https://github.com/yourusername/codeguardian.git
```

Copy this URL!

### **Step 3: Initialize Git (if needed)**

```bash
cd C:\Users\kingsai\.gemini\antigravity\scratch\codeguardian

# Check if Git is initialized
git status

# If error "not a git repository", run:
git init
```

### **Step 4: Add Files**

```bash
# Add all files
git add .

# Check what will be committed
git status

# You should see green text for files to commit
# Make sure .env is NOT listed!
```

### **Step 5: Create Commit**

```bash
git commit -m "feat: CodeGuardian Pro v2.0 - Complete Phase 1 & 2

Features:
- Multi-LLM consensus engine (60-100% confidence)
- Visual event graph security analysis
- Semgrep integration (OWASP Top 10)
- Vector RAG for coding standards
- Issue deduplication across 3 sources
- GitHub PR integration (85% complete)
- Streamlit UI + FastAPI server
- Support for 14+ programming languages"
```

### **Step 6: Add Remote & Push**

```bash
# Add remote (replace URL with yours)
git remote add origin https://github.com/yourusername/codeguardian.git

# Verify remote
git remote -v

# Push to main branch
git branch -M main
git push -u origin main
```

---

## ✅ Verify Push Succeeded

1. Go to your GitHub repository URL
2. You should see:
   - `README.md` displayed on homepage
   - All project files listed
   - **NO `.env` file** (security!)
   - **NO `.pem` files**

---

## 👥 Share with Team

### **Option 1: Public Repository**
Share the GitHub URL:
```
https://github.com/yourusername/codeguardian
```

Team members can clone:
```bash
git clone https://github.com/yourusername/codeguardian.git
```

### **Option 2: Private Repository**
1. Go to: Settings → Collaborators
2. Add team member GitHub usernames
3. They'll receive an invitation email

---

## 📝 Update README with Your Info

Before sharing, update these in `README.md`:

1. **Line 5**: Repository URL
   ```markdown
   [![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/YOURUSERNAME/codeguardian)
   ```

2. **Line 24**: Clone URL
   ```bash
   git clone https://github.com/YOURUSERNAME/codeguardian.git
   ```

3. **Support section**: Email/contact info

**Then commit the changes**:
```bash
git add README.md
git commit -m "docs: update repository URLs"
git push
```

---

## 🔄 Future Updates

When you make changes:

```bash
# Check what changed
git status

# Add changed files
git add .

# Commit with message
git commit -m "feat: add new feature X"

# Push to GitHub
git push
```

---

## 🌿 Branching Strategy (Optional)

For team collaboration:

```bash
# Create development branch
git checkout -b develop

# Work on features
git add .
git commit -m "feat: new feature"

# Push to develop
git push -u origin develop

# Later: merge to main
git checkout main
git merge develop
git push
```

---

## 🚨 Emergency: Remove Committed Secrets

**If you accidentally committed API keys:**

```bash
# Remove .env from Git history
git rm --cached .env
git commit -m "fix: remove .env from tracking"
git push

# Regenerate your API key!
# Old key in Git history is compromised!
```

---

## 📦 What's Included in Repo

**Files pushed** (44 total):
```
Core:
- app.py, orchestrator.py, api_server.py
- analyzers/*, llm/*, github/*, rag/*, validators/*
- requirements*.txt

Documentation:
- README.md, TEAM_SETUP.md, GITHUB_SETUP.md
- TECHNICAL_ANALYSIS.md, COMPETITOR_RESEARCH.md

Configuration:
- .env.example (template)
- .gitignore (excludes secrets)
```

**Files NOT pushed** (security):
```
- .env (API keys)
- *.pem (private keys)
- __pycache__/ (Python cache)
- venv/ (virtual environment)
```

---

## 🎯 Tell Your Team

Send them this message:

> 🎉 **CodeGuardian Pro is now on GitHub!**
> 
> **Repo**: https://github.com/yourusername/codeguardian
> 
> **Setup instructions**: See `TEAM_SETUP.md`
> 
> **What you need**:
> 1. Python 3.8+
> 2. Google API key (I'll DM you)
> 3. 5 minutes to set up
> 
> **Quick start**:
> ```bash
> git clone https://github.com/yourusername/codeguardian.git
> cd codeguardian
> pip install -r requirements.txt
> # Add API key to .env
> streamlit run app.py
> ```
> 
> **Questions?** Check TEAM_SETUP.md or ping me!

---

**Done! Your code is now on GitHub! 🎉**
