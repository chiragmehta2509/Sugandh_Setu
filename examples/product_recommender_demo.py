#!/usr/bin/env python3
"""
Demo script for ProductRecommender component.

This script demonstrates the ProductRecommender functionality with mock data.

Requirements: 15.1, 15.2, 15.4, 15.5
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dataclasses import dataclass
from typing import List

from core_module.classification.classifier import WasteType
from core_module.classification.recommender import ProductRecommender, ProductRecommendation


@dataclass
class MockQueryResult:
    """Mock query result for demo."""
    rows: List[dict]


class MockDatabaseManager:
    """Mock database manager for demo."""
    
    def __init__(self):
        """Initialize mock with test data."""
        self.citrus_data = [
            {
                'product_name': 'Essential Oil Extraction',
                'description': 'Extract aromatic oils from citrus peels for perfumes and aromatherapy',
                'economic_value_inr': 150.00,
                'processing_method': 'Steam distillation or cold pressing'
            },
            {
                'product_name': 'Scented Candles',
                'description': 'Create natural scented candles using citrus peel wax and oils',
                'economic_value_inr': 80.00,
                'processing_method': 'Wax extraction and molding'
            },
            {
                'product_name': 'Aroma Perfume',
                'description': 'Produce natural perfumes and air fresheners from citrus essence',
                'economic_value_inr': 200.00,
                'processing_method': 'Essence extraction and blending'
            }
        ]
        
        self.non_citrus_data = [
            {
                'product_name': 'Organic Compost',
                'description': 'Convert fruit waste into nutrient-rich compost for agriculture',
                'economic_value_inr': 50.00,
                'processing_method': 'Aerobic decomposition'
            },
            {
                'product_name': 'Bio-Fertilizer',
                'description': 'Produce organic bio-fertilizer for sustainable farming',
                'economic_value_inr': 75.00,
                'processing_method': 'Microbial fermentation'
            }
        ]
    
    def execute_query(self, query: str, params: tuple = None):
        """Mock execute_query method."""
        if params and params[0] == 'citrus_fruit':
            return MockQueryResult(rows=self.citrus_data)
        elif params and params[0] == 'non_citrus_fruit':
            return MockQueryResult(rows=self.non_citrus_data)
        else:
            return MockQueryResult(rows=[])


def main():
    """Run ProductRecommender demo."""
    print("=" * 80)
    print("PRODUCT RECOMMENDER DEMO")
    print("=" * 80)
    
    # Initialize ProductRecommender with mock database
    db_manager = MockDatabaseManager()
    recommender = ProductRecommender(db_manager)
    
    print("\n✓ ProductRecommender initialized successfully")
    
    # Demo 1: Citrus fruit recommendations
    print("\n" + "-" * 80)
    print("DEMO 1: Citrus Fruit Waste Recommendations")
    print("-" * 80)
    print(f"Waste Type: {WasteType.CITRUS_FRUIT.value}")
    
    citrus_recs = recommender.get_recommendations(WasteType.CITRUS_FRUIT)
    print(f"\nFound {len(citrus_recs)} product recommendations:\n")
    
    for i, rec in enumerate(citrus_recs, 1):
        print(f"{i}. {rec.product_name}")
        print(f"   Description: {rec.description}")
        print(f"   Economic Value: ₹{rec.economic_value_inr:.2f}")
        print(f"   Processing Method: {rec.processing_method}")
        print()
    
    # Demo 2: Non-citrus fruit recommendations
    print("-" * 80)
    print("DEMO 2: Non-Citrus Fruit Waste Recommendations")
    print("-" * 80)
    print(f"Waste Type: {WasteType.NON_CITRUS_FRUIT.value}")
    
    non_citrus_recs = recommender.get_recommendations(WasteType.NON_CITRUS_FRUIT)
    print(f"\nFound {len(non_citrus_recs)} product recommendations:\n")
    
    for i, rec in enumerate(non_citrus_recs, 1):
        print(f"{i}. {rec.product_name}")
        print(f"   Description: {rec.description}")
        print(f"   Economic Value: ₹{rec.economic_value_inr:.2f}")
        print(f"   Processing Method: {rec.processing_method}")
        print()
    
    # Verification
    print("=" * 80)
    print("VERIFICATION")
    print("=" * 80)
    
    # Check citrus recommendations
    citrus_names = [rec.product_name for rec in citrus_recs]
    print("\n✓ Requirement 15.1: Citrus recommendations")
    print(f"  - Essential Oil Extraction: {'✓' if 'Essential Oil Extraction' in citrus_names else '✗'}")
    print(f"  - Scented Candles: {'✓' if 'Scented Candles' in citrus_names else '✗'}")
    print(f"  - Aroma Perfume: {'✓' if 'Aroma Perfume' in citrus_names else '✗'}")
    
    # Check non-citrus recommendations
    non_citrus_names = [rec.product_name for rec in non_citrus_recs]
    print("\n✓ Requirement 15.2: Non-citrus recommendations")
    print(f"  - Organic Compost: {'✓' if 'Organic Compost' in non_citrus_names else '✗'}")
    print(f"  - Bio-Fertilizer: {'✓' if 'Bio-Fertilizer' in non_citrus_names else '✗'}")
    
    # Check descriptions
    all_recs = citrus_recs + non_citrus_recs
    all_have_descriptions = all(rec.description and len(rec.description) > 0 for rec in all_recs)
    print(f"\n✓ Requirement 15.4: All recommendations have descriptions: {'✓' if all_have_descriptions else '✗'}")
    
    # Check economic values
    all_have_values = all(rec.economic_value_inr is not None and rec.economic_value_inr > 0 for rec in all_recs)
    print(f"✓ Requirement 15.5: All recommendations have economic values: {'✓' if all_have_values else '✗'}")
    
    print("\n" + "=" * 80)
    print("DEMO COMPLETE ✓")
    print("=" * 80)


if __name__ == "__main__":
    main()
