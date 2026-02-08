import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Head from 'next/head';
import { useAuth } from '../context/authContext';
import Layout from '../components/Layout';
import TodoList from '../components/TodoList';
import AddTodoForm from '../components/AddTodoForm';
import EditTodoModal from '../components/EditTodoModal';
import ChatInterface from '../components/ChatInterface';
import ApiService from '../services/api';

export default function TodoPage() {
  const [todos, setTodos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [editingTodo, setEditingTodo] = useState(null);

  const router = useRouter();
  const { user, logout } = useAuth();

  useEffect(() => {
    if (!user) {
      router.push('/signin');
      return;
    }

    fetchTodos();
  }, [user, router]);

  const fetchTodos = async () => {
    try {
      setLoading(true);
      const data = await ApiService.getTodos();
      setTodos(data);
    } catch (err) {
      setError('An error occurred while fetching todos');
      console.error('Fetch todos error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddTodo = async (todoData) => {
    try {
      const newTodoItem = await ApiService.createTodo(todoData);
      setTodos([...todos, newTodoItem]);
      setError('');
    } catch (err) {
      setError(err.message || 'Failed to add todo');
      console.error('Add todo error:', err);
    }
  };

  const toggleTodo = async (todoId, currentCompleted) => {
    try {
      const updatedTodo = await ApiService.updateTodo(todoId, { completed: !currentCompleted });
      setTodos(todos.map(todo =>
        todo.id === todoId ? updatedTodo : todo
      ));
    } catch (err) {
      setError(err.message || 'Failed to update todo');
      console.error('Toggle todo error:', err);
    }
  };

  const deleteTodo = async (todoId) => {
    if (!window.confirm('Are you sure you want to delete this todo?')) {
      return;
    }

    try {
      await ApiService.deleteTodo(todoId);
      setTodos(todos.filter(todo => todo.id !== todoId));
    } catch (err) {
      setError(err.message || 'Failed to delete todo');
      console.error('Delete todo error:', err);
    }
  };

  const handleEditTodo = (todo) => {
    setEditingTodo(todo);
  };

  const handleSaveEdit = async (updatedTodo) => {
    try {
      const savedTodo = await ApiService.updateTodo(updatedTodo.id, {
        title: updatedTodo.title,
        description: updatedTodo.description,
        dueDateTime: updatedTodo.dueDateTime
      });

      setTodos(todos.map(todo =>
        todo.id === savedTodo.id ? savedTodo : todo
      ));

      setEditingTodo(null);
      setError('');
    } catch (err) {
      setError(err.message || 'Failed to update todo');
      console.error('Save edit error:', err);
    }
  };

  const handleCloseModal = () => {
    setEditingTodo(null);
  };

  if (loading) {
    return (
      <Layout>
        <div className="todo-app-container text-center">
          <div className="spinner mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading todos...</p>
        </div>
      </Layout>
    );
  }

  return (
    <Layout title="Todo List">
      <div className="todo-app-container">
        <div className="todo-header fade-in">
          <h1 className="todo-title">Todo List</h1>
          <p className="todo-subtitle">Manage your tasks efficiently</p>

          <div className="user-welcome">
            <div className="user-avatar">
              {user?.email?.charAt(0)?.toUpperCase() || 'U'}
            </div>
            <div>
              <span className="font-medium">Welcome, {user?.email || 'User'}!</span>
              <button
                onClick={logout}
                className="btn btn-outline ml-4"
              >
                Logout
              </button>
            </div>
          </div>
        </div>

        {error && <div className="error-message mb-4">{error}</div>}

        <div className="flex flex-col lg:flex-row gap-6">
          {/* Left column: Todo list */}
          <div className="lg:w-1/2 w-full">
            <div className="add-todo-form slide-in">
              <AddTodoForm onAddTodo={handleAddTodo} />
            </div>

            <TodoList
              todos={todos}
              onToggle={toggleTodo}
              onDelete={deleteTodo}
              onEdit={handleEditTodo}
            />

            {editingTodo && (
              <EditTodoModal
                todo={editingTodo}
                onSave={handleSaveEdit}
                onCancel={handleCloseModal}
              />
            )}
          </div>

          {/* Right column: Chat interface */}
          <div className="lg:w-1/2 w-full">
            <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 h-full flex flex-col">
              <div className="mb-2">
                <h3 className="text-lg font-semibold text-gray-800">AI Assistant</h3>
                <p className="text-xs text-gray-600">Help with your tasks</p>
              </div>
              <div className="flex-1 min-h-[400px]">
                <ChatInterface onTasksUpdated={fetchTodos} />
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
}