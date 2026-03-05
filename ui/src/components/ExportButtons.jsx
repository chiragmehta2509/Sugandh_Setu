import { useState } from 'react';
import { reportService } from '../services/reportService';
import { useLanguage } from '../contexts/LanguageContext';

function ExportButtons({ analysisId, filename }) {
  const [exporting, setExporting] = useState(null);
  const { language } = useLanguage();

  const handleExport = async (format) => {
    setExporting(format);
    try {
      const report = await reportService.generateAnalysisReport(analysisId, format, language);
      
      // Create download link
      const downloadUrl = report.download_url || `/api/v1/reports/download/${report.report_id}`;
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.download = `${filename}_analysis.${format}`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    } catch (error) {
      console.error(`Export failed for ${format}:`, error);
      alert(`Failed to export as ${format.toUpperCase()}. Please try again.`);
    } finally {
      setExporting(null);
    }
  };

  return (
    <div className="export-buttons">
      <button
        onClick={() => handleExport('pdf')}
        disabled={exporting !== null}
        className="export-button pdf"
      >
        {exporting === 'pdf' ? 'Exporting...' : 'Export PDF'}
      </button>
      <button
        onClick={() => handleExport('json')}
        disabled={exporting !== null}
        className="export-button json"
      >
        {exporting === 'json' ? 'Exporting...' : 'Export JSON'}
      </button>
      <button
        onClick={() => handleExport('csv')}
        disabled={exporting !== null}
        className="export-button csv"
      >
        {exporting === 'csv' ? 'Exporting...' : 'Export CSV'}
      </button>
    </div>
  );
}

export default ExportButtons;
