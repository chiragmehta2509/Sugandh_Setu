import React, { useState, useEffect } from 'react';
import { validateNews } from '../../utils/adminValidators';
import './NewsForm.css';

const NewsForm = ({ article, onSubmit, onCancel }) => {
  const [formData, setFormData] = useState({
    title: '',
    summary: '',
    content: '',
    category: 'agriculture',
    source: 'SugandhSetu Admin',
    published_date: new Date().toISOString().split('T')[0],
    image_url: '',
    tags: [],
    priority: 'medium',
    read_time: '3 min read',
    status: 'draft',
    related_links: []
  });
  const [errors, setErrors] = useState({});
  const [tagInput, setTagInput] = useState('');
  const [linkInput, setLinkInput] = useState({ title: '', url: '' });

  useEffect(() => {
    if (article) {
      setFormData({
        ...article,
        tags: article.tags || [],
        related_links: article.related_links || []
      });
    }
  }, [article]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }));
    }
  };

  const addTag = () => {
    if (tagInput.trim() && !formData.tags.includes(tagInput.trim())) {
      setFormData(prev => ({
        ...prev,
        tags: [...prev.tags, tagInput.trim()]
      }));
      setTagInput('');
    }
  };

  const removeTag = (index) => {
    setFormData(prev => ({
      ...prev,
      tags: prev.tags.filter((_, i) => i !== index)
    }));
  };

  const addRelatedLink = () => {
    if (linkInput.title.trim() && linkInput.url.trim()) {
      setFormData(prev => ({
        ...prev,
        related_links: [...prev.related_links, { ...linkInput }]
      }));
      setLinkInput({ title: '', url: '' });
    }
  };

  const removeRelatedLink = (index) => {
    setFormData(prev => ({
      ...prev,
      related_links: prev.related_links.filter((_, i) => i !== index)
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const validationErrors = validateNews(formData);
    
    if (Object.keys(validationErrors).length > 0) {
      setErrors(validationErrors);
      return;
    }

    onSubmit(formData);
  };

  const getCategoryIcon = (category) => {
    switch (category) {
      case 'agriculture': return '🌾';
      case 'waste_management': return '♻️';
      default: return '📰';
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high': return '#f44336';
      case 'medium': return '#ff9800';
      case 'low': return '#4caf50';
      default: return '#2196f3';
    }
  };

  return (
    <div className="news-form-container">
      <form className="news-form" onSubmit={handleSubmit}>
        <h2>{article ? 'Edit News Article' : 'Create News Article'}</h2>
        
        <div className="form-row">
          <div className="form-group">
            <label htmlFor="title">Article Title *</label>
            <input
              type="text"
              id="title"
              name="title"
              value={formData.title}
              onChange={handleChange}
              className={errors.title ? 'error' : ''}
              placeholder="Enter article title"
            />
            {errors.title && <span className="error-message">{errors.title}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="category">Category *</label>
            <select
              id="category"
              name="category"
              value={formData.category}
              onChange={handleChange}
              className={errors.category ? 'error' : ''}
            >
              <option value="agriculture">{getCategoryIcon('agriculture')} Agriculture</option>
              <option value="waste_management">{getCategoryIcon('waste_management')} Waste Management</option>
            </select>
            {errors.category && <span className="error-message">{errors.category}</span>}
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="summary">Summary *</label>
          <textarea
            id="summary"
            name="summary"
            value={formData.summary}
            onChange={handleChange}
            rows="3"
            className={errors.summary ? 'error' : ''}
            placeholder="Brief summary of the article (1-2 sentences)"
          />
          {errors.summary && <span className="error-message">{errors.summary}</span>}
        </div>

        <div className="form-group">
          <label htmlFor="content">Article Content *</label>
          <textarea
            id="content"
            name="content"
            value={formData.content}
            onChange={handleChange}
            rows="10"
            className={errors.content ? 'error' : ''}
            placeholder="Full article content..."
          />
          {errors.content && <span className="error-message">{errors.content}</span>}
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="source">Source</label>
            <input
              type="text"
              id="source"
              name="source"
              value={formData.source}
              onChange={handleChange}
              placeholder="News source or organization"
            />
          </div>

          <div className="form-group">
            <label htmlFor="published_date">Published Date</label>
            <input
              type="date"
              id="published_date"
              name="published_date"
              value={formData.published_date}
              onChange={handleChange}
            />
          </div>

          <div className="form-group">
            <label htmlFor="read_time">Read Time</label>
            <input
              type="text"
              id="read_time"
              name="read_time"
              value={formData.read_time}
              onChange={handleChange}
              placeholder="e.g., 3 min read"
            />
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label htmlFor="priority">Priority</label>
            <select
              id="priority"
              name="priority"
              value={formData.priority}
              onChange={handleChange}
            >
              <option value="low">🟢 Low</option>
              <option value="medium">🟡 Medium</option>
              <option value="high">🔴 High</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="status">Status</label>
            <select
              id="status"
              name="status"
              value={formData.status}
              onChange={handleChange}
            >
              <option value="draft">📝 Draft</option>
              <option value="published">✅ Published</option>
              <option value="archived">📦 Archived</option>
            </select>
          </div>
        </div>

        <div className="form-group">
          <label htmlFor="image_url">Article Image URL</label>
          <input
            type="url"
            id="image_url"
            name="image_url"
            value={formData.image_url}
            onChange={handleChange}
            placeholder="https://example.com/article-image.jpg"
          />
        </div>

        {/* Tags Section */}
        <div className="form-section">
          <h3>Tags</h3>
          <div className="list-input">
            <input
              type="text"
              value={tagInput}
              onChange={(e) => setTagInput(e.target.value)}
              placeholder="Add a tag"
              onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addTag())}
            />
            <button type="button" onClick={addTag} className="btn-add-item">
              Add
            </button>
          </div>
          <div className="tags-container">
            {formData.tags.map((tag, index) => (
              <div key={index} className="tag-item">
                <span>{tag}</span>
                <button type="button" onClick={() => removeTag(index)} className="btn-remove">
                  ×
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Related Links Section */}
        <div className="form-section">
          <h3>Related Links</h3>
          <div className="link-input">
            <input
              type="text"
              value={linkInput.title}
              onChange={(e) => setLinkInput(prev => ({ ...prev, title: e.target.value }))}
              placeholder="Link title"
            />
            <input
              type="url"
              value={linkInput.url}
              onChange={(e) => setLinkInput(prev => ({ ...prev, url: e.target.value }))}
              placeholder="Link URL"
              onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addRelatedLink())}
            />
            <button type="button" onClick={addRelatedLink} className="btn-add-item">
              Add
            </button>
          </div>
          <div className="links-container">
            {formData.related_links.map((link, index) => (
              <div key={index} className="link-item">
                <div className="link-info">
                  <span className="link-title">{link.title}</span>
                  <span className="link-url">{link.url}</span>
                </div>
                <button type="button" onClick={() => removeRelatedLink(index)} className="btn-remove">
                  ×
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="form-actions">
          <button type="button" onClick={onCancel} className="btn-cancel">
            Cancel
          </button>
          <button type="submit" className="btn-submit">
            {article ? 'Update Article' : 'Create Article'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default NewsForm;