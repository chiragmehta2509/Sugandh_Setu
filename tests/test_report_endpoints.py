"""
Tests for report generation API endpoints.

Tests the /api/v1/reports/* endpoints for generating and downloading
analysis, activity, and environmental reports.
"""

import pytest
import json
import gzip
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from flask import Flask

from core_module.api.blueprints.reports import reports_bp, _report_storage
from core_module.reports.models import (
    Report, ReportFormat, TimePeriod, GeographicLevel
)
from core_module.reports.generator import ReportGenerator


@pytest.fixture
def app():
    """Create Flask app for testing."""
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.register_blueprint(reports_bp, url_prefix='/api/v1/reports')
    
    # Mock report generator
    mock_db_manager = Mock()
    report_generator = ReportGenerator(mock_db_manager)
    app.config['report_generator'] = report_generator
    
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def mock_auth():
    """Mock authentication middleware."""
    with patch('core_module.api.blueprints.reports.require_auth') as mock:
        # Make decorator pass through
        mock.side_effect = lambda f: f
        yield mock


@pytest.fixture
def mock_db_manager():
    """Create mock database manager."""
    mock = Mock()
    return mock


@pytest.fixture
def sample_analysis_data():
    """Sample analysis data for testing."""
    return {
        'analysis_id': 'test-analysis-123',
        'user_id': 'test-user-456',
        'image_id': 'test-image-789',
        'waste_classification': {
            'primary_type': 'flower_waste',
            'confidence': 0.95,
            'secondary_types': ['leaf_waste']
        },
        'fragrance_score': {
            'overall_score': 8.2,
            'intensity': 7.5,
            'quality': 8.9,
            'longevity': 8.0
        },
        'economic_projection': {
            'estimated_value_inr': 1250.0,
            'market_demand': 'high',
            'processing_cost_inr': 300.0,
            'net_value_inr': 950.0
        },
        'environmental_impact': {
            'co2_reduction_kg': 2.5,
            'waste_diverted_kg': 5.0,
            'resource_conservation_score': 7.8
        },
        'gps_coordinates': None,
        'created_at': datetime.utcnow(),
        'processing_time_ms': 450
    }


class TestAnalysisReportEndpoint:
    """Tests for POST /api/v1/reports/analysis endpoint."""
    
    def test_generate_analysis_report_json_success(self, client, mock_auth, mock_db_manager, sample_analysis_data, app):
        """Test successful analysis report generation in JSON format."""
        # Setup mock database response
        mock_result = Mock()
        mock_result.rows = [(
            sample_analysis_data['analysis_id'],
            sample_analysis_data['user_id'],
            sample_analysis_data['image_id'],
            sample_analysis_data['waste_classification'],
            sample_analysis_data['fragrance_score'],
            sample_analysis_data['economic_projection'],
            sample_analysis_data['environmental_impact'],
            sample_analysis_data['gps_coordinates'],
            sample_analysis_data['created_at'],
            sample_analysis_data['processing_time_ms']
        )]
        mock_db_manager.execute_query.return_value = mock_result
        
        # Update app config with mocked db_manager
        report_generator = ReportGenerator(mock_db_manager)
        app.config['report_generator'] = report_generator
        
        # Make request
        response = client.post('/api/v1/reports/analysis', json={
            'analysis_id': 'test-analysis-123',
            'format': 'json',
            'language': 'en'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert 'report_id' in data
        assert data['format'] == 'json'
        assert 'size_bytes' in data
        assert 'download_url' in data
        assert 'generated_at' in data
        assert data['version'] == '1.0'
    
    def test_generate_analysis_report_csv_success(self, client, mock_auth, mock_db_manager, sample_analysis_data, app):
        """Test successful analysis report generation in CSV format."""
        mock_result = Mock()
        mock_result.rows = [(
            sample_analysis_data['analysis_id'],
            sample_analysis_data['user_id'],
            sample_analysis_data['image_id'],
            sample_analysis_data['waste_classification'],
            sample_analysis_data['fragrance_score'],
            sample_analysis_data['economic_projection'],
            sample_analysis_data['environmental_impact'],
            sample_analysis_data['gps_coordinates'],
            sample_analysis_data['created_at'],
            sample_analysis_data['processing_time_ms']
        )]
        mock_db_manager.execute_query.return_value = mock_result
        
        report_generator = ReportGenerator(mock_db_manager)
        app.config['report_generator'] = report_generator
        
        response = client.post('/api/v1/reports/analysis', json={
            'analysis_id': 'test-analysis-123',
            'format': 'csv'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['format'] == 'csv'
    
    def test_generate_analysis_report_missing_analysis_id(self, client, mock_auth):
        """Test error when analysis_id is missing."""
        response = client.post('/api/v1/reports/analysis', json={
            'format': 'json'
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error_code'] == 'MISSING_PARAMETER'
    
    def test_generate_analysis_report_invalid_format(self, client, mock_auth):
        """Test error when format is invalid."""
        response = client.post('/api/v1/reports/analysis', json={
            'analysis_id': 'test-123',
            'format': 'xml'
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error_code'] == 'INVALID_FORMAT'
    
    def test_generate_analysis_report_not_found(self, client, mock_auth, mock_db_manager, app):
        """Test error when analysis not found."""
        mock_result = Mock()
        mock_result.rows = []
        mock_db_manager.execute_query.return_value = mock_result
        
        report_generator = ReportGenerator(mock_db_manager)
        app.config['report_generator'] = report_generator
        
        response = client.post('/api/v1/reports/analysis', json={
            'analysis_id': 'nonexistent',
            'format': 'json'
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'not found' in data['error'].lower()
    
    def test_generate_analysis_report_no_body(self, client, mock_auth):
        """Test error when request body is missing."""
        response = client.post('/api/v1/reports/analysis')
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error_code'] == 'INVALID_REQUEST'


class TestActivityReportEndpoint:
    """Tests for POST /api/v1/reports/activity endpoint."""
    
    def test_generate_activity_report_success(self, client, mock_auth, mock_db_manager, app):
        """Test successful activity report generation."""
        # Mock count query
        count_result = Mock()
        count_result.rows = [(150,)]
        
        # Mock data query
        data_result = Mock()
        data_result.rows = [
            ('log-1', 'user-123', 'upload', datetime.utcnow(), {}, '192.168.1.1', True),
            ('log-2', 'user-123', 'analysis', datetime.utcnow(), {}, '192.168.1.1', True),
        ]
        
        mock_db_manager.execute_query.side_effect = [count_result, data_result]
        
        report_generator = ReportGenerator(mock_db_manager)
        app.config['report_generator'] = report_generator
        
        response = client.post('/api/v1/reports/activity', json={
            'user_id': 'user-123',
            'time_period': 'weekly',
            'format': 'json',
            'page': 1,
            'page_size': 100
        })
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert 'report_id' in data
        assert data['format'] == 'json'
        assert data['total_records'] == 150
        assert data['page'] == 1
        assert data['page_size'] == 100
        assert data['total_pages'] == 2
    
    def test_generate_activity_report_custom_period(self, client, mock_auth, mock_db_manager, app):
        """Test activity report with custom time period."""
        count_result = Mock()
        count_result.rows = [(50,)]
        
        data_result = Mock()
        data_result.rows = []
        
        mock_db_manager.execute_query.side_effect = [count_result, data_result]
        
        report_generator = ReportGenerator(mock_db_manager)
        app.config['report_generator'] = report_generator
        
        response = client.post('/api/v1/reports/activity', json={
            'user_id': 'user-123',
            'time_period': 'custom',
            'start_date': '2024-01-01T00:00:00Z',
            'end_date': '2024-01-31T23:59:59Z',
            'format': 'json'
        })
        
        assert response.status_code == 200
    
    def test_generate_activity_report_missing_user_id(self, client, mock_auth):
        """Test error when user_id is missing."""
        response = client.post('/api/v1/reports/activity', json={
            'time_period': 'weekly'
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error_code'] == 'MISSING_PARAMETER'
    
    def test_generate_activity_report_invalid_time_period(self, client, mock_auth):
        """Test error when time_period is invalid."""
        response = client.post('/api/v1/reports/activity', json={
            'user_id': 'user-123',
            'time_period': 'yearly'
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error_code'] == 'INVALID_PARAMETER'
    
    def test_generate_activity_report_page_size_limit(self, client, mock_auth):
        """Test error when page_size exceeds limit."""
        response = client.post('/api/v1/reports/activity', json={
            'user_id': 'user-123',
            'time_period': 'weekly',
            'page_size': 2000
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error_code'] == 'INVALID_PARAMETER'
        assert 'page_size' in data['error'].lower()


class TestEnvironmentalReportEndpoint:
    """Tests for POST /api/v1/reports/environmental endpoint."""
    
    def test_generate_environmental_report_success(self, client, mock_auth, mock_db_manager, app):
        """Test successful environmental report generation."""
        mock_result = Mock()
        mock_result.rows = [(100, 2500.0, 5000.0, 8.5)]
        mock_db_manager.execute_query.return_value = mock_result
        
        report_generator = ReportGenerator(mock_db_manager)
        app.config['report_generator'] = report_generator
        
        response = client.post('/api/v1/reports/environmental', json={
            'geographic_level': 'district',
            'region_id': 'district-123',
            'time_period': 'monthly',
            'format': 'json'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert 'report_id' in data
        assert data['format'] == 'json'
        assert 'metrics' in data
        assert 'total_waste_processed_kg' in data['metrics']
        assert 'co2_reduction_kg' in data['metrics']
    
    def test_generate_environmental_report_missing_geographic_level(self, client, mock_auth):
        """Test error when geographic_level is missing."""
        response = client.post('/api/v1/reports/environmental', json={
            'region_id': 'region-123'
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error_code'] == 'MISSING_PARAMETER'
    
    def test_generate_environmental_report_missing_region_id(self, client, mock_auth):
        """Test error when region_id is missing."""
        response = client.post('/api/v1/reports/environmental', json={
            'geographic_level': 'state'
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error_code'] == 'MISSING_PARAMETER'
    
    def test_generate_environmental_report_invalid_geographic_level(self, client, mock_auth):
        """Test error when geographic_level is invalid."""
        response = client.post('/api/v1/reports/environmental', json={
            'geographic_level': 'country',
            'region_id': 'region-123'
        })
        
        assert response.status_code == 400
        data = response.get_json()
        assert data['error_code'] == 'INVALID_PARAMETER'


class TestReportDownloadEndpoint:
    """Tests for GET /api/v1/reports/download/<report_id> endpoint."""
    
    def test_download_report_success(self, client, mock_auth):
        """Test successful report download."""
        # Create a test report
        test_content = b'{"test": "data"}'
        compressed_content = gzip.compress(test_content)
        
        test_report = Report(
            report_id='test-report-123',
            report_type='analysis',
            format=ReportFormat.JSON,
            content=compressed_content,
            size_bytes=len(compressed_content),
            generated_at=datetime.utcnow(),
            version='1.0',
            metadata={}
        )
        
        # Store report
        _report_storage['test-report-123'] = test_report
        
        # Download report
        response = client.get('/api/v1/reports/download/test-report-123')
        
        assert response.status_code == 200
        assert response.headers['Content-Type'] == 'application/json'
        assert response.headers['Content-Encoding'] == 'gzip'
        assert 'Content-Disposition' in response.headers
        
        # Clean up
        del _report_storage['test-report-123']
    
    def test_download_report_not_found(self, client, mock_auth):
        """Test error when report not found."""
        response = client.get('/api/v1/reports/download/nonexistent')
        
        assert response.status_code == 404
        data = response.get_json()
        assert data['error_code'] == 'REPORT_NOT_FOUND'
    
    def test_download_csv_report(self, client, mock_auth):
        """Test downloading CSV format report."""
        test_content = b'field,value\ntest,123'
        compressed_content = gzip.compress(test_content)
        
        test_report = Report(
            report_id='test-csv-report',
            report_type='activity',
            format=ReportFormat.CSV,
            content=compressed_content,
            size_bytes=len(compressed_content),
            generated_at=datetime.utcnow(),
            version='1.0',
            metadata={}
        )
        
        _report_storage['test-csv-report'] = test_report
        
        response = client.get('/api/v1/reports/download/test-csv-report')
        
        assert response.status_code == 200
        assert response.headers['Content-Type'] == 'text/csv'
        
        # Clean up
        del _report_storage['test-csv-report']


class TestReportCompression:
    """Tests for report compression and size optimization."""
    
    def test_report_compression_reduces_size(self, mock_db_manager, sample_analysis_data):
        """Test that compression reduces report size."""
        mock_result = Mock()
        mock_result.rows = [(
            sample_analysis_data['analysis_id'],
            sample_analysis_data['user_id'],
            sample_analysis_data['image_id'],
            sample_analysis_data['waste_classification'],
            sample_analysis_data['fragrance_score'],
            sample_analysis_data['economic_projection'],
            sample_analysis_data['environmental_impact'],
            sample_analysis_data['gps_coordinates'],
            sample_analysis_data['created_at'],
            sample_analysis_data['processing_time_ms']
        )]
        mock_db_manager.execute_query.return_value = mock_result
        
        generator = ReportGenerator(mock_db_manager)
        report = generator.generate_analysis_report(
            'test-analysis-123',
            ReportFormat.JSON,
            'en'
        )
        
        # Compressed size should be less than original
        assert report.size_bytes < report.metadata['original_size']
        
        # Compression ratio should be at least 30% (target is 60%+)
        compression_ratio = 1 - (report.size_bytes / report.metadata['original_size'])
        assert compression_ratio >= 0.3


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
