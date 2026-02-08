const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api';

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
  }

  // Generic request method
  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;

    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    // Add auth token if available
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    try {
      const response = await fetch(url, config);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`API request failed: ${endpoint}`, error);
      // Provide a more user-friendly error message
      if (error.name === 'TypeError' && error.message.includes('fetch')) {
        throw new Error('Network error: Unable to connect to the server. Please make sure the backend server is running on http://localhost:8000/api');
      }
      throw error;
    }
  }

  // Authentication methods
  async register(userData) {
    try {
      return this.request('/auth/register', {
        method: 'POST',
        body: JSON.stringify(userData),
      });
    } catch (error) {
      if (error.message.includes('fetch')) {
        throw new Error('Network error: Unable to connect to the server. Please make sure the backend server is running on http://localhost:8000/api');
      }
      throw error;
    }
  }

  async login(credentials) {
    // First, check if the server is reachable before attempting login
    try {
      const healthResponse = await fetch(`${this.baseURL.replace('/api', '')}/health`);
      if (!healthResponse.ok) {
        console.warn('Health check failed, but continuing with login...');
      }
    } catch (healthError) {
      console.warn('Server health check failed, but continuing with login...');
    }

    // Login doesn't use the generic request method because it doesn't require auth header initially
    // Try multiple approaches for maximum compatibility

    // Approach 1: Query parameters (original approach)
    try {
      const url = `${this.baseURL}/auth/login?email=${encodeURIComponent(credentials.email)}&password=${encodeURIComponent(credentials.password)}`;

      const response = await fetch(url, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      // Store the token for future requests
      if (data.access_token) {
        localStorage.setItem('auth_token', data.access_token);
      }

      return data;
    } catch (firstError) {
      console.warn('Query parameter login failed, trying alternative approaches...', firstError);

      // Approach 2: POST body with different content-type
      try {
        const response = await fetch(`${this.baseURL}/auth/login`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            email: credentials.email,
            password: credentials.password
          }),
        });

        if (!response.ok) {
          const errorData = await response.json().catch(() => ({}));
          throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }

        const data = await response.json();

        // Store the token for future requests
        if (data.access_token) {
          localStorage.setItem('auth_token', data.access_token);
        }

        return data;
      } catch (secondError) {
        // Approach 3: Try with form data (some backends expect this)
        try {
          const formData = new URLSearchParams();
          formData.append('email', credentials.email);
          formData.append('password', credentials.password);

          const response = await fetch(`${this.baseURL}/auth/login`, {
            method: 'POST',
            headers: {
              'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: formData.toString(),
          });

          if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
          }

          const data = await response.json();

          // Store the token for future requests
          if (data.access_token) {
            localStorage.setItem('auth_token', data.access_token);
          }

          return data;
        } catch (thirdError) {
          console.error('All login approaches failed:', firstError, secondError, thirdError);

          // Provide a comprehensive error message
          let errorMessage = 'Unable to connect to the authentication server.';

          // Check for specific error types
          if ((firstError.name === 'TypeError' && firstError.message.includes('fetch')) ||
              (secondError.name === 'TypeError' && secondError.message.includes('fetch')) ||
              (thirdError.name === 'TypeError' && thirdError.message.includes('fetch'))) {
            errorMessage = 'Network error: Unable to connect to the server. Please make sure the backend server is running on http://localhost:8000/api';
          }

          // Give a more user-friendly error message
          if (firstError.message.includes('fetch') || secondError.message.includes('fetch') || thirdError.message.includes('fetch')) {
            throw new Error('❌ Server Connection Error: The backend server is not accessible.\n\n💡 Please follow these steps:\n1. Open a terminal and navigate to the backend folder\n2. Run: "uvicorn main:app --reload --port 8000"\n3. Wait for the server to start completely\n4. Then try logging in again');
          }

          throw new Error(errorMessage);
        }
      }
    }
  }

  // Todo methods
  async getTodos() {
    return this.request('/todos/');
  }

  async createTodo(todoData) {
    return this.request('/todos/', {
      method: 'POST',
      body: JSON.stringify(todoData),
    });
  }

  async updateTodo(id, todoData) {
    return this.request(`/todos/${id}`, {
      method: 'PUT',
      body: JSON.stringify(todoData),
    });
  }

  async deleteTodo(id) {
    return this.request(`/todos/${id}`, {
      method: 'DELETE',
    });
  }

  async getTodo(id) {
    return this.request(`/todos/${id}`);
  }

  // Chat methods
  async sendMessage(userId, message, conversationId = null) {
    try {
      const response = await fetch(`${this.baseURL}/${userId}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...this.getAuthHeaders(),
        },
        body: JSON.stringify({
          message: message,
          conversation_id: conversationId
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Chat API error:', error);
      throw error;
    }
  }

  async getUserConversations(userId) {
    try {
      const response = await fetch(`${this.baseURL}/${userId}/conversations`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          ...this.getAuthHeaders(),
        },
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Get conversations API error:', error);
      throw error;
    }
  }

  async getConversationMessages(userId, conversationId) {
    try {
      const response = await fetch(`${this.baseURL}/${userId}/conversations/${conversationId}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          ...this.getAuthHeaders(),
        },
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('Get conversation messages API error:', error);
      throw error;
    }
  }

  // Helper method to get auth headers
  getAuthHeaders() {
    const headers = {};
    const token = localStorage.getItem('auth_token');
    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
    return headers;
  }
}

export default new ApiService();