"""
Classification module for waste type identification.

This module provides waste classification services for the Enhanced User Features
& Rewards System, categorizing waste as citrus or non-citrus fruit, and
recommending products based on waste type.
"""

from core_module.classification.classifier import (
    WasteClassifier,
    WasteType,
    ClassificationResult
)
from core_module.classification.recommender import (
    ProductRecommender,
    ProductRecommendation
)

__all__ = [
    'WasteClassifier',
    'WasteType',
    'ClassificationResult',
    'ProductRecommender',
    'ProductRecommendation'
]
