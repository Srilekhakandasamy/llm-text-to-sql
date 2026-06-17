# FREE DEPLOYMENT OPTIONS FOR TEXTTOSQL

## Best Free Deployment Platforms (2024)

### Option 1: Render.com (RECOMMENDED - Most Reliable)
- Free tier: 750 hours/month per service
- Auto-deploys from GitHub
- Includes free PostgreSQL database
- No credit card required for signup

### Option 2: Railway.app
- Free tier: $5/month credits (enough for small project)
- Auto-deploys from GitHub
- Simple Docker deployment
- Good performance

### Option 3: Heroku (Free Tier Removed - Not Recommended)
- ❌ Free tier discontinued (Nov 2022)
- Paid plans start at $7/month

### Option 4: Replit (For learning, not production)
- Can deploy but limited resources
- Good for testing

### Option 5: Google Cloud Run (Free tier available)
- 2 million requests/month free
- Only charges when code running
- Need credit card but won't charge

---

## STEP-BY-STEP: DEPLOY TO RENDER.COM (FREE & EASIEST)

### Step 1: Push Code to GitHub
```bash
# Create GitHub account if you don't have one
# Go to https://github.com/signup

# Initialize git in your project
cd E:\TextToSql
git init
git add .
git commit -m "Initial commit: TextToSQL application"

# Create new repository on GitHub
# Go to https://github.com/new
# Name it: texttosql
# Copy the repository URL

# Push to GitHub
git remote add origin https://github.com/YOUR_USERNAME/texttosql.git
git branch -M main
git push -u origin main
```

### Step 2: Sign Up on Render
1. Go to https://render.com
2. Click "Get Started" → "Sign up with GitHub"
3. Authorize Render to access your GitHub

### Step 3: Deploy Backend on Render
1. Click "New +" → "Web Service"
2. Connect your GitHub repository
3. Configure:
   - Name: texttosql-backend
   - Environment: Docker
   - Build Command: (leave empty, uses Dockerfile)
   - Start Command: (leave empty, uses Dockerfile)
4. Add Environment Variables:
   ```
   POSTGRES_DB=texttosql
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=dev_password
   DATABASE_URL=postgresql://...@localhost:5432/texttosql
   SECRET_KEY=your_secret_key_here
   APP_ENV=production
   ```
5. Click "Create Web Service"
6. Wait for deployment (5-10 minutes)

### Step 4: Deploy Frontend on Render
1. Click "New +" → "Static Site"
2. Connect your GitHub repository
3. Configure:
   - Name: texttosql-frontend
   - Build Command: npm run build
   - Publish Directory: dist
4. Click "Create Static Site"
5. Wait for deployment (3-5 minutes)

### Step 5: Deploy Database on Render
1. Click "New +" → "PostgreSQL"
2. Configure:
   - Name: texttosql-db
   - Database: texttosql
   - User: postgres
   - Password: (auto-generated)
3. Click "Create Database"
4. Copy the connection string
5. Update backend environment variable: DATABASE_URL

### Step 6: Update Configuration
1. Get your Render URLs:
   - Backend: https://texttosql-backend.onrender.com
   - Frontend: https://texttosql-frontend.onrender.com

2. Update docker-compose.yml or environment:
   ```
   REACT_APP_API_URL=https://texttosql-backend.onrender.com/api
   VITE_API_URL=https://texttosql-backend.onrender.com/api
   ```

3. Push changes:
   ```bash
   git add .
   git commit -m "Update API URLs for production"
   git push
   ```

4. Render auto-redeploys on push

---

## ALTERNATIVE: DEPLOY TO RAILWAY.APP (FREE WITH $5 CREDITS)

### Step 1: Sign Up
1. Go to https://railway.app
2. Sign up with GitHub
3. Authorize Railway

### Step 2: Create Project
1. Click "New Project"
2. Select "Deploy from GitHub repo"
3. Select your texttosql repository

### Step 3: Add Services
1. Add PostgreSQL:
   - Click "Add Service" → "PostgreSQL"
   
2. Add Backend (Docker):
   - Click "Add Service" → "Docker"
   - Configure root directory
   
3. Add Frontend (Static):
   - Click "Add Service" → "Node"
   - Build command: npm run build

### Step 4: Configure Environment
1. Go to Variables
2. Add:
   ```
   DATABASE_URL=<from PostgreSQL service>
   SECRET_KEY=your_secret_key
   REACT_APP_API_URL=<backend URL>
   ```

### Step 5: Deploy
- Click "Deploy"
- Wait 5-10 minutes
- Get your URLs from dashboard

---

## COMPLETELY FREE: GITHUB + GITHUB PAGES + VERCEL

### Deploy Frontend on Vercel (Free)
1. Go to https://vercel.com
2. Import your GitHub repository
3. Select "frontend" directory
4. Deploy automatically

### Deploy Backend on Render/Railway Free Tier
(Follow steps above)

---

## RECOMMENDED FREE STACK

| Component | Platform | Cost | Features |
|-----------|----------|------|----------|
| Backend | Render | Free | 750 hrs/month, auto-deploy |
| Frontend | Vercel | Free | Automatic deployments, fast CDN |
| Database | Render Postgres | Free | 0.5 GB storage free tier |
| **Total Cost** | **$0/month** | | **Perfect for student projects** |

---

## IMPORTANT NOTES FOR FREE DEPLOYMENT

1. **Free tier limitations:**
   - Services spin down after 15 minutes of inactivity (Render)
   - First request takes 30 seconds to start
   - 750 hours/month per service (enough for one service running 24/7)

2. **To keep services active:**
   - Set up uptime monitoring (free tools like uptimerobot.com)
   - Keep your GitHub repo public
   - Services auto-deploy on every push

3. **Database considerations:**
   - Free PostgreSQL: 0.5 GB storage
   - Enough for development/testing
   - For production: consider upgrading to paid tier ($9/month)

4. **Best practices:**
   - Use GitHub for version control
   - Set up CI/CD for automatic deployments
   - Monitor logs regularly
   - Keep secrets in environment variables (never in code)

---

## QUICK DEPLOYMENT CHECKLIST

- [ ] Create GitHub account
- [ ] Push code to GitHub
- [ ] Sign up on Render.com
- [ ] Deploy backend service
- [ ] Deploy frontend service
- [ ] Deploy PostgreSQL database
- [ ] Update environment variables
- [ ] Test all endpoints
- [ ] Get your live URLs
- [ ] Share with others!

---

## YOUR LIVE URLS (After Deployment)

- Frontend: https://texttosql-frontend.onrender.com
- Backend: https://texttosql-backend.onrender.com
- API Docs: https://texttosql-backend.onrender.com/docs

