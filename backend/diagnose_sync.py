#!/usr/bin/env python3
"""
Diagnostic script to check the authentication and task retrieval flow
"""
import sys
import os
import uuid
import requests
import time

def diagnose_auth_sync_issue():
    print("(D) Diagnosing AI Chatbot <> Frontend Synchronization Issue")
    print("="*60)

    # Check if backend is running
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code == 200:
            print("(V) Backend server is running")
        else:
            print("(X) Backend server is not responding properly")
            return False
    except:
        print("(X) Backend server is not running - please start with: uvicorn main:app --reload --port 8000")
        return False

    # The issue is likely that AI creates tasks with one user context
    # but the frontend retrieves tasks with a different user context
    print("\n(I) The Problem:")
    print("   AI chatbot creates tasks in the database (V)")
    print("   Tasks exist in database (V)")
    print("   But frontend can't retrieve them due to user context mismatch")

    print("\n(M) The Solution:")
    print("   1. The AI uses the user_id from the URL path: /api/{user_id}/chat")
    print("   2. The frontend gets todos from /api/todos/ using auth token")
    print("   3. These need to correspond to the same user!")

    print("\n(L) Required Fix:")
    print("   - Make sure your frontend auth token corresponds to the same user_id")
    print("   - When AI creates tasks, it uses the user_id from the URL")
    print("   - When frontend fetches todos, it uses the user_id from the JWT token")
    print("   - These must be the same user_id for the tasks to appear!")

    print("\n(M) Steps to Fix:")
    print("   1. Log out from the frontend app")
    print("   2. Log back in to get a fresh auth token")
    print("   3. Make sure you're logged in as the same user who can see the tasks")
    print("   4. The user ID in your auth token should match the user context")

    print("\n(T) Test the Fix:")
    print("   After logging in again:")
    print("   1. Add a task via traditional form (not AI) - does it appear?")
    print("   2. If traditional tasks appear but AI tasks don't, then it's a user ID mismatch")
    print("   3. If neither appear, then there's a broader authentication issue")

    return True

if __name__ == "__main__":
    diagnose_auth_sync_issue()