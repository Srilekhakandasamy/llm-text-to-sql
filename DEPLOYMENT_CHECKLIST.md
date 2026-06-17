# DEPLOYMENT CHECKLIST - LLM-Text-To-SQL

## Pre-Deployment Checklist

- [x] Application running locally
- [x] All features tested (SQL generation, validation, API)
- [x] Frontend accessible
- [x] Backend healthy
- [x] Database connected
- [x] Docker containers working
- [x] Code committed locally

## GitHub Setup

- [ ] GitHub account created: https://github.com/signup
- [ ] Repository created: https://github.com/new
- [ ] Repository name: `llm-text-to-sql`
- [ ] Repository is PUBLIC
- [ ] Git configured:
  ```
  git config --global user.name "Your Name"
  git config --global user.email "your.email@example.com"
  ```

## Code Push to GitHub

- [ ] Code initialized: `git init`
- [ ] Files added: `git add .`
- [ ] Committed: `git commit -m "Initial commit"`
- [ ] Remote added: `git remote add origin https://github.com/...`
- [ ] Branch renamed: `git branch -M main`
- [ ] Pushed: `git push -u origin main`
- [ ] Verified on GitHub: All files visible

## Render.com Deployment

### Account Setup
- [ ] Render.com account created: https://render.com
- [ ] Signed in with GitHub
- [ ] GitHub authorized

### PostgreSQL Database
- [ ] Database created: `llm-texttosql-db`
- [ ] Database name: `texttosql`
- [ ] User: `postgres`
- [ ] Internal Database URL copied
- [ ] Status: Ready (green checkmark)

### Backend Service (Docker)
- [ ] Service name: `llm-texttosql-backend`
- [ ] GitHub repository connected
- [ ] Runtime: Docker selected
- [ ] Branch: main
- [ ] Environment variables added:
  - [ ] DATABASE_URL (from PostgreSQL)
  - [ ] SECRET_KEY = `llm_secret_key_12345`
  - [ ] APP_ENV = `production`
- [ ] Service deployed
- [ ] Status: Live (green)
- [ ] Backend URL copied: `https://llm-texttosql-backend.onrender.com`

### Frontend Service (Static)
- [ ] Service name: `llm-texttosql-frontend`
- [ ] GitHub repository connected
- [ ] Build command: `npm run build`
- [ ] Publish directory: `dist`
- [ ] Service deployed
- [ ] Status: Live (green)
- [ ] Frontend URL copied: `https://llm-texttosql-frontend.onrender.com`

### Backend Environment Update
- [ ] Backend service opened
- [ ] Environment variables updated:
  - [ ] REACT_APP_API_URL = `https://llm-texttosql-backend.onrender.com/api`
  - [ ] VITE_API_URL = `https://llm-texttosql-backend.onrender.com/api`
- [ ] Service redeployed

## Deployment Verification

### Health Checks
- [ ] Backend health: https://llm-texttosql-backend.onrender.com/health
- [ ] Response: `{"status":"healthy","service":"TextToSQL"}`
- [ ] API docs: https://llm-texttosql-backend.onrender.com/docs (Swagger loads)

### Feature Testing
- [ ] SQL Generation endpoint works
- [ ] SQL Validation endpoint works
- [ ] Examples endpoint returns sample queries
- [ ] Frontend loads without errors
- [ ] Frontend can connect to backend

### LLM Functionality
- [ ] Natural language query processed
- [ ] SQL generated and returned
- [ ] Confidence score provided
- [ ] Execution time tracked

### Database Connection
- [ ] Database service healthy
- [ ] Backend connected to PostgreSQL
- [ ] Queries execute successfully

## Post-Deployment

- [ ] Shared Frontend URL: https://llm-texttosql-frontend.onrender.com
- [ ] Shared API Docs URL: https://llm-texttosql-backend.onrender.com/docs
- [ ] Documented deployment in project notes
- [ ] Added to portfolio/resume
- [ ] Shared with team/instructors

## Troubleshooting

If backend not responding:
- [ ] Check Render dashboard → Backend service → Logs
- [ ] Verify DATABASE_URL is correct
- [ ] Wait 30 seconds (free tier needs to spin up)
- [ ] Check GitHub push succeeded

If frontend can't connect:
- [ ] Check browser console for errors
- [ ] Verify VITE_API_URL environment variable
- [ ] Clear browser cache (Ctrl+Shift+Del)
- [ ] Check backend health first

If database errors:
- [ ] Verify PostgreSQL service is running (green)
- [ ] Check DATABASE_URL in environment
- [ ] Verify internal database URL (not external)

## Maintenance

- [ ] Monitor performance on Render dashboard
- [ ] Check logs weekly
- [ ] Monitor free tier usage (750 hours/month)
- [ ] Push updates to GitHub (auto-deploys)
- [ ] Back up important data

## Final Status

- [ ] Application LIVE on internet
- [ ] All endpoints responding
- [ ] LLM features working
- [ ] Database operational
- [ ] Ready for production use

---

## Your Live URLs

**Frontend**: https://llm-texttosql-frontend.onrender.com  
**Backend API**: https://llm-texttosql-backend.onrender.com  
**API Documentation**: https://llm-texttosql-backend.onrender.com/docs

---

**Total Deployment Time**: ~30 minutes  
**Total Cost**: $0 (completely free)  
**AI/ML Ready**: Yes - LLM-powered SQL generation
