import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Head from 'next/head';
import { useAuth } from '../context/authContext';
import Layout from '../components/Layout';
import TodoList from '../components/TodoList';
import AddTodoForm from '../components/AddTodoForm';
import EditTodoModal from '../components/EditTodoModal';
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
    }
  };

  const handleCloseModal = () => {
    setEditingTodo(null);
  };

  if (loading) {
    return <Layout>Loading...</Layout>;
  }

  return (
    <Layout title="Todo List">
      <header>
        <h1>Todo List</h1>
        <div>
          Welcome, {user?.email || 'User'}!
          <button onClick={logout} className="btn btn-secondary" style={{ marginLeft: '10px' }}>
            Logout
          </button>
        </div>
      </header>

      {error && <div className="error-message" style={{ color: 'red', marginBottom: '10px' }}>{error}</div>}

      <AddTodoForm onAddTodo={handleAddTodo} />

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
    </Layout>
  );
}