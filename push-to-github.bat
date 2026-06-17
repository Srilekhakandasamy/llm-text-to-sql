@echo off
REM LLM-Text-To-SQL GitHub Push Script

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║        LLM-Text-To-SQL - GitHub Push Script               ║
echo ╚════════════════════════════════════════════════════════════╝
echo.

REM Navigate to project directory
cd /d E:\TextToSql

echo Step 1: Configuring Git...
git config --global user.name "Srilekha Kandasamy"
git config --global user.email "srilekha@example.com"

echo Step 2: Initializing Git repository...
git init

echo Step 3: Adding all files...
git add .

echo Step 4: Creating initial commit...
git commit -m "Initial commit: LLM-Text-To-SQL - AI-Powered SQL Query Generator"

echo Step 5: Adding remote repository...
git remote remove origin 2>nul
git remote add origin https://github.com/Srilekhakandasamy/llm-text-to-sql.git

echo Step 6: Renaming branch to main...
git branch -M main

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║  IMPORTANT: GitHub Authentication Required               ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo When prompted for credentials, enter:
echo   - Username: Srilekhakandasamy
echo   - Password: Use a Personal Access Token (not your password)
echo.
echo To create a Personal Access Token:
echo   1. Go to: https://github.com/settings/tokens
echo   2. Click "Generate new token"
echo   3. Select scopes: repo, workflow
echo   4. Copy the token
echo   5. Paste it when prompted for password
echo.
pause

echo Step 7: Pushing code to GitHub...
git push -u origin main

echo.
echo ╔════════════════════════════════════════════════════════════╗
echo ║           Push Complete!                                  ║
echo ╚════════════════════════════════════════════════════════════╝
echo.
echo Your code is now on GitHub!
echo Repository: https://github.com/Srilekhakandasamy/llm-text-to-sql
echo.
echo Next step: Deploy on Render.com
echo   1. Go to https://render.com
echo   2. Sign up with GitHub
echo   3. Follow the deployment guide
echo.
pause
