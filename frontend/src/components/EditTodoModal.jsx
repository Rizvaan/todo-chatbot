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
    <div className="modal-overlay">
      <div className="modal-content">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-xl font-semibold text-gray-900">Edit Todo</h3>
          <button
            onClick={onCancel}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label htmlFor="edit-title" className="form-label">Title *</label>
            <input
              type="text"
              id="edit-title"
              name="title"
              className="form-control"
              placeholder="Enter task title..."
              value={formData.title}
              onChange={handleChange}
              required
            />
          </div>

          <div>
            <label htmlFor="edit-dueDateTime" className="form-label">Due Date & Time</label>
            <input
              type="datetime-local"
              id="edit-dueDateTime"
              name="dueDateTime"
              className="form-control"
              value={formData.dueDateTime}
              onChange={handleChange}
            />
          </div>

          <div>
            <label htmlFor="edit-description" className="form-label">Description</label>
            <textarea
              id="edit-description"
              name="description"
              className="form-control"
              placeholder="Enter task description..."
              value={formData.description}
              onChange={handleChange}
              rows="3"
            />
          </div>

          {error && <div className="error-message">{error}</div>}

          <div className="flex gap-3 pt-4">
            <button type="submit" className="btn btn-primary flex-1">
              Save Changes
            </button>
            <button
              type="button"
              className="btn btn-outline flex-1"
              onClick={onCancel}
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default EditTodoModal;