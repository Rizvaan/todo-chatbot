@echo off
title AI Chatbot Setup Guide

echo ===========================================
echo Setting up AI Chatbot Application
echo ===========================================

echo.
echo Step 1: Checking backend server status...
netstat -an | find ":8000 " >nul
if %errorlevel% == 0 (
  echo ❌ Backend server is already running on port 8000
  echo    Kill it first with: net stop or taskkill /PID [process_id] /F
) else (
  echo ✅ Backend port 8000 is free
)

echo.
echo Step 2: Checking frontend server status...
netstat -an | find ":3000 " >nul
if %errorlevel% == 0 (
  echo ❌ Frontend server is already running on port 3000
  echo    Kill it first with: net stop or taskkill /PID [process_id] /F
) else (
  echo ✅ Frontend port 3000 is free
)

echo.
echo Step 3: Starting the servers...
echo.
echo To start the backend server, run in a new terminal:
echo   cd backend && uvicorn main:app --reload --port 8000
echo.
echo To start the frontend server, run in another terminal:
echo   cd frontend && npm run dev
echo.

echo Step 4: Testing the AI functionality...
echo After both servers are running:
echo 1. Go to http://localhost:3000
echo 2. Register/login to your account
echo 3. Navigate to the Todo page
echo 4. Use the AI chat to add tasks with commands like:
echo    - "Add task: Buy groceries"
echo    - "Create a task to call mom"
echo 5. The tasks should appear in your todo list
echo.

echo Troubleshooting tips:
echo - Make sure your OpenAI API key is valid in backend/.env
echo - Both servers must be running simultaneously
echo - Check browser console for any errors
echo - Verify that the user is properly authenticated
echo.
pause