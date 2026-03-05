import { useState, useEffect, useRef } from 'react';
import PropTypes from 'prop-types';
import { lazyLoadImage, generateSrcSet, getOptimalImageFormat } from '../utils/imageOptimization';
import '../styles/optimized-image.css';

/**
 * OptimizedImage - Lazy-loaded, responsive image component
 * Supports WebP, responsive images, and lazy loading
 */
function OptimizedImage({
  src,
  alt,
  width,
  height,
  className = '',
  lazy = true,
  responsive = true,
  placeholder = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300"%3E%3Crect fill="%23f0f0f0" width="400" height="300"/%3E%3C/svg%3E',
  onLoad,
  onError,
  ...props
}) {
  const [loaded, setLoaded] = useState(false);
  const [error, setError] = useState(false);
  const imgRef = useRef(null);

  useEffect(() => {
    if (!lazy || !imgRef.current) return;

    lazyLoadImage(imgRef.current, src);
  }, [src, lazy]);

  const handleLoad = (e) => {
    setLoaded(true);
    if (onLoad) onLoad(e);
  };

  const handleError = (e) => {
    setError(true);
    if (onError) onError(e);
  };

  // Generate srcset for responsive images
  const srcSet = responsive ? generateSrcSet(src) : undefined;

  // Get optimal format
  const format = getOptimalImageFormat();
  const optimizedSrc = src.includes('?') ? `${src}&format=${format}` : `${src}?format=${format}`;

  return (
    <div className={`optimized-image-wrapper ${className}`}>
      <img
        ref={imgRef}
        src={lazy ? placeholder : optimizedSrc}
        data-src={lazy ? optimizedSrc : undefined}
        srcSet={!lazy && srcSet ? srcSet : undefined}
        alt={alt}
        width={width}
        height={height}
        className={`optimized-image ${loaded ? 'loaded' : ''} ${error ? 'error' : ''}`}
        onLoad={handleLoad}
        onError={handleError}
        loading={lazy ? 'lazy' : 'eager'}
        decoding="async"
        {...props}
      />
      {!loaded && !error && (
        <div className="optimized-image-placeholder" aria-hidden="true">
          <div className="optimized-image-spinner" />
        </div>
      )}
      {error && (
        <div className="optimized-image-error" role="alert">
          <span>Failed to load image</span>
        </div>
      )}
    </div>
  );
}

OptimizedImage.propTypes = {
  src: PropTypes.string.isRequired,
  alt: PropTypes.string.isRequired,
  width: PropTypes.oneOfType([PropTypes.number, PropTypes.string]),
  height: PropTypes.oneOfType([PropTypes.number, PropTypes.string]),
  className: PropTypes.string,
  lazy: PropTypes.bool,
  responsive: PropTypes.bool,
  placeholder: PropTypes.string,
  onLoad: PropTypes.func,
  onError: PropTypes.func
};

export default OptimizedImage;
