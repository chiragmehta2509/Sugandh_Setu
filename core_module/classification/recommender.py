"""
Product Recommender component for waste-based product suggestions.

This module provides the ProductRecommender class that suggests products
based on waste classification. For citrus fruit, it recommends essential oil
extraction, scented candles, and aroma perfume. For non-citrus fruit, it
recommends organic compost and bio-fertilizer.

Requirements: 15.1, 15.2, 15.4, 15.5
"""

from dataclasses import dataclass
from typing import List, Optional, Protocol

from core_module.classification.classifier import WasteType


@dataclass
class ProductRecommendation:
    """
    Product recommendation based on waste type.
    
    Attributes:
        product_name: Name of the recommended product
        description: Brief description of the product and its uses
        economic_value_inr: Potential economic value in Indian Rupees
        processing_method: Method for processing waste into product
    """
    product_name: str
    description: str
    economic_value_inr: Optional[float]
    processing_method: str


class DatabaseManager(Protocol):
    """
    Protocol for database manager dependency.
    
    This defines the interface that the database manager must implement
    to be used with the ProductRecommender.
    """
    
    def execute_query(self, query: str, params: tuple = None):
        """
        Execute a database query.
        
        Args:
            query: SQL query string
            params: Query parameters tuple
            
        Returns:
            Query result with rows
        """
        ...


class ProductRecommender:
    """
    Product recommender for waste-based product suggestions.
    
    This class retrieves product recommendations from the database based on
    waste classification type. It provides detailed information about products
    that can be made from the classified waste, including descriptions,
    economic values, and processing methods.
    
    Requirements:
        - 15.1: Recommend oil extraction, candle making, aroma perfume for citrus
        - 15.2: Recommend composting, bio-fertilizer for non-citrus
        - 15.4: Include brief description of each recommended product
        - 15.5: Display potential economic value for each recommendation
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize product recommender with database manager.
        
        Args:
            db_manager: Database manager for querying product recommendations
        """
        self.db_manager = db_manager
    
    def get_recommendations(self, waste_type: WasteType) -> List[ProductRecommendation]:
        """
        Get product recommendations based on waste type.
        
        This method queries the product_recommendations table to retrieve
        all products that can be made from the specified waste type.
        
        For citrus fruit waste, returns:
            - Essential Oil Extraction (₹150)
            - Scented Candles (₹80)
            - Aroma Perfume (₹200)
        
        For non-citrus fruit waste, returns:
            - Organic Compost (₹50)
            - Bio-Fertilizer (₹75)
        
        Args:
            waste_type: Type of waste (CITRUS_FRUIT or NON_CITRUS_FRUIT)
            
        Returns:
            List of ProductRecommendation objects with product details
            
        Raises:
            ValueError: If waste_type is not a valid WasteType enum
            
        Requirements:
            - 15.1: Return oil extraction, candles, perfume for citrus fruit
            - 15.2: Return composting, bio-fertilizer for non-citrus fruit
            - 15.4: Include product descriptions
            - 15.5: Include economic values
        """
        if not isinstance(waste_type, WasteType):
            raise ValueError(f"waste_type must be a WasteType enum, got {type(waste_type)}")
        
        # Query database for recommendations matching waste type
        query = """
            SELECT 
                product_name,
                description,
                economic_value_inr,
                processing_method
            FROM product_recommendations
            WHERE waste_type = %s
            ORDER BY economic_value_inr DESC NULLS LAST
        """
        
        result = self.db_manager.execute_query(query, (waste_type.value,))
        
        # Convert database rows to ProductRecommendation objects
        recommendations = []
        for row in result.rows:
            recommendation = ProductRecommendation(
                product_name=row['product_name'],
                description=row['description'],
                economic_value_inr=row['economic_value_inr'],
                processing_method=row['processing_method']
            )
            recommendations.append(recommendation)
        
        return recommendations
