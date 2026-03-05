"""
Unit tests for WasteClassifier component.

Tests classification functionality, confidence scoring, manual review logic,
and integration with ML model service.

Requirements tested: 14.1, 14.2, 14.3, 14.4
"""

import pytest
from datetime import datetime
from unittest.mock import Mock

from core_module.classification import (
    WasteClassifier,
    WasteType,
    ClassificationResult
)


class TestWasteType:
    """Test WasteType enum."""
    
    def test_waste_type_values(self):
        """Test WasteType enum has correct values."""
        assert WasteType.CITRUS_FRUIT.value == "citrus_fruit"
        assert WasteType.NON_CITRUS_FRUIT.value == "non_citrus_fruit"
    
    def test_waste_type_from_string(self):
        """Test creating WasteType from string value."""
        assert WasteType("citrus_fruit") == WasteType.CITRUS_FRUIT
        assert WasteType("non_citrus_fruit") == WasteType.NON_CITRUS_FRUIT


class TestClassificationResult:
    """Test ClassificationResult dataclass."""
    
    def test_classification_result_creation(self):
        """Test creating a ClassificationResult instance."""
        now = datetime.utcnow()
        result = ClassificationResult(
            waste_type=WasteType.CITRUS_FRUIT,
            confidence=0.85,
            needs_review=False,
            classified_at=now
        )
        
        assert result.waste_type == WasteType.CITRUS_FRUIT
        assert result.confidence == 0.85
        assert result.needs_review is False
        assert result.classified_at == now
    
    def test_classification_result_confidence_validation(self):
        """Test confidence must be between 0.0 and 1.0."""
        now = datetime.utcnow()
        
        # Valid confidence values
        ClassificationResult(
            waste_type=WasteType.CITRUS_FRUIT,
            confidence=0.0,
            needs_review=True,
            classified_at=now
        )
        
        ClassificationResult(
            waste_type=WasteType.CITRUS_FRUIT,
            confidence=0.5,
            needs_review=True,
            classified_at=now
        )
        
        ClassificationResult(
            waste_type=WasteType.CITRUS_FRUIT,
            confidence=1.0,
            needs_review=False,
            classified_at=now
        )
        
        # Invalid confidence values
        with pytest.raises(ValueError, match="Confidence must be between 0.0 and 1.0"):
            ClassificationResult(
                waste_type=WasteType.CITRUS_FRUIT,
                confidence=-0.1,
                needs_review=True,
                classified_at=now
            )
        
        with pytest.raises(ValueError, match="Confidence must be between 0.0 and 1.0"):
            ClassificationResult(
                waste_type=WasteType.CITRUS_FRUIT,
                confidence=1.5,
                needs_review=False,
                classified_at=now
            )


class TestWasteClassifier:
    """Test WasteClassifier class."""
    
    @pytest.fixture
    def mock_model_service(self):
        """Create a mock model service."""
        return Mock()
    
    @pytest.fixture
    def classifier(self, mock_model_service):
        """Create a WasteClassifier instance with mock model service."""
        return WasteClassifier(model_service=mock_model_service)
    
    def test_classifier_initialization(self, mock_model_service):
        """Test WasteClassifier initialization."""
        classifier = WasteClassifier(model_service=mock_model_service)
        assert classifier.model_service == mock_model_service
        assert classifier.MANUAL_REVIEW_THRESHOLD == 0.70
    
    def test_classify_waste_citrus_high_confidence(self, classifier, mock_model_service):
        """Test classifying citrus fruit with high confidence."""
        # Mock model service to return citrus with high confidence
        mock_model_service.predict.return_value = ("citrus_fruit", 0.95)
        
        result = classifier.classify_waste("/path/to/image.jpg")
        
        # Verify model service was called
        mock_model_service.predict.assert_called_once_with("/path/to/image.jpg")
        
        # Verify result
        assert result.waste_type == WasteType.CITRUS_FRUIT
        assert result.confidence == 0.95
        assert result.needs_review is False
        assert isinstance(result.classified_at, datetime)
    
    def test_classify_waste_non_citrus_high_confidence(self, classifier, mock_model_service):
        """Test classifying non-citrus fruit with high confidence."""
        # Mock model service to return non-citrus with high confidence
        mock_model_service.predict.return_value = ("non_citrus_fruit", 0.88)
        
        result = classifier.classify_waste("/path/to/image.jpg")
        
        # Verify result
        assert result.waste_type == WasteType.NON_CITRUS_FRUIT
        assert result.confidence == 0.88
        assert result.needs_review is False
    
    def test_classify_waste_low_confidence_needs_review(self, classifier, mock_model_service):
        """Test classification with low confidence flags for manual review."""
        # Mock model service to return result with low confidence
        mock_model_service.predict.return_value = ("citrus_fruit", 0.65)
        
        result = classifier.classify_waste("/path/to/image.jpg")
        
        # Verify result is flagged for manual review
        assert result.waste_type == WasteType.CITRUS_FRUIT
        assert result.confidence == 0.65
        assert result.needs_review is True
    
    def test_classify_waste_threshold_confidence(self, classifier, mock_model_service):
        """Test classification at exactly 70% confidence threshold."""
        # At threshold (0.70), should NOT need review
        mock_model_service.predict.return_value = ("non_citrus_fruit", 0.70)
        
        result = classifier.classify_waste("/path/to/image.jpg")
        
        assert result.confidence == 0.70
        assert result.needs_review is False
        
        # Just below threshold (0.69), should need review
        mock_model_service.predict.return_value = ("non_citrus_fruit", 0.69)
        
        result = classifier.classify_waste("/path/to/image.jpg")
        
        assert result.confidence == 0.69
        assert result.needs_review is True
    
    def test_classify_waste_empty_image_path(self, classifier):
        """Test classify_waste raises ValueError for empty image path."""
        with pytest.raises(ValueError, match="image_path cannot be empty or None"):
            classifier.classify_waste("")
        
        with pytest.raises(ValueError, match="image_path cannot be empty or None"):
            classifier.classify_waste(None)
    
    def test_classify_waste_invalid_waste_type_from_model(self, classifier, mock_model_service):
        """Test classify_waste raises ValueError for invalid waste type from model."""
        # Mock model service to return invalid waste type
        mock_model_service.predict.return_value = ("invalid_type", 0.85)
        
        with pytest.raises(ValueError, match="Invalid waste type 'invalid_type'"):
            classifier.classify_waste("/path/to/image.jpg")
    
    def test_needs_manual_review_below_threshold(self, classifier):
        """Test needs_manual_review returns True for confidence below 70%."""
        assert classifier.needs_manual_review(0.0) is True
        assert classifier.needs_manual_review(0.50) is True
        assert classifier.needs_manual_review(0.69) is True
        assert classifier.needs_manual_review(0.6999) is True
    
    def test_needs_manual_review_at_or_above_threshold(self, classifier):
        """Test needs_manual_review returns False for confidence at or above 70%."""
        assert classifier.needs_manual_review(0.70) is False
        assert classifier.needs_manual_review(0.75) is False
        assert classifier.needs_manual_review(0.85) is False
        assert classifier.needs_manual_review(0.95) is False
        assert classifier.needs_manual_review(1.0) is False
    
    def test_classify_waste_with_various_confidence_levels(self, classifier, mock_model_service):
        """Test classification with various confidence levels."""
        test_cases = [
            ("citrus_fruit", 0.0, True),
            ("citrus_fruit", 0.50, True),
            ("citrus_fruit", 0.69, True),
            ("citrus_fruit", 0.70, False),
            ("citrus_fruit", 0.85, False),
            ("citrus_fruit", 1.0, False),
            ("non_citrus_fruit", 0.65, True),
            ("non_citrus_fruit", 0.75, False),
        ]
        
        for waste_type_str, confidence, expected_needs_review in test_cases:
            mock_model_service.predict.return_value = (waste_type_str, confidence)
            
            result = classifier.classify_waste("/path/to/image.jpg")
            
            assert result.waste_type.value == waste_type_str
            assert result.confidence == confidence
            assert result.needs_review == expected_needs_review
    
    def test_classify_waste_timestamp_is_recent(self, classifier, mock_model_service):
        """Test that classified_at timestamp is recent."""
        mock_model_service.predict.return_value = ("citrus_fruit", 0.85)
        
        before = datetime.utcnow()
        result = classifier.classify_waste("/path/to/image.jpg")
        after = datetime.utcnow()
        
        # Verify timestamp is between before and after
        assert before <= result.classified_at <= after
    
    def test_classify_waste_multiple_calls(self, classifier, mock_model_service):
        """Test multiple classification calls work correctly."""
        # First call
        mock_model_service.predict.return_value = ("citrus_fruit", 0.90)
        result1 = classifier.classify_waste("/path/to/image1.jpg")
        
        assert result1.waste_type == WasteType.CITRUS_FRUIT
        assert result1.confidence == 0.90
        
        # Second call with different result
        mock_model_service.predict.return_value = ("non_citrus_fruit", 0.75)
        result2 = classifier.classify_waste("/path/to/image2.jpg")
        
        assert result2.waste_type == WasteType.NON_CITRUS_FRUIT
        assert result2.confidence == 0.75
        
        # Verify both calls were made
        assert mock_model_service.predict.call_count == 2


class TestWasteClassifierIntegration:
    """Integration tests for WasteClassifier with realistic scenarios."""
    
    def test_submission_workflow_high_confidence(self):
        """Test complete submission workflow with high confidence classification."""
        # Create mock model service
        model_service = Mock()
        model_service.predict.return_value = ("citrus_fruit", 0.92)
        
        # Create classifier
        classifier = WasteClassifier(model_service=model_service)
        
        # Simulate submission
        image_path = "/uploads/user123/waste_image.jpg"
        result = classifier.classify_waste(image_path)
        
        # Verify classification
        assert result.waste_type == WasteType.CITRUS_FRUIT
        assert result.confidence == 0.92
        assert result.needs_review is False
        
        # In real workflow, this would proceed to:
        # - Award points
        # - Generate product recommendations
        # - Create submission record
    
    def test_submission_workflow_low_confidence(self):
        """Test complete submission workflow with low confidence requiring review."""
        # Create mock model service
        model_service = Mock()
        model_service.predict.return_value = ("non_citrus_fruit", 0.62)
        
        # Create classifier
        classifier = WasteClassifier(model_service=model_service)
        
        # Simulate submission
        image_path = "/uploads/user456/waste_image.jpg"
        result = classifier.classify_waste(image_path)
        
        # Verify classification
        assert result.waste_type == WasteType.NON_CITRUS_FRUIT
        assert result.confidence == 0.62
        assert result.needs_review is True
        
        # In real workflow, this would:
        # - Flag submission for manual review
        # - Notify admin
        # - Hold points award until review complete
    
    def test_batch_classification(self):
        """Test classifying multiple images in sequence."""
        model_service = Mock()
        classifier = WasteClassifier(model_service=model_service)
        
        # Simulate batch of images
        images = [
            ("/path/img1.jpg", "citrus_fruit", 0.95),
            ("/path/img2.jpg", "non_citrus_fruit", 0.88),
            ("/path/img3.jpg", "citrus_fruit", 0.65),
        ]
        
        results = []
        for image_path, expected_type, confidence in images:
            model_service.predict.return_value = (expected_type, confidence)
            result = classifier.classify_waste(image_path)
            results.append(result)
        
        # Verify all classifications
        assert len(results) == 3
        assert results[0].waste_type == WasteType.CITRUS_FRUIT
        assert results[0].needs_review is False
        assert results[1].waste_type == WasteType.NON_CITRUS_FRUIT
        assert results[1].needs_review is False
        assert results[2].waste_type == WasteType.CITRUS_FRUIT
        assert results[2].needs_review is True
