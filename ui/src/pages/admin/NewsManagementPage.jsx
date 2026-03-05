import React, { useState, useEffect } from 'react';
import NewsForm from '../../components/admin/NewsForm';
import ConfirmDialog from '../../components/admin/ConfirmDialog';
import api from '../../services/api';
import './NewsManagementPage.css';

const NewsManagementPage = () => {
  const [news, setNews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [editingNews, setEditingNews] = useState(null);
  const [deleteDialog, setDeleteDialog] = useState({ isOpen: false, article: null });
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({
    category: 'all',
    status: 'all',
    priority: 'all'
  });

  useEffect(() => {
    fetchNews();
  }, []);

  const fetchNews = async () => {
    try {
      setLoading(true);
      const response = await api.get('/admin/news');
      setNews(response.data.news || []);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async (data) => {
    try {
      await api.post('/admin/news', data);
      await fetchNews();
      setShowForm(false);
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleUpdate = async (data) => {
    try {
      await api.put(`/admin/news/${editingNews.id}`, data);
      await fetchNews();
      setShowForm(false);
      setEditingNews(null);
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async () => {
    try {
      await api.delete(`/admin/news/${deleteDialog.article.id}`);
      await fetchNews();
      setDeleteDialog({ isOpen: false, article: null });
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handlePublish = async (articleId) => {
    try {
      await api.post(`/admin/news/${articleId}/publish`);
      await fetchNews();
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleEdit = (article) => {
    setEditingNews(article);
    setShowForm(true);
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high': return '#f44336';
      case 'medium': return '#ff9800';
      case 'low': return '#4caf50';
      default: return '#2196f3';
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'published': return '#4caf50';
      case 'draft': return '#ff9800';
      case 'archived': return '#9e9e9e';
      default: return '#2196f3';
    }
  };

  const getCategoryIcon = (category) => {
    switch (category) {
      case 'agriculture': return '🌾';
      case 'waste_management': return '♻️';
      default: return '📰';
    }
  };

  const formatDate = (dateStr) => {
    return new Date(dateStr).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  const filteredNews = news.filter(article => {
    if (filters.category !== 'all' && article.category !== filters.category) return false;
    if (filters.status !== 'all' && article.status !== filters.status) return false;
    if (filters.priority !== 'all' && article.priority !== filters.priority) return false;
    return true;
  });

  if (showForm) {
    return (
      <NewsForm
        article={editingNews}
        onSubmit={editingNews ? handleUpdate : handleCreate}
        onCancel={() => {
          setShowForm(false);
          setEditingNews(null);
        }}
      />
    );
  }

  return (
    <div className="news-management-page">
      <div className="management-header">
        <h1>📰 News Management</h1>
        <button onClick={() => setShowForm(true)} className="btn-add">
          Create News Article
        </button>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="news-filters">
        <div className="filter-group">
          <label>Category:</label>
          <select 
            value={filters.category} 
            onChange={(e) => setFilters({...filters, category: e.target.value})}
          >
            <option value="all">All Categories</option>
            <option value="agriculture">🌾 Agriculture</option>
            <option value="waste_management">♻️ Waste Management</option>
          </select>
        </div>

        <div className="filter-group">
          <label>Status:</label>
          <select 
            value={filters.status} 
            onChange={(e) => setFilters({...filters, status: e.target.value})}
          >
            <option value="all">All Status</option>
            <option value="published">Published</option>
            <option value="draft">Draft</option>
            <option value="archived">Archived</option>
          </select>
        </div>

        <div className="filter-group">
          <label>Priority:</label>
          <select 
            value={filters.priority} 
            onChange={(e) => setFilters({...filters, priority: e.target.value})}
          >
            <option value="all">All Priorities</option>
            <option value="high">High</option>
            <option value="medium">Medium</option>
            <option value="low">Low</option>
          </select>
        </div>
      </div>

      <div className="news-stats">
        <div className="stat-card">
          <div className="stat-number">{news.length}</div>
          <div className="stat-label">Total Articles</div>
        </div>
        <div className="stat-card">
          <div className="stat-number">{news.filter(a => a.status === 'published').length}</div>
          <div className="stat-label">Published</div>
        </div>
        <div className="stat-card">
          <div className="stat-number">{news.filter(a => a.status === 'draft').length}</div>
          <div className="stat-label">Drafts</div>
        </div>
        <div className="stat-card">
          <div className="stat-number">{news.filter(a => a.priority === 'high').length}</div>
          <div className="stat-label">High Priority</div>
        </div>
      </div>

      {loading ? (
        <div className="loading">Loading news articles...</div>
      ) : (
        <div className="news-table-container">
          <table className="news-table">
            <thead>
              <tr>
                <th>Article</th>
                <th>Category</th>
                <th>Status</th>
                <th>Priority</th>
                <th>Author</th>
                <th>Published Date</th>
                <th>Views</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {filteredNews.map(article => (
                <tr key={article.id}>
                  <td className="article-info">
                    <div className="article-title">{article.title}</div>
                    <div className="article-summary">{article.summary.substring(0, 80)}...</div>
                    <div className="article-meta">
                      <span className="source">{article.source}</span>
                      <span className="read-time">{article.read_time}</span>
                    </div>
                  </td>
                  <td>
                    <div className="category-badge">
                      {getCategoryIcon(article.category)} {article.category.replace('_', ' ')}
                    </div>
                  </td>
                  <td>
                    <span 
                      className="status-badge"
                      style={{ backgroundColor: getStatusColor(article.status) }}
                    >
                      {article.status}
                    </span>
                  </td>
                  <td>
                    <span 
                      className="priority-badge"
                      style={{ backgroundColor: getPriorityColor(article.priority) }}
                    >
                      {article.priority}
                    </span>
                  </td>
                  <td>{article.author || article.created_by}</td>
                  <td>{formatDate(article.published_date)}</td>
                  <td>{article.views || 0}</td>
                  <td className="actions-cell">
                    <div className="action-buttons">
                      <button 
                        onClick={() => handleEdit(article)} 
                        className="btn-edit"
                        title="Edit Article"
                      >
                        ✏️
                      </button>
                      {article.status === 'draft' && (
                        <button 
                          onClick={() => handlePublish(article.id)} 
                          className="btn-publish"
                          title="Publish Article"
                        >
                          🚀
                        </button>
                      )}
                      <button 
                        onClick={() => setDeleteDialog({ isOpen: true, article })} 
                        className="btn-delete"
                        title="Delete Article"
                      >
                        🗑️
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {filteredNews.length === 0 && (
            <div className="no-news">
              <div className="no-news-icon">📰</div>
              <h3>No articles found</h3>
              <p>
                {filters.category !== 'all' || filters.status !== 'all' || filters.priority !== 'all'
                  ? 'Try adjusting your filters or create a new article.'
                  : 'Create your first news article to get started.'
                }
              </p>
            </div>
          )}
        </div>
      )}

      <ConfirmDialog
        isOpen={deleteDialog.isOpen}
        title="Delete News Article"
        message={`Are you sure you want to delete "${deleteDialog.article?.title}"? This action cannot be undone.`}
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialog({ isOpen: false, article: null })}
        confirmText="Delete"
        danger
      />
    </div>
  );
};

export default NewsManagementPage;