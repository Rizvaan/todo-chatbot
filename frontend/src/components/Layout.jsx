import React from 'react';
import Head from 'next/head';

const Layout = ({ children, title = 'Todo App' }) => {
  return (
    <>
      <Head>
        <title>{title}</title>
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <style jsx global>{`
          * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
          }

          body {
            font-family: -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Oxygen,
              Ubuntu, Cantarell, Open Sans, Helvetica Neue, sans-serif;
            background-color: #f5f5f5;
            color: #333;
            line-height: 1.6;
          }

          .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
          }

          /* Responsive design */
          @media (max-width: 768px) {
            .container {
              padding: 10px;
            }
          }

          /* Button styles */
          .btn {
            display: inline-block;
            padding: 10px 20px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
            text-decoration: none;
            transition: background-color 0.3s;
          }

          .btn-primary {
            background-color: #0070f3;
            color: white;
          }

          .btn-primary:hover {
            background-color: #0060cc;
          }

          .btn-secondary {
            background-color: #6c757d;
            color: white;
          }

          .btn-secondary:hover {
            background-color: #5a6268;
          }

          /* Form styles */
          .form-group {
            margin-bottom: 15px;
          }

          .form-control {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 16px;
          }

          /* Todo list styles */
          .todo-list {
            list-style-type: none;
            margin-top: 20px;
          }

          .todo-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px;
            margin-bottom: 10px;
            background-color: white;
            border-radius: 4px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
          }

          .todo-content {
            display: flex;
            align-items: center;
            flex-grow: 1;
          }

          .todo-content input[type="checkbox"] {
            margin-right: 10px;
          }

          .completed-text {
            text-decoration: line-through;
            color: #888;
          }

          .completed .todo-content span {
            text-decoration: line-through;
            color: #888;
          }

          /* Header styles */
          header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
            padding-bottom: 10px;
            border-bottom: 1px solid #eee;
          }

          @media (max-width: 768px) {
            header {
              flex-direction: column;
              align-items: flex-start;
            }

            header div {
              margin-top: 10px;
              width: 100%;
              display: flex;
              justify-content: space-between;
            }
          }
        `}</style>
      </Head>
      <div className="layout">
        {children}
      </div>
    </>
  );
};

export default Layout;