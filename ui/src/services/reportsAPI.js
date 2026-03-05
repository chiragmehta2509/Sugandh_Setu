import api from './api';

/**
 * Reports API Service
 * Handles all report generation-related API calls
 */

/**
 * Generate submission report PDF
 * @param {string} submissionId - Submission ID
 * @param {boolean} includeImage - Whether to include image in PDF
 * @returns {Promise<Blob>} PDF blob
 */
export const generateReport = async (submissionId, includeImage = true) => {
  try {
    const params = { include_image: includeImage };
    
    const response = await api.get(`/reports/submission/${submissionId}`, {
      params,
      responseType: 'blob'
    });
    
    return response.data;
  } catch (error) {
    console.error('Error generating report:', error);
    throw error;
  }
};

/**
 * Download certificate PDF
 * @param {string} certificateId - Certificate ID
 * @returns {Promise<Blob>} Certificate PDF blob
 */
export const downloadCertificate = async (certificateId) => {
  try {
    const response = await api.post(
      `/certificates/download/${certificateId}`,
      {},
      { responseType: 'blob' }
    );
    
    return response.data;
  } catch (error) {
    console.error('Error downloading certificate:', error);
    throw error;
  }
};

/**
 * Helper function to download blob as file
 * @param {Blob} blob - File blob
 * @param {string} filename - Filename for download
 */
export const downloadBlob = (blob, filename) => {
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  window.URL.revokeObjectURL(url);
};

export default {
  generateReport,
  downloadCertificate,
  downloadBlob
};
