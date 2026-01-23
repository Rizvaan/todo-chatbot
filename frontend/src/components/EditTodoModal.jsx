import React, { useState, useEffect } from 'react';

const EditTodoModal = ({ todo, onSave, onCancel }) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    dueDateTime: ''
  });
  const [error, setError] = useState('');

  useEffect(() => {
    if (todo) {
      setFormData({
        title: todo.title || '',
        description: todo.description || '',
        dueDateTime: todo.dueDateTime ? new Date(todo.dueDateTime).toISOString().slice(0, 16) : ''
      });
    }
  }, [todo]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!formData.title.trim()) {
      setError('Title cannot be empty');
      return;
    }

    const updatedTodo = {
      ...todo,
      title: formData.title,
      description: formData.description,
      dueDateTime: formData.dueDateTime || null
    };

    onSave(updatedTodo);
  };

  if (!todo) return null;

  return (
    <div className="modal-overlay" style={{
      position: 'fixed',
      top: 0,
      left: 0,
      width: '100%',
      height: '100%',
      backgroundColor: 'rgba(0, 0, 0, 0.5)',
      display: 'flex',
      justifyContent: 'center',
      alignItems: 'center',
      zIndex: 1000
    }}>
      <div className="modal-content" style={{
        backgroundColor: 'white',
        padding: '20px',
        borderRadius: '8px',
        width: '90%',
        maxWidth: '500px',
        maxHeight: '90vh',
        overflowY: 'auto'
      }}>
        <h3>Edit Todo</h3>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <input
              type="text"
              name="title"
              className="form-control"
              placeholder="Title *"
              value={formData.title}
              onChange={handleChange}
              required
              style={{ width: '100%', marginBottom: '10px' }}
            />
          </div>

          <div className="form-group">
            <input
              type="datetime-local"
              name="dueDateTime"
              className="form-control"
              value={formData.dueDateTime}
              onChange={handleChange}
              style={{ width: '100%', marginBottom: '10px' }}
            />
          </div>

          <div className="form-group">
            <textarea
              name="description"
              className="form-control"
              placeholder="Description"
              value={formData.description}
              onChange={handleChange}
              rows="3"
              style={{ width: '100%', marginBottom: '10px' }}
            />
          </div>

          {error && <div className="error-message" style={{ color: 'red', marginBottom: '10px' }}>{error}</div>}

          <div style={{ display: 'flex', gap: '10px' }}>
            <button type="submit" className="btn btn-primary">Save</button>
            <button type="button" className="btn btn-secondary" onClick={onCancel}>Cancel</button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default EditTodoModal;