# How to Fix AI Chatbot Task Creation Issue

## Problem
The AI assistant says it's adding tasks but they don't appear in the task list. This happens because the backend API server isn't running properly, so the AI can't communicate with the database to save tasks.

## Solution Steps

### Step 1: Ensure Backend Server is Running
1. Open a **new** command prompt/terminal window
2. Navigate to the backend directory: `cd D:\Phase 3 Chatbot\backend`
3. Start the backend server: `uvicorn main:app --reload --port 8000`
4. Keep this terminal window open - the server must remain running

### Step 2: Verify Backend is Working
- Open browser to: `http://localhost:8000/health`
- Should return: `{"status": "healthy"}`

### Step 3: Start Frontend (if not already running)
1. Open another terminal window
2. Navigate to: `cd D:\Phase 3 Chatbot\frontend`
3. Run: `npm run dev`
4. Access app at: `http://localhost:3000`

### Step 4: Proper Authentication Flow
1. Register a new account or log in with existing credentials
2. Ensure the login is successful (check that you can see the todo list)
3. Navigate to the Todo page (should show both todo list and AI chat)

### Step 5: Test AI Task Creation
1. In the AI chat, type: "Add task: Test AI task creation"
2. Wait for AI response confirming task creation
3. Check the todo list - the task should now appear

### Step 6: Verify Database Connection
If tasks still don't appear, verify:
- Database is properly connected (check backend logs for database errors)
- User authentication is working (check that auth token is present in localStorage)
- API calls are reaching the backend (check browser DevTools Network tab)

## Additional Troubleshooting
- Check that your OpenAI API key in `backend/.env` is valid
- Ensure both frontend and backend servers are running simultaneously
- Clear browser cache and try again
- Check browser console for JavaScript errors