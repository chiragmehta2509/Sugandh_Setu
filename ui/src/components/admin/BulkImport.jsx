import React, { useState } from 'react';
import { validateCSVFile } from '../../utils/adminValidators';
import './BulkImport.css';

const BulkImport = ({ onImport, onCancel }) => {
  const [file, setFile] = useState(null);
  const [error, setError] = useState(null);
  const [importing, setImporting] = useState(false);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    const validationError = validateCSVFile(selectedFile);
    
    if (validationError) {
      setError(validationError);
      setFile(null);
    } else {
      setError(null);
      setFile(selectedFile);
    }
  };

  const handleImport = async () => {
    if (!file) {
      setError('Please select a file');
      return;
    }

    setImporting(true);
    try {
      await onImport(file);
    } catch (err) {
      setError(err.message || 'Import failed');
    } finally {
      setImporting(false);
    }
  };

  return (
    <div className="bulk-import">
      <h2>Bulk Import Collection Centers</h2>
      
      <div className="import-instructions">
        <p>Upload a CSV file with the following columns:</p>
        <code>name,address,latitude,longitude,phone,operating_hours,capacity_kg,is_active</code>
        <p className="note">Note: latitude (8-37), longitude (68-97), phone (10 digits)</p>
      </div>

      <div className="file-input-group">
        <input
          type="file"
          accept=".csv"
          onChange={handleFileChange}
          id="csv-file"
          className="file-input"
        />
        <label htmlFor="csv-file" className="file-label">
          {file ? file.name : 'Choose CSV file'}
        </label>
      </div>

      {error && <div className="import-error">{error}</div>}

      <div className="import-actions">
        <button onClick={onCancel} className="btn-cancel" disabled={importing}>
          Cancel
        </button>
        <button 
          onClick={handleImport} 
          className="btn-import" 
          disabled={!file || importing}
        >
          {importing ? 'Importing...' : 'Import'}
        </button>
      </div>
    </div>
  );
};

export default BulkImport;
