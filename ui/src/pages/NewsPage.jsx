import React, { useState, useEffect } from 'react';
import { useTranslation } from '../hooks/useTranslation';
import api from '../services/api';
import './NewsPage.css';

const NewsPage = () => {
  const { t } = useTranslation();
  const [news, setNews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [selectedArticle, setSelectedArticle] = useState(null);
  const [showModal, setShowModal] = useState(false);

  useEffect(() => {
    loadNews();
  }, [selectedCategory]);

  const loadNews = async () => {
    setLoading(true);
    try {
      const params = {};
      if (selectedCategory !== 'all') {
        params.category = selectedCategory;
      }
      
      const response = await api.get('/news/government', { params });
      setNews(response.data.news || []);
    } catch (error) {
      console.error('Error loading news:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleArticleClick = async (article) => {
    try {
      const response = await api.get(`/news/government/${article.id}`);
      setSelectedArticle(response.data);
      setShowModal(true);
    } catch (error) {
      console.error('Error loading article details:', error);
      setSelectedArticle(article);
      setShowModal(true);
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

  const getCategoryIcon = (category) => {
    switch (category) {
      case 'agriculture': return '🌾';
      case 'waste_management': return '♻️';
      default: return '📰';
    }
  };

  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  return (
    <div className="news-page">
      <div className="news-header">
        <h1>🏛️ Government News</h1>
        <p>Latest updates on agriculture and waste management policies</p>
      </div>

      <div className="news-filters">
        <button 
          className={selectedCategory === 'all' ? 'active' : ''}
          onClick={() => setSelectedCategory('all')}
        >
          📰 All News
        </button>
        <button 
          className={selectedCategory === 'agriculture' ? 'active' : ''}
          onClick={() => setSelectedCategory('agriculture')}
        >
          🌾 Agriculture
        </button>
        <button 
          className={selectedCategory === 'waste_management' ? 'active' : ''}
          onClick={() => setSelectedCategory('waste_management')}
        >
          ♻️ Waste Management
        </button>
      </div>

      {loading ? (
        <div className="loading">Loading latest news...</div>
      ) : (
        <div className="news-grid">
          {news.map((article) => (
            <div 
              key={article.id} 
              className="news-card"
              onClick={() => handleArticleClick(article)}
            >
              <div className="news-image">
                <img src={article.image_url} alt={article.title} />
                <div 
                  className="priority-badge"
                  style={{ backgroundColor: getPriorityColor(article.priority) }}
                >
                  {article.priority.toUpperCase()}
                </div>
              </div>
              
              <div className="news-content">
                <div className="news-meta">
                  <span className="category">
                    {getCategoryIcon(article.category)} {article.category.replace('_', ' ')}
                  </span>
                  <span className="read-time">{article.read_time}</span>
                </div>
                
                <h3>{article.title}</h3>
                <p className="summary">{article.summary}</p>
                
                <div className="news-footer">
                  <div className="source">
                    <span className="source-icon">🏛️</span>
                    <span>{article.source}</span>
                  </div>
                  <div className="date">
                    📅 {formatDate(article.published_date)}
                  </div>
                </div>
                
                <div className="tags">
                  {article.tags.slice(0, 3).map((tag, index) => (
                    <span key={index} className="tag">#{tag}</span>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {news.length === 0 && !loading && (
        <div className="no-news">
          <div className="no-news-icon">📰</div>
          <h3>No news found</h3>
          <p>Try selecting a different category or check back later for updates.</p>
        </div>
      )}

      {/* News Detail Modal */}
      {showModal && selectedArticle && (
        <div className="news-modal-overlay" onClick={() => setShowModal(false)}>
          <div className="news-modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>{selectedArticle.title}</h2>
              <button 
                className="close-btn" 
                onClick={() => setShowModal(false)}
              >
                ×
              </button>
            </div>
            
            <div className="modal-content">
              <div className="article-meta">
                <div className="meta-row">
                  <span className="category">
                    {getCategoryIcon(selectedArticle.category)} {selectedArticle.category.replace('_', ' ')}
                  </span>
                  <span 
                    className="priority"
                    style={{ color: getPriorityColor(selectedArticle.priority) }}
                  >
                    {selectedArticle.priority.toUpperCase()} PRIORITY
                  </span>
                </div>
                
                <div className="meta-row">
                  <span className="source">
                    🏛️ {selectedArticle.source}
                  </span>
                  <span className="date">
                    📅 {formatDate(selectedArticle.published_date)}
                  </span>
                </div>
                
                <div className="read-time">
                  ⏱️ {selectedArticle.read_time}
                </div>
              </div>

              {selectedArticle.image_url && (
                <img 
                  src={selectedArticle.image_url} 
                  alt={selectedArticle.title}
                  className="article-image"
                />
              )}

              <div className="article-summary">
                <h4>Summary</h4>
                <p>{selectedArticle.summary}</p>
              </div>

              <div className="article-content">
                <h4>Full Article</h4>
                <div className="content-text">
                  {selectedArticle.content.split('\n').map((paragraph, index) => (
                    <p key={index}>{paragraph}</p>
                  ))}
                </div>
              </div>

              {selectedArticle.related_links && selectedArticle.related_links.length > 0 && (
                <div className="related-links">
                  <h4>Related Links</h4>
                  <ul>
                    {selectedArticle.related_links.map((link, index) => (
                      <li key={index}>
                        <a href={link.url} target="_blank" rel="noopener noreferrer">
                          🔗 {link.title}
                        </a>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="article-tags">
                <h4>Tags</h4>
                <div className="tags-list">
                  {selectedArticle.tags.map((tag, index) => (
                    <span key={index} className="tag">#{tag}</span>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default NewsPage;