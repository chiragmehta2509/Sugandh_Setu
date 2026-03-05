import React, { useState, useEffect } from 'react';
import { validateCollectionCenter } from '../../utils/adminValidators';
import './CenterForm.css';

const CenterForm = ({ center, onSubmit, onCancel }) => {
  const [formData, setFormData] = useState({
    name: '',
    address: '',
    latitude: '',
    longitude: '',
    phone: '',
    operating_hours: '',
    capacity_kg: '',
    is_active: true
  });
  const [errors, setErrors] = useState({});

  useEffect(() => {
    if (center) {
      setFormData(center);
    }
  }, [center]);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
    // Clear error for this field
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }));
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const validationErrors = validateCollectionCenter(formData);
    
    if (Object.keys(validationErrors).length > 0) {
      setErrors(validationErrors);
      return;
    }

    onSubmit(formData);
  };

  return (
    <form className="center-form" onSubmit={handleSubmit}>
      <h2>{center ? 'Edit Collection Center' : 'Add Collection Center'}</h2>
      
      <div className="form-group">
        <label htmlFor="name">Name *</label>
        <input
          type="text"
          id="name"
          name="name"
          value={formData.name}
          onChange={handleChange}
          className={errors.name ? 'error' : ''}
        />
        {errors.name && <span className="error-message">{errors.name}</span>}
      </div>

      <div className="form-group">
        <label htmlFor="address">Address *</label>
        <textarea
          id="address"
          name="address"
          value={formData.address}
          onChange={handleChange}
          rows="3"
          className={errors.address ? 'error' : ''}
        />
        {errors.address && <span className="error-message">{errors.address}</span>}
      </div>

      <div className="form-row">
        <div className="form-group">
          <label htmlFor="latitude">Latitude *</label>
          <input
            type="number"
            id="latitude"
            name="latitude"
            value={formData.latitude}
            onChange={handleChange}
            step="0.000001"
            className={errors.latitude ? 'error' : ''}
          />
          {errors.latitude && <span className="error-message">{errors.latitude}</span>}
        </div>

        <div className="form-group">
          <label htmlFor="longitude">Longitude *</label>
          <input
            type="number"
            id="longitude"
            name="longitude"
            value={formData.longitude}
            onChange={handleChange}
            step="0.000001"
            className={errors.longitude ? 'error' : ''}
          />
          {errors.longitude && <span className="error-message">{errors.longitude}</span>}
        </div>
      </div>

      <div className="form-row">
        <div className="form-group">
          <label htmlFor="phone">Phone</label>
          <input
            type="tel"
            id="phone"
            name="phone"
            value={formData.phone}
            onChange={handleChange}
            placeholder="10-digit number"
            className={errors.phone ? 'error' : ''}
          />
          {errors.phone && <span className="error-message">{errors.phone}</span>}
        </div>

        <div className="form-group">
          <label htmlFor="capacity_kg">Capacity (kg)</label>
          <input
            type="number"
            id="capacity_kg"
            name="capacity_kg"
            value={formData.capacity_kg}
            onChange={handleChange}
            min="0"
          />
        </div>
      </div>

      <div className="form-group">
        <label htmlFor="operating_hours">Operating Hours</label>
        <input
          type="text"
          id="operating_hours"
          name="operating_hours"
          value={formData.operating_hours}
          onChange={handleChange}
          placeholder="e.g., Mon-Fri 9AM-5PM"
          className={errors.operating_hours ? 'error' : ''}
        />
        {errors.operating_hours && <span className="error-message">{errors.operating_hours}</span>}
      </div>

      <div className="form-group checkbox-group">
        <label>
          <input
            type="checkbox"
            name="is_active"
            checked={formData.is_active}
            onChange={handleChange}
          />
          Active
        </label>
      </div>

      <div className="form-actions">
        <button type="button" onClick={onCancel} className="btn-cancel">
          Cancel
        </button>
        <button type="submit" className="btn-submit">
          {center ? 'Update' : 'Create'}
        </button>
      </div>
    </form>
  );
};

export default CenterForm;
