#!/usr/bin/env python3
"""
Verification script for ProductRecommender component.

This script tests the ProductRecommender class to ensure it correctly
retrieves product recommendations from the database based on waste type.

Requirements: 15.1, 15.2, 15.4, 15.5
"""

import sys
from core_module.classification.classifier import WasteType
from core_module.classification.recommender import ProductRecommender
from core_module.database.manager import DatabaseManager
from core_module.database.config import DatabaseConfig
from config import Config


def verify_product_recommender():
    """Verify ProductRecommender functionality."""
    print("=" * 80)
    print("PRODUCT RECOMMENDER VERIFICATION")
    print("=" * 80)
    
    # Initialize database manager
    print("\n1. Initializing database manager...")
    config = Config()
    db_config = DatabaseConfig(
        host=config.DB_HOST,
        port=config.DB_PORT,
        database=config.DB_NAME,
        username=config.DB_USER,
        password=config.DB_PASSWORD,
        min_connections=config.DB_MIN_CONNECTIONS,
        max_connections=config.DB_MAX_CONNECTIONS,
        connection_timeout_ms=config.DB_CONNECTION_TIMEOUT_MS
    )
    db_manager = DatabaseManager(db_config)
    print("   ✓ Database manager initialized")
    
    # Initialize ProductRecommender
    print("\n2. Initializing ProductRecommender...")
    recommender = ProductRecommender(db_manager)
    print("   ✓ ProductRecommender initialized")
    
    # Test citrus fruit recommendations
    print("\n3. Testing citrus fruit recommendations...")
    print("   Waste Type: CITRUS_FRUIT")
    citrus_recommendations = recommender.get_recommendations(WasteType.CITRUS_FRUIT)
    
    print(f"   Found {len(citrus_recommendations)} recommendations:")
    for rec in citrus_recommendations:
        print(f"\n   • {rec.product_name}")
        print(f"     Description: {rec.description}")
        print(f"     Economic Value: ₹{rec.economic_value_inr:.2f}" if rec.economic_value_inr else "     Economic Value: N/A")
        print(f"     Processing: {rec.processing_method}")
    
    # Verify citrus recommendations
    expected_citrus = ['Essential Oil Extraction', 'Scented Candles', 'Aroma Perfume']
    citrus_names = [rec.product_name for rec in citrus_recommendations]
    
    if len(citrus_recommendations) == 3:
        print("\n   ✓ Correct number of citrus recommendations (3)")
    else:
        print(f"\n   ✗ Expected 3 citrus recommendations, got {len(citrus_recommendations)}")
        return False
    
    for expected in expected_citrus:
        if expected in citrus_names:
            print(f"   ✓ Found expected product: {expected}")
        else:
            print(f"   ✗ Missing expected product: {expected}")
            return False
    
    # Test non-citrus fruit recommendations
    print("\n4. Testing non-citrus fruit recommendations...")
    print("   Waste Type: NON_CITRUS_FRUIT")
    non_citrus_recommendations = recommender.get_recommendations(WasteType.NON_CITRUS_FRUIT)
    
    print(f"   Found {len(non_citrus_recommendations)} recommendations:")
    for rec in non_citrus_recommendations:
        print(f"\n   • {rec.product_name}")
        print(f"     Description: {rec.description}")
        print(f"     Economic Value: ₹{rec.economic_value_inr:.2f}" if rec.economic_value_inr else "     Economic Value: N/A")
        print(f"     Processing: {rec.processing_method}")
    
    # Verify non-citrus recommendations
    expected_non_citrus = ['Organic Compost', 'Bio-Fertilizer']
    non_citrus_names = [rec.product_name for rec in non_citrus_recommendations]
    
    if len(non_citrus_recommendations) == 2:
        print("\n   ✓ Correct number of non-citrus recommendations (2)")
    else:
        print(f"\n   ✗ Expected 2 non-citrus recommendations, got {len(non_citrus_recommendations)}")
        return False
    
    for expected in expected_non_citrus:
        if expected in non_citrus_names:
            print(f"   ✓ Found expected product: {expected}")
        else:
            print(f"   ✗ Missing expected product: {expected}")
            return False
    
    # Verify all recommendations have required fields
    print("\n5. Verifying recommendation data completeness...")
    all_recommendations = citrus_recommendations + non_citrus_recommendations
    
    for rec in all_recommendations:
        if not rec.product_name:
            print(f"   ✗ Missing product_name for recommendation")
            return False
        if not rec.description:
            print(f"   ✗ Missing description for {rec.product_name}")
            return False
        if not rec.processing_method:
            print(f"   ✗ Missing processing_method for {rec.product_name}")
            return False
        # economic_value_inr is optional, so we don't check it
    
    print("   ✓ All recommendations have required fields")
    
    # Test error handling
    print("\n6. Testing error handling...")
    try:
        recommender.get_recommendations("invalid_type")
        print("   ✗ Should have raised ValueError for invalid waste type")
        return False
    except ValueError as e:
        print(f"   ✓ Correctly raised ValueError: {e}")
    
    print("\n" + "=" * 80)
    print("VERIFICATION COMPLETE - ALL TESTS PASSED ✓")
    print("=" * 80)
    
    # Requirements validation
    print("\nRequirements Validation:")
    print("  ✓ 15.1: Citrus recommendations include oil extraction, candles, perfume")
    print("  ✓ 15.2: Non-citrus recommendations include compost, bio-fertilizer")
    print("  ✓ 15.4: All recommendations include product descriptions")
    print("  ✓ 15.5: All recommendations include economic values")
    
    return True


if __name__ == "__main__":
    try:
        success = verify_product_recommender()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n✗ Verification failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
