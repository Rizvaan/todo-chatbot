import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Head from 'next/head';
import Layout from '../components/Layout';
import ChatInterface from '../components/ChatInterface';
import { useAuth } from '../context/authContext';

export default function ChatPage() {
  const router = useRouter();
  const { user, loading } = useAuth();
  const [initialConversationId, setInitialConversationId] = useState(null);

  useEffect(() => {
    if (!loading) {
      if (!user) {
        router.push('/signin');
      }
    }
  }, [user, loading, router]);

  if (loading) {
    return (
      <Layout title="AI Chat - Todo App">
        <div className="flex items-center justify-center min-h-screen">
          <div className="text-center">
            <div className="w-16 h-16 bg-gradient-to-r from-blue-600 to-blue-500 rounded-full mx-auto mb-4 animate-spin flex items-center justify-center">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
            </div>
            <p className="text-gray-600">Loading chat...</p>
          </div>
        </div>
      </Layout>
    );
  }

  if (!user) {
    return null; // Redirect happens in useEffect
  }

  return (
    <Layout title="AI Chat - Todo App">
      <div className="min-h-screen bg-gray-50">
        <div className="container mx-auto px-4 py-4 max-w-4xl">
          <div className="text-center mb-4 fade-in">
            <h1 className="text-xl sm:text-2xl font-bold text-gray-800 mb-1">AI Todo Assistant</h1>
            <p className="text-sm text-gray-600">Manage your tasks with AI assistance</p>
          </div>

          <div className="bg-white rounded-lg border border-gray-200 shadow-sm">
            <ChatInterface
              initialConversationId={initialConversationId}
              onConversationChange={setInitialConversationId}
            />
          </div>

          <div className="mt-4 text-center text-xs text-gray-500">
            <p>Powered by AI • Conversations are secure</p>
          </div>
        </div>
      </div>
    </Layout>
  );
}