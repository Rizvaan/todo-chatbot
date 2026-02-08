import React from 'react';
import Head from 'next/head';
import Link from 'next/link';
import { useAuth } from '../context/authContext';

const Layout = ({ children, title = 'Todo App' }) => {
  const { user, logout, loading } = useAuth();

  return (
    <>
      <Head>
        <title>{title}</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>
      <div className="layout">
        <header className="header">
          <div className="container header-content">
            <Link href="/" className="logo-link">
              <svg className="logo-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 002 2h2m-6 12h8a2 2 0 002-2v-6a2 2 0 00-2-2H9v8z" />
              </svg>
            </Link>

            {!loading && (
              <nav className="flex items-center gap-4">
                {user ? (
                  <>
                    <Link href="/todo" className="text-gray-700 hover:text-blue-600 transition-colors">
                      Todo List
                    </Link>
                    <Link href="/chat" className="text-gray-700 hover:text-blue-600 transition-colors">
                      AI Assistant
                    </Link>
                    <div className="flex items-center gap-2 ml-4">
                      <span className="text-sm text-gray-600">
                        Welcome, {user.email?.split('@')[0]}!
                      </span>
                      <button
                        onClick={logout}
                        className="btn btn-outline text-sm px-3 py-1"
                      >
                        Logout
                      </button>
                    </div>
                  </>
                ) : (
                  <>
                    <Link href="/signin" className="btn btn-outline">
                      Sign In
                    </Link>
                    <Link href="/signup" className="btn btn-primary">
                      Sign Up
                    </Link>
                  </>
                )}
              </nav>
            )}
          </div>
        </header>
        <main className="container">
          {children}
        </main>
      </div>
    </>
  );
};

export default Layout;