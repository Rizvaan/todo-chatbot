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
    <form onSubmit={handleSubmit}>
      <div className="form-row">
        <div className="form-group" style={{ flex: 1, marginRight: '10px' }}>
          <input
            type="text"
            name="title"
            className="form-control"
            placeholder="Title *"
            value={formData.title}
            onChange={handleChange}
            required
          />
        </div>
        <div className="form-group" style={{ flex: 1 }}>
          <input
            type="datetime-local"
            name="dueDate"
            className="form-control"
            value={formData.dueDate}
            onChange={handleChange}
          />
        </div>
      </div>

      <div className="form-group">
        <textarea
          name="description"
          className="form-control"
          placeholder="Description"
          value={formData.description}
          onChange={handleChange}
          rows="2"
        />
      </div>

      {error && <div className="error-message" style={{ color: 'red', marginBottom: '10px' }}>{error}</div>}
      <button type="submit" className="btn btn-primary">Add Todo</button>
    </form>
  );
};

export default AddTodoForm;