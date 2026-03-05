import React, { useState, useEffect } from 'react';
import galleryAPI from '../../services/galleryAPI';
import ImageUploadForm from '../../components/admin/ImageUploadForm';
import ConfirmDialog from '../../components/admin/ConfirmDialog';
import './GalleryManagementPage.css';

const GalleryManagementPage = () => {
  const [images, setImages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showUploadForm, setShowUploadForm] = useState(false);
  const [deleteDialog, setDeleteDialog] = useState({ isOpen: false, image: null });
  const [error, setError] = useState(null);
  const [filterCategory, setFilterCategory] = useState('all');

  useEffect(() => {
    fetchImages();
  }, []);

  const fetchImages = async () => {
    try {
      setLoading(true);
      const data = await galleryAPI.getImages();
      setImages(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleUpload = async (data) => {
    try {
      await galleryAPI.uploadImage(data.file, data.title, data.description, data.category);
      await fetchImages();
      setShowUploadForm(false);
      setError(null);
    } catch (err) {
      throw new Error(err.message);
    }
  };

  const handleDelete = async () => {
    try {
      await galleryAPI.deleteImage(deleteDialog.image.id);
      await fetchImages();
      setDeleteDialog({ isOpen: false, image: null });
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  };

  const filteredImages = filterCategory === 'all' 
    ? images 
    : images.filter(img => img.category === filterCategory);

  if (showUploadForm) {
    return (
      <ImageUploadForm
        onUpload={handleUpload}
        onCancel={() => setShowUploadForm(false)}
      />
    );
  }

  return (
    <div className="gallery-management-page">
      <div className="management-header">
        <h1>Gallery Management</h1>
        <button onClick={() => setShowUploadForm(true)} className="btn-upload">
          Upload Image
        </button>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="filter-controls">
        <button 
          onClick={() => setFilterCategory('all')} 
          className={filterCategory === 'all' ? 'active' : ''}
        >
          All
        </button>
        <button 
          onClick={() => setFilterCategory('event')} 
          className={filterCategory === 'event' ? 'active' : ''}
        >
          Events
        </button>
        <button 
          onClick={() => setFilterCategory('activity')} 
          className={filterCategory === 'activity' ? 'active' : ''}
        >
          Activities
        </button>
        <button 
          onClick={() => setFilterCategory('achievement')} 
          className={filterCategory === 'achievement' ? 'active' : ''}
        >
          Achievements
        </button>
        <button 
          onClick={() => setFilterCategory('other')} 
          className={filterCategory === 'other' ? 'active' : ''}
        >
          Other
        </button>
      </div>

      {loading ? (
        <div className="loading">Loading images...</div>
      ) : (
        <div className="gallery-grid">
          {filteredImages.map(image => (
            <div key={image.id} className="gallery-item">
              <img src={image.image_url} alt={image.title} />
              <div className="gallery-item-overlay">
                <h3>{image.title}</h3>
                {image.description && <p>{image.description}</p>}
                <span className="category-badge">{image.category}</span>
                <button 
                  onClick={() => setDeleteDialog({ isOpen: true, image })} 
                  className="btn-delete-overlay"
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      <ConfirmDialog
        isOpen={deleteDialog.isOpen}
        title="Delete Image"
        message={`Are you sure you want to delete "${deleteDialog.image?.title}"?`}
        onConfirm={handleDelete}
        onCancel={() => setDeleteDialog({ isOpen: false, image: null })}
        confirmText="Delete"
        danger
      />
    </div>
  );
};

export default GalleryManagementPage;
