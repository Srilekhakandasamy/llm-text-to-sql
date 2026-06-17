#!/bin/bash

# TextToSQL - Free Deployment Setup Script
# This script helps you deploy to Render.com (free tier)

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     TextToSQL - Free Deployment Setup (Render.com)        ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Step 1: GitHub Setup
echo "STEP 1: GitHub Setup"
echo "=================================================="
echo ""
echo "1. Create a GitHub account if you don't have one:"
echo "   → https://github.com/signup"
echo ""
echo "2. Create a new repository:"
echo "   → Name: texttosql"
echo "   → Public (required for free deployment)"
echo "   → Copy the repository URL"
echo ""
read -p "Press Enter after creating the GitHub repository..."

# Step 2: Initialize Git
echo ""
echo "STEP 2: Pushing Code to GitHub"
echo "=================================================="
echo ""

cd "$(dirname "$0")"

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "Initializing git repository..."
    git init
    git add .
    git commit -m "Initial commit: TextToSQL application"
else
    echo "Git repository already initialized"
fi

echo ""
echo "3. Copy your GitHub repository URL from:"
echo "   → https://github.com/YOUR_USERNAME/texttosql"
echo ""
read -p "Enter your GitHub repository URL: " REPO_URL

git remote remove origin 2>/dev/null
git remote add origin "$REPO_URL"
git branch -M main

echo ""
echo "Pushing code to GitHub..."
git push -u origin main

echo ""
echo "✓ Code pushed to GitHub!"
echo ""

# Step 3: Render Setup
echo "STEP 3: Deploy on Render.com"
echo "=================================================="
echo ""
echo "1. Go to https://render.com"
echo "2. Sign up with your GitHub account"
echo "3. Create new services:"
echo ""
echo "   a) PostgreSQL Database:"
echo "      - Name: texttosql-db"
echo "      - Database name: texttosql"
echo "      - Save connection string"
echo ""
echo "   b) Backend Service (Docker):"
echo "      - Name: texttosql-backend"
echo "      - Connect to GitHub repository"
echo "      - Root directory: backend"
echo "      - Environment: Docker"
echo "      - Add environment variable:"
echo "        DATABASE_URL=<from PostgreSQL service>"
echo ""
echo "   c) Frontend Service (Static):"
echo "      - Name: texttosql-frontend"
echo "      - Connect to GitHub repository"
echo "      - Build command: npm run build"
echo "      - Publish directory: dist"
echo ""
echo "4. Update environment variables after services are created"
echo ""

read -p "Press Enter after deploying on Render.com..."

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║           DEPLOYMENT COMPLETE!                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "Your application is now live on Render.com!"
echo ""
echo "Next steps:"
echo "1. Wait 5-10 minutes for services to fully deploy"
echo "2. Check service status on render.com dashboard"
echo "3. Get your live URLs from the dashboard"
echo "4. Test your application"
echo "5. Share with others!"
echo ""
echo "Documentation:"
echo "- Deployment Guide: ./FREE_DEPLOYMENT.md"
echo "- Full Guide: ./DEPLOYMENT_GUIDE.md"
echo "- README: ./README.md"
echo ""
