import React, { useState } from 'react';

const AddTodoForm = ({ onAddTodo }) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    dueDate: '',
    dueTime: ''
  });
  const [error, setError] = useState('');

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

    // Combine date and time if both are provided
    let dateTime = null;
    if (formData.dueDate && formData.dueTime) {
      dateTime = new Date(`${formData.dueDate}T${formData.dueTime}`).toISOString();
    } else if (formData.dueDate) {
      dateTime = new Date(formData.dueDate).toISOString();
    }

    const todoData = {
      title: formData.title,
      description: formData.description,
      ...(dateTime && { dueDateTime: dateTime })
    };

    onAddTodo(todoData);

    // Reset form
    setFormData({
      title: '',
      description: '',
      dueDate: '',
      dueTime: ''
    });
    setError('');
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="form-row">
        <div className="flex-1">
          <label htmlFor="title" className="form-label">Title *</label>
          <input
            type="text"
            id="title"
            name="title"
            className="form-control"
            placeholder="Enter task title..."
            value={formData.title}
            onChange={handleChange}
            required
          />
        </div>
        <div className="flex-1">
          <label htmlFor="dueDate" className="form-label">Due Date & Time</label>
          <input
            type="datetime-local"
            id="dueDate"
            name="dueDate"
            className="form-control"
            value={formData.dueDate}
            onChange={handleChange}
          />
        </div>
      </div>

      <div>
        <label htmlFor="description" className="form-label">Description</label>
        <textarea
          id="description"
          name="description"
          className="form-control"
          placeholder="Enter task description..."
          value={formData.description}
          onChange={handleChange}
          rows="3"
        />
      </div>

      {error && <div className="error-message">{error}</div>}

      <div className="flex justify-end">
        <button type="submit" className="btn btn-primary">
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
          </svg>
          Add Todo
        </button>
      </div>
    </form>
  );
};

export default AddTodoForm;