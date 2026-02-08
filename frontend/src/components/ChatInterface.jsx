import { useState, useRef, useEffect } from 'react';
import { useAuth } from '../context/authContext';
import ApiService from '../services/api';

const ChatInterface = ({ onConversationChange, initialConversationId = null, onTasksUpdated = null }) => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState(initialConversationId);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);
  const { user } = useAuth();

  // Ensure user ID is available before making API calls
  const getUserId = () => {
    if (!user) {
      return null;
    }
    // Try multiple possible user ID properties
    return user.id || user.user_id || user.email; // fallback to email if needed
  };

  // Load conversation if an initial conversation ID is provided
  useEffect(() => {
    if (initialConversationId && user) {
      loadConversation(initialConversationId);
    }
  }, [initialConversationId, user, getUserId]);

  const loadConversation = async (convId) => {
    if (!user) return;

    try {
      setIsLoading(true);
      const userId = getUserId();
      if (!userId) {
        throw new Error('User not authenticated. Please log in again.');
      }

      // Validate that userId looks like a UUID (contains hyphens in the right places)
      const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
      if (!uuidRegex.test(userId)) {
        console.warn('User ID does not appear to be a valid UUID format:', userId);
      }

      const data = await ApiService.getConversationMessages(userId, convId);

      setConversationId(data.id);
      setMessages(data.messages.map(msg => ({
        id: msg.id,
        role: msg.role,
        content: msg.content,
        toolCalls: msg.tool_calls,
        timestamp: msg.created_at,
      })));
    } catch (error) {
      console.error('Error loading conversation:', error);
      const errorMessage = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: 'Sorry, I encountered an error loading the conversation. Starting a new chat.',
        isError: true,
        timestamp: new Date().toISOString(),
      };
      setMessages([errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading || !user) return;

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: inputMessage,
      timestamp: new Date().toISOString(),
    };

    // Add user message to UI immediately
    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      // Get user ID and validate it
      const userId = getUserId();
      if (!userId) {
        throw new Error('User not authenticated. Please log in again.');
      }

      // Validate that userId looks like a UUID (contains hyphens in the right places)
      const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
      if (!uuidRegex.test(userId)) {
        console.warn('User ID does not appear to be a valid UUID format:', userId);
        // Optionally try to get user info from the backend to validate
      }

      // Call the backend API using ApiService
      const data = await ApiService.sendMessage(userId, inputMessage, conversationId);

      // Update conversation ID if new conversation was created
      if (data.conversation_id && !conversationId) {
        setConversationId(data.conversation_id);
        if (onConversationChange) {
          onConversationChange(data.conversation_id);
        }
      }

      // Add assistant response
      const assistantMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: data.response,
        toolCalls: data.tool_calls,
        timestamp: new Date().toISOString(),
      };

      setMessages(prev => [...prev, assistantMessage]);

      // Check if any tool calls were made that affect tasks and trigger refresh
      if (data.tool_calls && Array.isArray(data.tool_calls)) {
        const hasTaskRelatedToolCall = data.tool_calls.some(toolCall =>
          ['add_task', 'update_task', 'complete_task', 'delete_task'].includes(toolCall.tool_name)
        );

        if (hasTaskRelatedToolCall && typeof onTasksUpdated === 'function') {
          // Wait a moment for the backend to process the changes, then trigger refresh
          setTimeout(() => {
            onTasksUpdated();
          }, 500);
        }
      }
    } catch (error) {
      console.error('Error sending message:', error);

      // Add error message to UI
      const errorMessage = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: error.message || 'Sorry, I encountered an error processing your request. Please try again.',
        isError: true,
        timestamp: new Date().toISOString(),
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const clearConversation = () => {
    setMessages([]);
    setConversationId(null);
    if (onConversationChange) {
      onConversationChange(null);
    }
  };

  return (
    <div className="chat-interface flex flex-col h-full w-full max-w-4xl mx-auto border border-gray-200 rounded-t-lg shadow-sm overflow-hidden bg-gradient-to-b from-blue-50 to-gray-100 flex-grow min-h-[500px]">
      {/* Chat Header */}
      <div className="bg-gradient-to-r from-blue-600 to-indigo-600 text-white p-3 flex justify-between items-center">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-white bg-opacity-20 rounded-full flex items-center justify-center">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
            </svg>
          </div>
          <div>
            <h2 className="text-sm font-semibold">AI Todo Assistant</h2>
            <p className="text-xs opacity-80">Online</p>
          </div>
        </div>
        <button
          onClick={clearConversation}
          className="px-3 py-1 bg-white bg-opacity-20 hover:bg-opacity-30 rounded text-xs transition-colors flex items-center gap-1"
        >
          <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
          </svg>
          <span>New Chat</span>
        </button>
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 bg-gradient-to-b from-blue-50 via-white to-blue-50 flex-grow" style={{ minHeight: '350px' }}>
        <div className="flex justify-center mb-2">
          <div className="bg-gray-200 text-gray-600 text-xs px-3 py-1 rounded-full">
            Today
          </div>
        </div>

        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center text-gray-600">
            <div className="mb-4">
              <div className="w-14 h-14 bg-gradient-to-r from-blue-100 to-indigo-100 rounded-full mx-auto flex items-center justify-center">
                <svg className="w-7 h-7 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
              </div>
            </div>
            <h3 className="text-lg font-medium text-gray-800 mb-2">How can I help you today?</h3>
            <p className="text-sm text-gray-600 mb-4 max-w-xs">Start a conversation to manage your tasks</p>

            <div className="grid grid-cols-1 gap-2 max-w-md w-full">
              <button
                onClick={() => setInputMessage("Add: Buy groceries")}
                className="bg-white hover:bg-gray-50 p-3 rounded-lg text-sm text-left transition-colors border border-gray-200 shadow-sm"
              >
                <div className="font-medium text-blue-700">Add a task</div>
                <div className="text-gray-600 text-xs mt-1">"Add: Buy groceries"</div>
              </button>
              <button
                onClick={() => setInputMessage("Show my tasks")}
                className="bg-white hover:bg-gray-50 p-3 rounded-lg text-sm text-left transition-colors border border-gray-200 shadow-sm"
              >
                <div className="font-medium text-blue-700">View tasks</div>
                <div className="text-gray-600 text-xs mt-1">"Show my tasks"</div>
              </button>
              <button
                onClick={() => setInputMessage("Complete task 1")}
                className="bg-white hover:bg-gray-50 p-3 rounded-lg text-sm text-left transition-colors border border-gray-200 shadow-sm"
              >
                <div className="font-medium text-blue-700">Complete task</div>
                <div className="text-gray-600 text-xs mt-1">"Complete task 1"</div>
              </button>
            </div>
          </div>
        ) : (
          messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div className="flex items-start gap-2 max-w-[85%]">
                {message.role !== 'user' && !message.isError && (
                  <div className="w-8 h-8 bg-gradient-to-r from-blue-100 to-indigo-100 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                    <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                    </svg>
                  </div>
                )}
                {message.role === 'user' && (
                  <div className="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                    <svg className="w-4 h-4 text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                    </svg>
                  </div>
                )}

                <div
                  className={`rounded-2xl px-4 py-3 text-sm ${
                    message.role === 'user'
                      ? 'bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-br-sm'
                      : message.isError
                        ? 'bg-red-100 text-red-800 border border-red-200 rounded-bl-sm'
                        : 'bg-white text-gray-800 border border-gray-200 rounded-bl-sm shadow-sm'
                  }`}
                >
                  <div className="whitespace-pre-wrap break-words leading-relaxed">
                    {message.content}
                  </div>
                  {message.toolCalls && message.toolCalls.length > 0 && (
                    <div className="mt-2 pt-2 border-t border-gray-200 border-opacity-30">
                      <small className="text-xs opacity-75 flex items-center gap-1">
                        <svg className="w-3 h-3 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                        </svg>
                        <span>Used: {message.toolCalls.map(tc => tc.tool_name).join(', ')}</span>
                      </small>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
        {isLoading && (
          <div className="flex justify-start">
            <div className="flex items-start gap-2 max-w-[85%]">
              <div className="w-8 h-8 bg-gradient-to-r from-blue-100 to-indigo-100 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
              </div>
              <div className="bg-white text-gray-800 rounded-2xl px-4 py-3 border border-gray-200 rounded-bl-sm shadow-sm">
                <div className="flex items-center gap-2">
                  <div className="flex space-x-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                  </div>
                  <span className="text-sm text-gray-500">typing...</span>
                </div>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-200 p-4 bg-white">
        <div className="flex gap-3">
          <div className="flex-1 relative">
            <textarea
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message here..."
              disabled={isLoading}
              rows={inputMessage ? Math.min(Math.max(inputMessage.split('\n').length, 2), 6) : 2}
              className="w-full border border-gray-300 rounded-xl px-4 py-3 text-base resize-none focus:outline-none focus:ring-2 focus:ring-blue-300 focus:border-blue-400 min-h-[80px] max-h-48 shadow-sm transition-all duration-200"
              style={{ fontFamily: 'inherit' }}
            />
            <div className="absolute right-3 top-2 text-xs text-gray-400">
              {inputMessage.length}/1000
            </div>
          </div>
          <button
            onClick={sendMessage}
            disabled={!inputMessage.trim() || isLoading}
            className={`w-12 h-12 rounded-full flex items-center justify-center transition-all duration-200 ${
              !inputMessage.trim() || isLoading
                ? 'bg-gray-300 cursor-not-allowed text-gray-500'
                : 'bg-gradient-to-r from-blue-500 to-blue-600 hover:from-blue-600 hover:to-blue-700 text-white shadow-lg hover:shadow-xl transform hover:scale-105'
            }`}
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
            </svg>
          </button>
        </div>
        <div className="flex gap-2 mt-2 text-xs text-gray-500">
          <span>Press Enter to send</span>
          <span>•</span>
          <span>Shift+Enter for new line</span>
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;