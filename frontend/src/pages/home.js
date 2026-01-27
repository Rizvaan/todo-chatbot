import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Head from 'next/head';
import Link from 'next/link';
import Layout from '../components/Layout';
import { useAuth } from '../context/authContext';

export default function HomePage() {
  const router = useRouter();
  const { user } = useAuth();
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Simulate loading state
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  const handleGetStarted = () => {
    if (user) {
      router.push('/');
    } else {
      router.push('/signin');
    }
  };

  if (isLoading) {
    return (
      <Layout title="Home - Todo App">
        <div className="flex items-center justify-center min-h-screen">
          <div className="text-center">
            <div className="w-16 h-16 bg-gradient-to-r from-blue-600 to-blue-500 rounded-full mx-auto mb-4 animate-pulse flex items-center justify-center">
              <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 002 2h2m-6 12h8a2 2 0 002-2v-6a2 2 0 00-2-2H9v8z" />
              </svg>
            </div>
            <p className="text-gray-600">Loading...</p>
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout title="Home - Todo App">
      <div className="min-h-screen">
        {/* Hero Section */}
        <section className="relative overflow-hidden hero-section">
          <div className="absolute inset-0 bg-gradient-to-br from-blue-50 via-white to-indigo-50"></div>
          <div className="relative responsive-container py-20">
            <div className="max-w-4xl mx-auto text-center">
              <div className="app-icon">
                <svg className="icon-svg" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 002 2h2m-6 12h8a2 2 0 002-2v-6a2 2 0 00-2-2H9v8z" />
                </svg>
              </div>

              <h1 className="hero-title-responsive">
                Manage Your Tasks
                <span className="hero-gradient-text-responsive">
                  Effortlessly
                </span>
              </h1>

              <p className="text-xl-responsive">
                A beautiful and intuitive todo app that helps you stay organized,
                boost productivity, and achieve your goals with ease.
              </p>

              <div className="buttons-container">
                <button
                  onClick={handleGetStarted}
                  className="btn btn-primary button-responsive"
                >
                  {user ? 'Go to Dashboard' : 'Get Started'}
                </button>

                {!user && (
                  <button
                    onClick={() => router.push('/signin')}
                    className="btn btn-outline button-responsive"
                  >
                    Sign In
                  </button>
                )}
              </div>
            </div>
          </div>
        </section>

        {/* Features Section */}
        <section className="py-20 bg-white features-section">
          <div className="responsive-container">
            <div className="text-center mb-16">
              <h2 className="section-title">
                Powerful Features
              </h2>
              <p className="section-subtitle">
                Everything you need to manage your tasks efficiently
              </p>
            </div>

            <div className="features-grid">
              <div className="feature-card">
                <div className="feature-icon">
                  <svg className="feature-icon-svg" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                </div>
                <h3 className="feature-title">Smart Organization</h3>
                <p className="feature-description">
                  Organize your tasks with due dates, descriptions, and priority levels
                  to stay on top of your schedule.
                </p>
              </div>

              <div className="feature-card">
                <div className="feature-icon">
                  <svg className="feature-icon-svg" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" />
                  </svg>
                </div>
                <h3 className="feature-title">Secure Access</h3>
                <p className="feature-description">
                  Your data is protected with secure authentication and encrypted storage,
                  keeping your tasks private and safe.
                </p>
              </div>

              <div className="feature-card">
                <div className="feature-icon">
                  <svg className="feature-icon-svg" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </div>
                <h3 className="feature-title">Lightning Fast</h3>
                <p className="feature-description">
                  Experience blazing-fast performance with our optimized interface
                  that responds instantly to your actions.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* CTA Section */}
        <section className="py-20 bg-gradient-to-r from-blue-600 to-blue-700 cta-section">
          <div className="responsive-container text-center">
            <h2 className="cta-title">
              Ready to Transform Your Productivity?
            </h2>
            <p className="cta-subtitle">
              Join thousands of users who have revolutionized their task management with our app.
            </p>
            <button
              onClick={handleGetStarted}
              className="btn btn-primary cta-button"
            >
              {user ? 'Start Managing Tasks' : 'Create Free Account'}
            </button>
          </div>
        </section>
      </div>
    </Layout>
  );
}