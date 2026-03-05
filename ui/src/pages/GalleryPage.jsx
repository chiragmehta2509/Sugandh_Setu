import { useEffect, useState } from 'react';
import * as galleryAPI from '../services/galleryAPI';
import './GalleryPage.css';

const GalleryPage = () => {
  const [images, setImages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [selectedImage, setSelectedImage] = useState(null);
  const [selectedIndex, setSelectedIndex] = useState(0);

  useEffect(() => {
    loadImages();
  }, [page]);

  const loadImages = async () => {
    setLoading(true);
    try {
      const response = await galleryAPI.getImages(page);
      setImages(response.images || []);
    } catch (error) {
      console.error('Error loading images:', error);
    } finally {
      setLoading(false);
    }
  };

  const openModal = (image, index) => {
    setSelectedImage(image);
    setSelectedIndex(index);
  };

  const closeModal = () => {
    setSelectedImage(null);
  };

  const showPrevious = () => {
    const newIndex = selectedIndex > 0 ? selectedIndex - 1 : images.length - 1;
    setSelectedIndex(newIndex);
    setSelectedImage(images[newIndex]);
  };

  const showNext = () => {
    const newIndex = selectedIndex < images.length - 1 ? selectedIndex + 1 : 0;
    setSelectedIndex(newIndex);
    setSelectedImage(images[newIndex]);
  };

  useEffect(() => {
    const handleKeyDown = (e) => {
      if (!selectedImage) return;
      if (e.key === 'Escape') closeModal();
      if (e.key === 'ArrowLeft') showPrevious();
      if (e.key === 'ArrowRight') showNext();
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [selectedImage, selectedIndex]);

  return (
    <div className="gallery-page">
      <h1>Photo Gallery</h1>

      {loading ? (
        <div className="loading">Loading images...</div>
      ) : images.length > 0 ? (
        <>
          <div className="image-grid">
            {images.map((image, index) => (
              <div
                key={image.id}
                className="image-thumbnail"
                onClick={() => openModal(image, index)}
              >
                <img
                  src={`/api/v1/gallery/thumbnails/${image.id}`}
                  alt={image.caption || 'Gallery image'}
                  loading="lazy"
                />
                {image.caption && <div className="image-caption">{image.caption}</div>}
              </div>
            ))}
          </div>

          <div className="pagination">
            <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page === 1}>
              Previous
            </button>
            <span>Page {page}</span>
            <button onClick={() => setPage(p => p + 1)} disabled={images.length < 20}>
              Next
            </button>
          </div>
        </>
      ) : (
        <div className="no-images">No images available</div>
      )}

      {selectedImage && (
        <div className="image-modal" onClick={closeModal}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <button className="modal-close" onClick={closeModal}>×</button>
            <button className="modal-nav prev" onClick={showPrevious}>‹</button>
            <img
              src={`/api/v1/gallery/images/${selectedImage.id}`}
              alt={selectedImage.caption || 'Gallery image'}
            />
            <button className="modal-nav next" onClick={showNext}>›</button>
            {selectedImage.caption && (
              <div className="modal-caption">{selectedImage.caption}</div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default GalleryPage;
