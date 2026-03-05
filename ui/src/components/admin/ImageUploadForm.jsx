import React, { useState } from 'react';
import { validateImageFile } from '../../utils/adminValidators';
import './ImageUploadForm.css';

const ImageUploadForm = ({ onUpload, onCancel }) => {
  const [formData, setFormData] = useState({
    title: '',
    description: '',
    category: 'event'
  });
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [errors, setErrors] = useState({});
  const [uploading, setUploading] = useState(false);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    const validationError = validateImageFile(selectedFile);
    
    if (validationError) {
      setErrors({ file: validationError });
      setFile(null);
      setPreview(null);
    } else {
      setErrors({});
      setFile(selectedFile);
      
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreview(reader.result);
      };
      reader.readAsDataURL(selectedFile);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    const newErrors = {};
    if (!formData.title.trim()) newErrors.title = 'Title is required';
    if (!file) newErrors.file = 'Please select an image';
    
    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    setUploading(true);
    try {
      await onUpload({ ...formData, file });
    } catch (err) {
      setErrors({ submit: err.message });
    } finally {
      setUploading(false);
    }
  };

  return (
    <form className="image-upload-form" onSubmit={handleSubmit}>
      <h2>Upload Image</h2>

      <div className="form-group">
        <label htmlFor="title">Title *</label>
        <input
          type="text"
          id="title"
          name="title"
          value={formData.title}
          onChange={handleChange}
          className={errors.title ? 'error' : ''}
        />
        {errors.title && <span className="error-message">{errors.title}</span>}
      </div>

      <div className="form-group">
        <label htmlFor="description">Description</label>
        <textarea
          id="description"
          name="description"
          value={formData.description}
          onChange={handleChange}
          rows="3"
        />
      </div>

      <div className="form-group">
        <label htmlFor="category">Category</label>
        <select
          id="category"
          name="category"
          value={formData.category}
          onChange={handleChange}
        >
          <option value="event">Event</option>
          <option value="activity">Activity</option>
          <option value="achievement">Achievement</option>
          <option value="other">Other</option>
        </select>
      </div>

      <div className="form-group">
        <label htmlFor="image">Image * (Max 5MB, JPEG/PNG/WebP)</label>
        <input
          type="file"
          id="image"
          accept="image/jpeg,image/png,image/webp"
          onChange={handleFileChange}
          className={errors.file ? 'error' : ''}
        />
        {errors.file && <span className="error-message">{errors.file}</span>}
      </div>

      {preview && (
        <div className="image-preview">
          <img src={preview} alt="Preview" />
        </div>
      )}

      {errors.submit && <div className="error-banner">{errors.submit}</div>}

      <div className="form-actions">
        <button type="button" onClick={onCancel} className="btn-cancel" disabled={uploading}>
          Cancel
        </button>
        <button type="submit" className="btn-submit" disabled={uploading}>
          {uploading ? 'Uploading...' : 'Upload'}
        </button>
      </div>
    </form>
  );
};

export default ImageUploadForm;
