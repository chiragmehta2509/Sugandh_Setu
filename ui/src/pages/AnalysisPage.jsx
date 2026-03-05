import { useState } from 'react';
import Layout from '../components/Layout';
import ImageUpload from '../components/ImageUpload';
import GPSLocationCapture from '../components/GPSLocationCapture';
import LanguageSelector from '../components/LanguageSelector';
import FragranceScoreGauge from '../components/FragranceScoreGauge';
import ScoreBreakdownChart from '../components/ScoreBreakdownChart';
import EconomicProjectionCard from '../components/EconomicProjectionCard';
import EnvironmentalImpactCard from '../components/EnvironmentalImpactCard';
import ExportButtons from '../components/ExportButtons';
import FeedbackModal from '../components/FeedbackModal';

function AnalysisPage() {
  const [uploadedImages, setUploadedImages] = useState([]);
  const [analysisResults, setAnalysisResults] = useState([]);
  const [location, setLocation] = useState(null);
  const [feedbackModalOpen, setFeedbackModalOpen] = useState(false);
  const [selectedAnalysisForFeedback, setSelectedAnalysisForFeedback] = useState(null);

  const handleUploadComplete = (uploadData) => {
    console.log('Upload complete:', uploadData);
    
    // Add to uploaded images
    setUploadedImages(prev => [...prev, uploadData]);

    // Simulate analysis result with enhanced data
    setTimeout(() => {
      const mockResult = {
        id: uploadData.id,
        filename: uploadData.file.name,
        status: 'completed',
        wasteClassification: {
          primaryType: 'flower_waste',
          confidence: 0.95,
          secondaryTypes: ['leaf_waste'],
        },
        fragranceScore: {
          overallScore: 8.2,
          intensity: 7.5,
          quality: 8.9,
          longevity: 8.0,
        },
        economicProjection: {
          estimatedValueInr: 1250,
          marketDemand: 'high',
          processingCostInr: 300,
          netValueInr: 950,
        },
        environmentalImpact: {
          co2ReductionKg: 2.5,
          wasteDivertedKg: 5.0,
          resourceConservationScore: 7.8,
        },
        timestamp: new Date().toISOString(),
      };
      setAnalysisResults(prev => [...prev, mockResult]);
    }, 2000);
  };

  const handleLocationCapture = (locationData) => {
    console.log('Location captured:', locationData);
    setLocation(locationData);
  };

  const handleOpenFeedback = (result) => {
    setSelectedAnalysisForFeedback(result);
    setFeedbackModalOpen(true);
  };

  const handleCloseFeedback = () => {
    setFeedbackModalOpen(false);
    setSelectedAnalysisForFeedback(null);
  };

  return (
    <Layout>
      <div className="breadcrumb">
        <ol>
          <li><a href="/dashboard">Dashboard</a></li>
          <li>Analysis</li>
        </ol>
      </div>

      <div className="analysis-page">
        <div className="page-header">
          <div className="header-content">
            <h1>Waste Analysis</h1>
            <p className="page-description">
              Upload images of agricultural waste for AI-powered fragrance potential analysis
            </p>
          </div>
          <LanguageSelector />
        </div>

        <div className="analysis-section">
          <h2 className="section-title">Upload Images</h2>
          <ImageUpload 
            onUploadComplete={handleUploadComplete}
            maxFiles={5}
          />
        </div>

        <div className="analysis-section">
          <h2 className="section-title">Location Information</h2>
          <p className="section-description">
            Capture or enter the GPS coordinates where the waste sample was collected
          </p>
          <GPSLocationCapture 
            onLocationCapture={handleLocationCapture}
            initialLocation={location}
          />
          {location && (
            <div className="location-summary">
              <p className="summary-label">✓ Location captured:</p>
              <p className="summary-value">
                {location.latitude.toFixed(6)}°, {location.longitude.toFixed(6)}°
              </p>
            </div>
          )}
        </div>

        {uploadedImages.length > 0 && (
          <div className="analysis-section">
            <h2 className="section-title">
              Analysis Results ({analysisResults.length}/{uploadedImages.length})
            </h2>
            
            {analysisResults.length === 0 && (
              <div className="analysis-pending">
                <div className="spinner" aria-hidden="true"></div>
                <p>Analyzing images... This may take a few moments.</p>
              </div>
            )}

            {analysisResults.length > 0 && (
              <div className="results-grid">
                {analysisResults.map((result) => (
                  <div key={result.id} className="result-card enhanced">
                    <div className="result-header">
                      <h3 className="result-filename">{result.filename}</h3>
                      <span className={`result-status status-${result.status}`}>
                        {result.status}
                      </span>
                    </div>

                    <div className="result-content">
                      {/* Waste Classification Section */}
                      <div className="result-section classification">
                        <h4>Waste Classification</h4>
                        <div className="classification-content">
                          <p className="classification-type">
                            {result.wasteClassification.primaryType.replace('_', ' ')}
                          </p>
                          <div className="confidence-bar">
                            <div 
                              className="confidence-fill"
                              style={{ width: `${result.wasteClassification.confidence * 100}%` }}
                            />
                          </div>
                          <p className="classification-confidence">
                            Confidence: {(result.wasteClassification.confidence * 100).toFixed(1)}%
                          </p>
                          {result.wasteClassification.secondaryTypes && (
                            <p className="secondary-types">
                              Also detected: {result.wasteClassification.secondaryTypes.join(', ')}
                            </p>
                          )}
                        </div>
                      </div>

                      {/* Fragrance Score Section with Gauge */}
                      <div className="result-section fragrance">
                        <h4>Fragrance Score</h4>
                        <div className="fragrance-content">
                          <FragranceScoreGauge score={result.fragranceScore.overallScore} />
                          <ScoreBreakdownChart 
                            scores={{
                              intensity: result.fragranceScore.intensity,
                              quality: result.fragranceScore.quality,
                              longevity: result.fragranceScore.longevity,
                            }}
                          />
                        </div>
                      </div>

                      {/* Economic Projection Section */}
                      <div className="result-section economic">
                        <EconomicProjectionCard projection={result.economicProjection} />
                      </div>

                      {/* Environmental Impact Section */}
                      <div className="result-section environmental">
                        <EnvironmentalImpactCard impact={result.environmentalImpact} />
                      </div>
                    </div>

                    <div className="result-footer">
                      <ExportButtons 
                        analysisId={result.id} 
                        filename={result.filename.replace(/\.[^/.]+$/, '')}
                      />
                      <button
                        className="feedback-button"
                        onClick={() => handleOpenFeedback(result)}
                        aria-label="Provide feedback for this analysis"
                      >
                        <span className="feedback-button-icon">💬</span>
                        Provide Feedback
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Feedback Modal */}
      {selectedAnalysisForFeedback && (
        <FeedbackModal
          isOpen={feedbackModalOpen}
          onClose={handleCloseFeedback}
          analysisId={selectedAnalysisForFeedback.id}
          analysisName={selectedAnalysisForFeedback.filename}
        />
      )}
    </Layout>
  );
}

export default AnalysisPage;
