import { createContext, useContext, useEffect, useState } from 'react';
import { useRouter } from 'next/router';
import ApiService from '../services/api';

const AuthContext = createContext();

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  useEffect(() => {
    // Check if user is logged in on initial load
    const storedUser = localStorage.getItem('user');
    if (storedUser) {
      try {
        setUser(JSON.parse(storedUser));
      } catch (error) {
        console.error('Failed to parse user data', error);
        localStorage.removeItem('user');
        localStorage.removeItem('auth_token');
      }
    }
    setLoading(false);
  }, []);

  const login = async (email, password) => {
    try {
      const data = await ApiService.login({ email, password });

      if (data.access_token) {
        // Store user info and token
        const userInfo = {
          id: data.user_id || data.user?.id || data.user?.user_id, // Handle multiple possible formats
          email: data.email || data.user?.email,
          user_id: data.user_id || data.user?.id || data.user?.user_id // Keep for backward compatibility
        };
        localStorage.setItem('user', JSON.stringify(userInfo));
        setUser(userInfo);
        return { success: true, user: userInfo };
      } else {
        return { success: false, error: 'Login failed - no token received' };
      }
    } catch (error) {
      return { success: false, error: error.message || 'An error occurred during login' };
    }
  };

  const logout = () => {
    localStorage.removeItem('user');
    localStorage.removeItem('auth_token');
    setUser(null);
    router.push('/signin');
  };

  const register = async (email, password) => {
    try {
      const data = await ApiService.register({ email, password });

      return { success: true, user: data };
    } catch (error) {
      return { success: false, error: error.message || 'Registration failed' };
    }
  };

  const value = {
    user,
    login,
    logout,
    register,
    loading,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}