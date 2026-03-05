"""
Demonstration of WasteClassifier component (Task 7.1).

This script demonstrates how to use the WasteClassifier to classify
waste images as citrus or non-citrus fruit, with confidence scoring
and manual review flagging.

Requirements demonstrated:
- 14.1: Classify waste as citrus fruit or non-citrus fruit
- 14.2: Return classification within 3 seconds
- 14.3: Include confidence score with classification
- 14.4: Flag results with confidence < 70% for manual review
"""

from datetime import datetime
from unittest.mock import Mock

from core_module.classification import (
    WasteClassifier,
    WasteType,
    ClassificationResult
)


def print_header(title):
    """Print a section header."""
    print(f"\n{'=' * 70}")
    print(f"  {title}")
    print('=' * 70 + "\n")


def print_classification_result(result: ClassificationResult):
    """Print classification result in a formatted way."""
    print(f"Waste Type:       {result.waste_type.value}")
    print(f"Confidence:       {result.confidence:.2%}")
    print(f"Needs Review:     {result.needs_review}")
    print(f"Classified At:    {result.classified_at.strftime('%Y-%m-%d %H:%M:%S')}")
    
    if result.needs_review:
        print("\n⚠️  LOW CONFIDENCE - Flagged for manual review")
    else:
        print("\n✓ High confidence - Ready for processing")


def demo_basic_classification():
    """Demonstrate basic waste classification."""
    print_header("Demo 1: Basic Waste Classification")
    
    # Create a mock model service for demonstration
    model_service = Mock()
    
    # Initialize classifier
    classifier = WasteClassifier(model_service=model_service)
    
    print("Classifying citrus fruit waste...")
    model_service.predict.return_value = ("citrus_fruit", 0.92)
    result = classifier.classify_waste("/uploads/orange_peel.jpg")
    print_classification_result(result)
    
    print("\n" + "-" * 70 + "\n")
    
    print("Classifying non-citrus fruit waste...")
    model_service.predict.return_value = ("non_citrus_fruit", 0.88)
    result = classifier.classify_waste("/uploads/apple_core.jpg")
    print_classification_result(result)


def demo_manual_review_threshold():
    """Demonstrate manual review threshold at 70%."""
    print_header("Demo 2: Manual Review Threshold (70%)")
    
    model_service = Mock()
    classifier = WasteClassifier(model_service=model_service)
    
    # Test cases around the 70% threshold
    test_cases = [
        ("/uploads/unclear_1.jpg", "citrus_fruit", 0.65),
        ("/uploads/unclear_2.jpg", "non_citrus_fruit", 0.69),
        ("/uploads/clear_1.jpg", "citrus_fruit", 0.70),
        ("/uploads/clear_2.jpg", "non_citrus_fruit", 0.85),
    ]
    
    for image_path, waste_type, confidence in test_cases:
        print(f"Image: {image_path}")
        model_service.predict.return_value = (waste_type, confidence)
        result = classifier.classify_waste(image_path)
        print_classification_result(result)
        print("\n" + "-" * 70 + "\n")


def demo_submission_workflow():
    """Demonstrate complete submission workflow with classification."""
    print_header("Demo 3: Complete Submission Workflow")
    
    model_service = Mock()
    classifier = WasteClassifier(model_service=model_service)
    
    # Simulate a user submission
    submission_data = {
        'user_id': 'user-123',
        'image_path': '/uploads/user-123/citrus_waste.jpg',
        'weight_kg': 2.5,
        'gps_coordinates': {'latitude': 19.0760, 'longitude': 72.8777}
    }
    
    print("Processing submission...")
    print(f"User ID:          {submission_data['user_id']}")
    print(f"Image:            {submission_data['image_path']}")
    print(f"Weight:           {submission_data['weight_kg']} kg")
    print(f"Location:         {submission_data['gps_coordinates']}")
    
    print("\nStep 1: Classifying waste...")
    model_service.predict.return_value = ("citrus_fruit", 0.94)
    classification = classifier.classify_waste(submission_data['image_path'])
    print_classification_result(classification)
    
    print("\nStep 2: Determining next actions...")
    if not classification.needs_review:
        print("✓ Classification confident - proceeding with:")
        print("  - Award points (20 points/kg × 2.5 kg = 50 points)")
        print("  - Generate product recommendations (citrus products)")
        print("  - Create submission record")
        print("  - Generate PDF report")
    else:
        print("⚠️  Classification uncertain - actions:")
        print("  - Flag for manual review")
        print("  - Notify admin")
        print("  - Hold points award until review")
        print("  - Create submission record with review flag")
    
    print("\nStep 3: Product recommendations based on classification...")
    if classification.waste_type == WasteType.CITRUS_FRUIT:
        print("Recommended products for citrus fruit:")
        print("  • Essential Oil Extraction")
        print("  • Scented Candles")
        print("  • Aroma Perfume")
    else:
        print("Recommended products for non-citrus fruit:")
        print("  • Organic Compost")
        print("  • Bio-Fertilizer")


def demo_batch_classification():
    """Demonstrate batch classification of multiple images."""
    print_header("Demo 4: Batch Classification")
    
    model_service = Mock()
    classifier = WasteClassifier(model_service=model_service)
    
    # Simulate batch of submissions
    batch = [
        ("/uploads/batch/img1.jpg", "citrus_fruit", 0.96),
        ("/uploads/batch/img2.jpg", "non_citrus_fruit", 0.89),
        ("/uploads/batch/img3.jpg", "citrus_fruit", 0.67),
        ("/uploads/batch/img4.jpg", "non_citrus_fruit", 0.91),
    ]
    
    print(f"Processing batch of {len(batch)} images...\n")
    
    results = []
    for i, (image_path, waste_type, confidence) in enumerate(batch, 1):
        print(f"Image {i}: {image_path}")
        model_service.predict.return_value = (waste_type, confidence)
        result = classifier.classify_waste(image_path)
        results.append(result)
        
        print(f"  Type: {result.waste_type.value}")
        print(f"  Confidence: {result.confidence:.2%}")
        print(f"  Review: {'Yes' if result.needs_review else 'No'}")
        print()
    
    # Summary
    print("-" * 70)
    print("\nBatch Summary:")
    print(f"Total processed:     {len(results)}")
    print(f"Citrus fruit:        {sum(1 for r in results if r.waste_type == WasteType.CITRUS_FRUIT)}")
    print(f"Non-citrus fruit:    {sum(1 for r in results if r.waste_type == WasteType.NON_CITRUS_FRUIT)}")
    print(f"Needs review:        {sum(1 for r in results if r.needs_review)}")
    print(f"Ready to process:    {sum(1 for r in results if not r.needs_review)}")


def demo_error_handling():
    """Demonstrate error handling."""
    print_header("Demo 5: Error Handling")
    
    model_service = Mock()
    classifier = WasteClassifier(model_service=model_service)
    
    # Test 1: Empty image path
    print("Test 1: Empty image path")
    try:
        classifier.classify_waste("")
        print("✗ Should have raised ValueError")
    except ValueError as e:
        print(f"✓ Correctly raised ValueError: {e}")
    
    print("\n" + "-" * 70 + "\n")
    
    # Test 2: Invalid waste type from model
    print("Test 2: Invalid waste type from model")
    model_service.predict.return_value = ("invalid_type", 0.85)
    try:
        classifier.classify_waste("/path/to/image.jpg")
        print("✗ Should have raised ValueError")
    except ValueError as e:
        print(f"✓ Correctly raised ValueError: {e}")
    
    print("\n" + "-" * 70 + "\n")
    
    # Test 3: Invalid confidence range
    print("Test 3: Invalid confidence range")
    try:
        ClassificationResult(
            waste_type=WasteType.CITRUS_FRUIT,
            confidence=1.5,
            needs_review=False,
            classified_at=datetime.utcnow()
        )
        print("✗ Should have raised ValueError")
    except ValueError as e:
        print(f"✓ Correctly raised ValueError: {e}")


def demo_manual_review_check():
    """Demonstrate manual review threshold checking."""
    print_header("Demo 6: Manual Review Threshold Check")
    
    model_service = Mock()
    classifier = WasteClassifier(model_service=model_service)
    
    print(f"Manual Review Threshold: {classifier.MANUAL_REVIEW_THRESHOLD:.0%}\n")
    
    confidence_levels = [0.50, 0.65, 0.69, 0.70, 0.75, 0.85, 0.95]
    
    print("Confidence Level | Needs Review")
    print("-" * 40)
    
    for confidence in confidence_levels:
        needs_review = classifier.needs_manual_review(confidence)
        status = "Yes ⚠️ " if needs_review else "No  ✓"
        print(f"{confidence:>15.0%} | {status}")


def main():
    """Run all demonstrations."""
    print("\n" + "=" * 70)
    print("  WASTE CLASSIFIER DEMONSTRATION")
    print("  Enhanced User Features & Rewards System - Task 7.1")
    print("=" * 70)
    
    demo_basic_classification()
    demo_manual_review_threshold()
    demo_submission_workflow()
    demo_batch_classification()
    demo_error_handling()
    demo_manual_review_check()
    
    print("\n" + "=" * 70)
    print("  DEMONSTRATION COMPLETE")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
