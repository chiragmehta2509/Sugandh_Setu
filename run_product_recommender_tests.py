#!/usr/bin/env python3
"""
Simple test runner for ProductRecommender tests.
"""

import sys
from tests.test_product_recommender import TestProductRecommender


def run_tests():
    """Run all ProductRecommender tests."""
    test_suite = TestProductRecommender()
    
    tests = [
        ("test_initialization", test_suite.test_initialization),
        ("test_citrus_recommendations_count", test_suite.test_citrus_recommendations_count),
        ("test_citrus_recommendations_products", test_suite.test_citrus_recommendations_products),
        ("test_non_citrus_recommendations_count", test_suite.test_non_citrus_recommendations_count),
        ("test_non_citrus_recommendations_products", test_suite.test_non_citrus_recommendations_products),
        ("test_recommendations_have_descriptions", test_suite.test_recommendations_have_descriptions),
        ("test_recommendations_have_economic_values", test_suite.test_recommendations_have_economic_values),
        ("test_recommendations_have_processing_methods", test_suite.test_recommendations_have_processing_methods),
        ("test_citrus_economic_values", test_suite.test_citrus_economic_values),
        ("test_non_citrus_economic_values", test_suite.test_non_citrus_economic_values),
        ("test_invalid_waste_type_raises_error", test_suite.test_invalid_waste_type_raises_error),
        ("test_recommendation_data_types", test_suite.test_recommendation_data_types),
        ("test_recommendations_sorted_by_economic_value", test_suite.test_recommendations_sorted_by_economic_value),
        ("test_citrus_specific_descriptions", test_suite.test_citrus_specific_descriptions),
        ("test_non_citrus_specific_descriptions", test_suite.test_non_citrus_specific_descriptions),
    ]
    
    passed = 0
    failed = 0
    
    print("=" * 80)
    print("PRODUCT RECOMMENDER UNIT TESTS")
    print("=" * 80)
    
    for test_name, test_func in tests:
        try:
            # Setup before each test
            test_suite.setup_method()
            
            # Run test
            test_func()
            
            print(f"✓ {test_name}")
            passed += 1
        except AssertionError as e:
            print(f"✗ {test_name}: {e}")
            failed += 1
        except Exception as e:
            print(f"✗ {test_name}: ERROR - {e}")
            failed += 1
    
    print("\n" + "=" * 80)
    print(f"RESULTS: {passed} passed, {failed} failed out of {len(tests)} tests")
    print("=" * 80)
    
    if failed == 0:
        print("\n✓ ALL TESTS PASSED")
        print("\nRequirements Validation:")
        print("  ✓ 15.1: Citrus recommendations include oil extraction, candles, perfume")
        print("  ✓ 15.2: Non-citrus recommendations include compost, bio-fertilizer")
        print("  ✓ 15.4: All recommendations include product descriptions")
        print("  ✓ 15.5: All recommendations include economic values")
        return True
    else:
        print(f"\n✗ {failed} TEST(S) FAILED")
        return False


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
