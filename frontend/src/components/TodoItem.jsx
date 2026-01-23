import React from 'react';

const TodoItem = ({ todo, onToggle, onDelete, onEdit }) => {
  const handleToggle = () => {
    onToggle(todo.id, todo.completed);
  };

  const handleDelete = () => {
    onDelete(todo.id);
  };

  const handleEdit = () => {
    onEdit(todo);
  };

  // Format date for display
  const formatDate = (dateString) => {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <li className={`todo-item ${todo.completed ? 'completed' : ''}`}>
      <div className="todo-content">
        <div className="todo-main">
          <input
            type="checkbox"
            checked={todo.completed}
            onChange={handleToggle}
          />
          <div className="todo-info">
            <div className={`todo-title ${todo.completed ? 'completed-text' : ''}`}>
              {todo.title}
            </div>
            {todo.description && (
              <div className="todo-description">{todo.description}</div>
            )}
            {todo.dueDateTime && (
              <div className="todo-due">
                Due: {formatDate(todo.dueDateTime)}
              </div>
            )}
          </div>
        </div>
        <div className="todo-actions">
          <button
            onClick={handleEdit}
            className="btn btn-secondary"
            style={{ marginRight: '5px' }}
          >
            Edit
          </button>
          <button
            onClick={handleDelete}
            className="btn btn-danger"
          >
            Delete
          </button>
        </div>
      </div>
    </li>
  );
};

export default TodoItem;