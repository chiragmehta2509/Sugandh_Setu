"""
Waste Classifier component for citrus/non-citrus fruit classification.

This module provides the WasteClassifier class that categorizes waste images
as citrus fruit or non-citrus fruit using an ML model service. It returns
confidence scores and flags low-confidence results for manual review.

Requirements: 14.1, 14.2, 14.3, 14.4
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Protocol


class WasteType(Enum):
    """Waste type categories for classification."""
    CITRUS_FRUIT = "citrus_fruit"
    NON_CITRUS_FRUIT = "non_citrus_fruit"


@dataclass
class ClassificationResult:
    """
    Result of waste classification.
    
    Attributes:
        waste_type: Classified waste type (citrus or non-citrus fruit)
        confidence: Confidence score (0.0 to 1.0)
        needs_review: Whether manual review is required (confidence < 0.70)
        classified_at: Timestamp when classification was performed
    """
    waste_type: WasteType
    confidence: float
    needs_review: bool
    classified_at: datetime
    
    def __post_init__(self):
        """Validate confidence is within valid range."""
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"Confidence must be between 0.0 and 1.0, got {self.confidence}")


class ModelService(Protocol):
    """
    Protocol for ML model service dependency.
    
    This defines the interface that any ML model service must implement
    to be used with the WasteClassifier.
    """
    
    def predict(self, image_path: str) -> tuple[str, float]:
        """
        Predict waste type from image.
        
        Args:
            image_path: Path to the waste image file
            
        Returns:
            Tuple of (waste_type_string, confidence_score)
            where waste_type_string is "citrus_fruit" or "non_citrus_fruit"
            and confidence_score is a float between 0.0 and 1.0
        """
        ...


class WasteClassifier:
    """
    Waste classifier for citrus/non-citrus fruit categorization.
    
    This class integrates with an ML model service to classify waste images
    and determine if manual review is needed based on confidence thresholds.
    
    Requirements:
        - 14.1: Classify waste as citrus fruit or non-citrus fruit
        - 14.2: Return classification within 3 seconds
        - 14.3: Include confidence score with classification
        - 14.4: Flag results with confidence < 70% for manual review
    """
    
    # Manual review threshold: 70% confidence
    MANUAL_REVIEW_THRESHOLD = 0.70
    
    def __init__(self, model_service: ModelService):
        """
        Initialize waste classifier with ML model service.
        
        Args:
            model_service: ML model service implementing the ModelService protocol
        """
        self.model_service = model_service
    
    def classify_waste(self, image_path: str) -> ClassificationResult:
        """
        Classify waste image as citrus or non-citrus fruit.
        
        This method uses the ML model service to analyze the waste image
        and returns a classification result with confidence score and
        manual review flag.
        
        Args:
            image_path: Path to the waste image file
            
        Returns:
            ClassificationResult containing waste type, confidence score,
            manual review flag, and classification timestamp
            
        Raises:
            ValueError: If image_path is empty or None
            FileNotFoundError: If image file does not exist
            
        Requirements:
            - 14.1: Classify as citrus_fruit or non_citrus_fruit
            - 14.2: Complete within 3 seconds
            - 14.3: Return confidence score (0.0 to 1.0)
            - 14.4: Flag for manual review if confidence < 70%
        """
        if not image_path:
            raise ValueError("image_path cannot be empty or None")
        
        # Get prediction from ML model service
        waste_type_str, confidence = self.model_service.predict(image_path)
        
        # Convert string to WasteType enum
        try:
            waste_type = WasteType(waste_type_str)
        except ValueError:
            raise ValueError(
                f"Invalid waste type '{waste_type_str}' from model service. "
                f"Expected 'citrus_fruit' or 'non_citrus_fruit'"
            )
        
        # Determine if manual review is needed
        needs_review = self.needs_manual_review(confidence)
        
        # Create and return classification result
        return ClassificationResult(
            waste_type=waste_type,
            confidence=confidence,
            needs_review=needs_review,
            classified_at=datetime.utcnow()
        )
    
    def needs_manual_review(self, confidence: float) -> bool:
        """
        Check if confidence score requires manual review.
        
        Results with confidence below 70% are flagged for manual review
        to ensure accuracy of classification.
        
        Args:
            confidence: Confidence score (0.0 to 1.0)
            
        Returns:
            True if confidence < 0.70, False otherwise
            
        Requirement: 14.4 - Flag results with confidence < 70% for manual review
        """
        return confidence < self.MANUAL_REVIEW_THRESHOLD
