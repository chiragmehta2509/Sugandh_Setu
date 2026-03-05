import { useState, useRef } from 'react';
import { validators } from '../utils/validators';
import { validationService } from '../services/validationService';

function ImageUpload({ onUploadComplete, maxFiles = 5 }) {
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [previews, setPreviews] = useState([]);
  const [uploadProgress, setUploadProgress] = useState({});
  const [validationErrors, setValidationErrors] = useState({});
  const [isDragging, setIsDragging] = useState(false);
  const [isValidating, setIsValidating] = useState(false);
  const fileInputRef = useRef(null);

  // Handle file selection
  const handleFileSelect = async (files) => {
    const fileArray = Array.from(files);
    
    // Check max files limit
    if (selectedFiles.length + fileArray.length > maxFiles) {
      setValidationErrors({
        general: `Maximum ${maxFiles} images allowed. You can upload ${maxFiles - selectedFiles.length} more.`
      });
      return;
    }

    // Validate and process each file
    const newFiles = [];
    const newPreviews = [];
    const errors = {};

    for (let i = 0; i < fileArray.length; i++) {
      const file = fileArray[i];
      const fileId = `${Date.now()}-${i}`;

      // Client-side validation
      const clientValidation = validators.validateImageFile(file);
      if (!clientValidation.valid) {
        errors[fileId] = clientValidation.error;
        continue;
      }

      // Check dimensions
      try {
        const dimensions = await getImageDimensions(file);
        const minDim = 640 * 480;
        const maxDim = 4096 * 4096;
        const pixels = dimensions.width * dimensions.height;

        if (pixels < minDim || pixels > maxDim) {
          errors[fileId] = `Image dimensions must be between 640x480 and 4096x4096 pixels. Current: ${dimensions.width}x${dimensions.height}`;
          continue;
        }

        // Create preview
        const preview = await createPreview(file);
        newFiles.push({ id: fileId, file, dimensions });
        newPreviews.push({ id: fileId, url: preview, dimensions });
      } catch (error) {
        errors[fileId] = 'Failed to read image file';
      }
    }

    // Update state
    setSelectedFiles([...selectedFiles, ...newFiles]);
    setPreviews([...previews, ...newPreviews]);
    setValidationErrors(errors);

    // Server-side validation for new files
    if (newFiles.length > 0) {
      validateFilesOnServer(newFiles);
    }
  };

  // Get image dimensions
  const getImageDimensions = (file) => {
    return new Promise((resolve, reject) => {
      const img = new Image();
      const url = URL.createObjectURL(file);

      img.onload = () => {
        URL.revokeObjectURL(url);
        resolve({ width: img.width, height: img.height });
      };

      img.onerror = () => {
        URL.revokeObjectURL(url);
        reject(new Error('Failed to load image'));
      };

      img.src = url;
    });
  };

  // Create preview URL
  const createPreview = (file) => {
    return new Promise((resolve) => {
      const reader = new FileReader();
      reader.onloadend = () => resolve(reader.result);
      reader.readAsDataURL(file);
    });
  };

  // Validate files on server
  const validateFilesOnServer = async (files) => {
    setIsValidating(true);
    const errors = { ...validationErrors };

    for (const { id, file } of files) {
      try {
        const result = await validationService.validateImage(file);
        if (!result.valid) {
          errors[id] = result.errors?.[0]?.message || 'Server validation failed';
        }
      } catch (error) {
        errors[id] = 'Server validation failed. Please try again.';
      }
    }

    setValidationErrors(errors);
    setIsValidating(false);
  };

  // Handle drag events
  const handleDragEnter = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFileSelect(files);
    }
  };

  // Handle file input change
  const handleInputChange = (e) => {
    const files = e.target.files;
    if (files.length > 0) {
      handleFileSelect(files);
    }
  };

  // Remove file
  const removeFile = (fileId) => {
    setSelectedFiles(selectedFiles.filter(f => f.id !== fileId));
    setPreviews(previews.filter(p => p.id !== fileId));
    
    // Remove validation error if exists
    const errors = { ...validationErrors };
    delete errors[fileId];
    setValidationErrors(errors);

    // Remove upload progress if exists
    const progress = { ...uploadProgress };
    delete progress[fileId];
    setUploadProgress(progress);
  };

  // Upload files
  const handleUpload = async () => {
    // Filter out files with validation errors
    const validFiles = selectedFiles.filter(f => !validationErrors[f.id]);

    if (validFiles.length === 0) {
      setValidationErrors({
        general: 'No valid files to upload. Please fix validation errors.'
      });
      return;
    }

    // Simulate upload with progress
    for (const { id, file } of validFiles) {
      try {
        // Update progress
        setUploadProgress(prev => ({ ...prev, [id]: 0 }));

        // Simulate upload progress
        for (let progress = 0; progress <= 100; progress += 10) {
          await new Promise(resolve => setTimeout(resolve, 100));
          setUploadProgress(prev => ({ ...prev, [id]: progress }));
        }

        // Call onUploadComplete callback
        if (onUploadComplete) {
          onUploadComplete({ id, file, success: true });
        }
      } catch (error) {
        setValidationErrors(prev => ({
          ...prev,
          [id]: 'Upload failed. Please try again.'
        }));
        setUploadProgress(prev => {
          const newProgress = { ...prev };
          delete newProgress[id];
          return newProgress;
        });
      }
    }
  };

  // Clear all files
  const clearAll = () => {
    setSelectedFiles([]);
    setPreviews([]);
    setValidationErrors({});
    setUploadProgress({});
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  // Check if any file is uploading
  const isUploading = Object.keys(uploadProgress).length > 0;

  // Check if all files have errors
  const hasValidFiles = selectedFiles.some(f => !validationErrors[f.id]);

  return (
    <div className="image-upload-container">
      {/* Drop Zone */}
      <div
        className={`drop-zone ${isDragging ? 'dragging' : ''} ${selectedFiles.length > 0 ? 'has-files' : ''}`}
        onDragEnter={handleDragEnter}
        onDragLeave={handleDragLeave}
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        role="button"
        tabIndex={0}
        aria-label="Upload images"
      >
        <input
          ref={fileInputRef}
          type="file"
          accept="image/jpeg,image/png,image/webp"
          multiple
          onChange={handleInputChange}
          style={{ display: 'none' }}
          aria-label="File input"
        />

        <div className="drop-zone-content">
          <div className="drop-zone-icon">📁</div>
          <p className="drop-zone-title">
            {selectedFiles.length > 0
              ? 'Add more images'
              : 'Drag and drop images here'}
          </p>
          <p className="drop-zone-subtitle">
            or click to browse
          </p>
          <p className="drop-zone-info">
            Supported: JPEG, PNG, WebP • 10KB - 10MB • 640x480 to 4096x4096
          </p>
          <p className="drop-zone-limit">
            Maximum {maxFiles} images • {selectedFiles.length} selected
          </p>
        </div>
      </div>

      {/* General Error */}
      {validationErrors.general && (
        <div className="validation-error-general" role="alert">
          {validationErrors.general}
        </div>
      )}

      {/* Validation Status */}
      {isValidating && (
        <div className="validation-status">
          <span className="spinner" aria-hidden="true"></span>
          Validating images...
        </div>
      )}

      {/* Preview Grid */}
      {previews.length > 0 && (
        <div className="preview-grid">
          {previews.map((preview) => {
            const fileData = selectedFiles.find(f => f.id === preview.id);
            const hasError = validationErrors[preview.id];
            const progress = uploadProgress[preview.id];

            return (
              <div
                key={preview.id}
                className={`preview-card ${hasError ? 'has-error' : ''} ${progress !== undefined ? 'uploading' : ''}`}
              >
                <div className="preview-image-wrapper">
                  <img
                    src={preview.url}
                    alt="Preview"
                    className="preview-image"
                  />
                  {progress !== undefined && (
                    <div className="upload-progress-overlay">
                      <div className="upload-progress-bar">
                        <div
                          className="upload-progress-fill"
                          style={{ width: `${progress}%` }}
                        />
                      </div>
                      <span className="upload-progress-text">{progress}%</span>
                    </div>
                  )}
                </div>

                <div className="preview-info">
                  <p className="preview-filename">{fileData?.file.name}</p>
                  <p className="preview-details">
                    {preview.dimensions.width} × {preview.dimensions.height} •{' '}
                    {(fileData?.file.size / 1024).toFixed(1)} KB
                  </p>

                  {hasError && (
                    <p className="preview-error" role="alert">
                      {validationErrors[preview.id]}
                    </p>
                  )}
                </div>

                {progress === undefined && (
                  <button
                    className="preview-remove"
                    onClick={(e) => {
                      e.stopPropagation();
                      removeFile(preview.id);
                    }}
                    aria-label="Remove image"
                    disabled={isUploading}
                  >
                    ✕
                  </button>
                )}
              </div>
            );
          })}
        </div>
      )}

      {/* Action Buttons */}
      {selectedFiles.length > 0 && (
        <div className="upload-actions">
          <button
            className="upload-button"
            onClick={handleUpload}
            disabled={!hasValidFiles || isUploading || isValidating}
          >
            {isUploading ? (
              <>
                <span className="spinner" aria-hidden="true"></span>
                Uploading...
              </>
            ) : (
              `Upload ${selectedFiles.filter(f => !validationErrors[f.id]).length} Image${selectedFiles.filter(f => !validationErrors[f.id]).length !== 1 ? 's' : ''}`
            )}
          </button>

          <button
            className="clear-button"
            onClick={clearAll}
            disabled={isUploading}
          >
            Clear All
          </button>
        </div>
      )}
    </div>
  );
}

export default ImageUpload;
