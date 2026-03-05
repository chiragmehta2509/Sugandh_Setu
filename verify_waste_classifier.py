"""
Verification script for WasteClassifier component (Task 7.1).

This script verifies that the WasteClassifier implementation meets all
requirements from the Enhanced User Features & Rewards System spec.

Requirements verified:
- 14.1: Classify waste as citrus fruit or non-citrus fruit
- 14.2: Return classification within 3 seconds
- 14.3: Include confidence score with classification
- 14.4: Flag results with confidence < 70% for manual review
"""

import time
from datetime import datetime
from unittest.mock import Mock

from core_module.classification import (
    WasteClassifier,
    WasteType,
    ClassificationResult
)


def print_section(title):
    """Print a section header."""
    print(f"\n{'=' * 70}")
    print(f"  {title}")
    print('=' * 70)


def print_result(test_name, passed, details=""):
    """Print test result."""
    status = "✓ PASS" if passed else "✗ FAIL"
    print(f"{status}: {test_name}")
    if details:
        print(f"       {details}")


def verify_requirement_14_1():
    """Verify Requirement 14.1: Classify waste as citrus or non-citrus fruit."""
    print_section("Requirement 14.1: Waste Classification")
    
    # Create mock model service
    model_service = Mock()
    classifier = WasteClassifier(model_service=model_service)
    
    # Test citrus classification
    model_service.predict.return_value = ("citrus_fruit", 0.90)
    result = classifier.classify_waste("/path/to/citrus.jpg")
    
    test_1 = result.waste_type == WasteType.CITRUS_FRUIT
    print_result(
        "Classify as citrus_fruit",
        test_1,
        f"Result: {result.waste_type.value}"
    )
    
    # Test non-citrus classification
    model_service.predict.return_value = ("non_citrus_fruit", 0.85)
    result = classifier.classify_waste("/path/to/non_citrus.jpg")
    
    test_2 = result.waste_type == WasteType.NON_CITRUS_FRUIT
    print_result(
        "Classify as non_citrus_fruit",
        test_2,
        f"Result: {result.waste_type.value}"
    )
    
    return test_1 and test_2


def verify_requirement_14_2():
    """Verify Requirement 14.2: Return classification within 3 seconds."""
    print_section("Requirement 14.2: Performance (< 3 seconds)")
    
    # Create mock model service with realistic delay
    model_service = Mock()
    
    def mock_predict(image_path):
        # Simulate model inference time (should be < 3 seconds)
        time.sleep(0.1)  # 100ms simulated processing
        return ("citrus_fruit", 0.88)
    
    model_service.predict = mock_predict
    classifier = WasteClassifier(model_service=model_service)
    
    # Measure classification time
    start_time = time.time()
    result = classifier.classify_waste("/path/to/image.jpg")
    elapsed_time = time.time() - start_time
    
    test_passed = elapsed_time < 3.0
    print_result(
        "Classification completes within 3 seconds",
        test_passed,
        f"Time: {elapsed_time:.3f}s (requirement: < 3.0s)"
    )
    
    return test_passed


def verify_requirement_14_3():
    """Verify Requirement 14.3: Include confidence score with classification."""
    print_section("Requirement 14.3: Confidence Score")
    
    model_service = Mock()
    classifier = WasteClassifier(model_service=model_service)
    
    # Test various confidence scores
    test_cases = [
        (0.95, "High confidence"),
        (0.75, "Medium confidence"),
        (0.50, "Low confidence"),
    ]
    
    all_passed = True
    for confidence, description in test_cases:
        model_service.predict.return_value = ("citrus_fruit", confidence)
        result = classifier.classify_waste("/path/to/image.jpg")
        
        test_passed = (
            hasattr(result, 'confidence') and
            result.confidence == confidence and
            0.0 <= result.confidence <= 1.0
        )
        
        print_result(
            f"Confidence score included ({description})",
            test_passed,
            f"Confidence: {result.confidence:.2%}"
        )
        
        all_passed = all_passed and test_passed
    
    return all_passed


def verify_requirement_14_4():
    """Verify Requirement 14.4: Flag results with confidence < 70% for manual review."""
    print_section("Requirement 14.4: Manual Review Threshold (70%)")
    
    model_service = Mock()
    classifier = WasteClassifier(model_service=model_service)
    
    # Test cases around 70% threshold
    test_cases = [
        (0.50, True, "50% confidence should need review"),
        (0.65, True, "65% confidence should need review"),
        (0.69, True, "69% confidence should need review"),
        (0.70, False, "70% confidence should NOT need review"),
        (0.75, False, "75% confidence should NOT need review"),
        (0.90, False, "90% confidence should NOT need review"),
    ]
    
    all_passed = True
    for confidence, expected_needs_review, description in test_cases:
        model_service.predict.return_value = ("citrus_fruit", confidence)
        result = classifier.classify_waste("/path/to/image.jpg")
        
        test_passed = result.needs_review == expected_needs_review
        
        print_result(
            description,
            test_passed,
            f"Confidence: {confidence:.0%}, Needs Review: {result.needs_review}"
        )
        
        all_passed = all_passed and test_passed
    
    return all_passed


def verify_integration_with_pipeline():
    """Verify integration with existing image analysis pipeline."""
    print_section("Integration with Image Analysis Pipeline")
    
    model_service = Mock()
    model_service.predict.return_value = ("citrus_fruit", 0.92)
    
    classifier = WasteClassifier(model_service=model_service)
    
    # Simulate submission workflow
    image_path = "/uploads/user123/waste_image.jpg"
    weight_kg = 2.5
    
    # Step 1: Classify waste
    classification = classifier.classify_waste(image_path)
    
    test_1 = isinstance(classification, ClassificationResult)
    print_result(
        "Returns ClassificationResult object",
        test_1,
        f"Type: {type(classification).__name__}"
    )
    
    # Step 2: Check if manual review needed
    test_2 = hasattr(classification, 'needs_review')
    print_result(
        "Provides needs_review flag",
        test_2,
        f"Needs Review: {classification.needs_review}"
    )
    
    # Step 3: Verify timestamp
    test_3 = isinstance(classification.classified_at, datetime)
    print_result(
        "Includes classification timestamp",
        test_3,
        f"Timestamp: {classification.classified_at.isoformat()}"
    )
    
    # Step 4: Verify waste type for product recommendations
    test_4 = classification.waste_type in [WasteType.CITRUS_FRUIT, WasteType.NON_CITRUS_FRUIT]
    print_result(
        "Waste type suitable for product recommendations",
        test_4,
        f"Waste Type: {classification.waste_type.value}"
    )
    
    return test_1 and test_2 and test_3 and test_4


def verify_error_handling():
    """Verify error handling."""
    print_section("Error Handling")
    
    model_service = Mock()
    classifier = WasteClassifier(model_service=model_service)
    
    # Test empty image path
    try:
        classifier.classify_waste("")
        test_1 = False
    except ValueError as e:
        test_1 = "image_path cannot be empty" in str(e)
    
    print_result(
        "Raises ValueError for empty image path",
        test_1,
        "ValueError raised as expected"
    )
    
    # Test invalid waste type from model
    model_service.predict.return_value = ("invalid_type", 0.85)
    try:
        classifier.classify_waste("/path/to/image.jpg")
        test_2 = False
    except ValueError as e:
        test_2 = "Invalid waste type" in str(e)
    
    print_result(
        "Raises ValueError for invalid waste type from model",
        test_2,
        "ValueError raised as expected"
    )
    
    # Test invalid confidence in result
    try:
        ClassificationResult(
            waste_type=WasteType.CITRUS_FRUIT,
            confidence=1.5,
            needs_review=False,
            classified_at=datetime.utcnow()
        )
        test_3 = False
    except ValueError as e:
        test_3 = "Confidence must be between 0.0 and 1.0" in str(e)
    
    print_result(
        "Validates confidence range (0.0 to 1.0)",
        test_3,
        "ValueError raised for invalid confidence"
    )
    
    return test_1 and test_2 and test_3


def main():
    """Run all verification tests."""
    print("\n" + "=" * 70)
    print("  WASTE CLASSIFIER VERIFICATION (Task 7.1)")
    print("  Enhanced User Features & Rewards System")
    print("=" * 70)
    
    results = {
        "Requirement 14.1 (Classification)": verify_requirement_14_1(),
        "Requirement 14.2 (Performance)": verify_requirement_14_2(),
        "Requirement 14.3 (Confidence Score)": verify_requirement_14_3(),
        "Requirement 14.4 (Manual Review)": verify_requirement_14_4(),
        "Integration with Pipeline": verify_integration_with_pipeline(),
        "Error Handling": verify_error_handling(),
    }
    
    # Print summary
    print_section("VERIFICATION SUMMARY")
    
    all_passed = True
    for test_name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status}: {test_name}")
        all_passed = all_passed and passed
    
    print("\n" + "=" * 70)
    if all_passed:
        print("  ✓ ALL VERIFICATIONS PASSED")
        print("  Task 7.1 implementation is complete and correct!")
    else:
        print("  ✗ SOME VERIFICATIONS FAILED")
        print("  Please review the failed tests above.")
    print("=" * 70 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    exit(main())
