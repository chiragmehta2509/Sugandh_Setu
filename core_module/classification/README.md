# Waste Classification Module

## Overview

The Waste Classification module provides services for categorizing waste images as citrus fruit or non-citrus fruit. It integrates with ML model services to perform classification and flags low-confidence results for manual review.

## Components

### WasteClassifier

The main classifier class that categorizes waste images.

**Key Features:**
- Classifies waste as citrus_fruit or non_citrus_fruit
- Returns confidence scores (0.0 to 1.0)
- Flags results with confidence < 70% for manual review
- Designed to complete classification within 3 seconds
- Integrates with existing image analysis pipeline

**Requirements Addressed:**
- 14.1: Classify waste as citrus fruit or non-citrus fruit
- 14.2: Return classification within 3 seconds
- 14.3: Include confidence score with classification
- 14.4: Flag results with confidence < 70% for manual review

## Usage

### Basic Classification

```python
from core_module.classification import WasteClassifier, WasteType

# Initialize with ML model service
classifier = WasteClassifier(model_service=my_model_service)

# Classify waste image
result = classifier.classify_waste("/path/to/waste/image.jpg")

print(f"Waste Type: {result.waste_type.value}")
print(f"Confidence: {result.confidence:.2%}")
print(f"Needs Review: {result.needs_review}")
print(f"Classified At: {result.classified_at}")
```

### Manual Review Check

```python
# Check if a confidence score requires manual review
confidence = 0.65
needs_review = classifier.needs_manual_review(confidence)

if needs_review:
    print("Low confidence - flagging for manual review")
```

### Integration with Submission Pipeline

```python
# Example integration with submission processing
def process_submission(image_path, weight_kg, user_id):
    # Classify waste
    classification = classifier.classify_waste(image_path)
    
    # Store classification result
    submission_data = {
        'user_id': user_id,
        'image_path': image_path,
        'weight_kg': weight_kg,
        'waste_type': classification.waste_type.value,
        'classification_confidence': classification.confidence,
        'needs_review': classification.needs_review
    }
    
    # Save to database
    save_submission(submission_data)
    
    # Award points if classification is confident
    if not classification.needs_review:
        points_engine.award_points(user_id, submission_id, weight_kg)
    
    return classification
```

## Data Models

### WasteType (Enum)

Waste type categories:
- `CITRUS_FRUIT`: Citrus fruit waste (oranges, lemons, limes, etc.)
- `NON_CITRUS_FRUIT`: Non-citrus fruit waste (apples, bananas, etc.)

### ClassificationResult (Dataclass)

Classification result containing:
- `waste_type`: WasteType enum value
- `confidence`: Float between 0.0 and 1.0
- `needs_review`: Boolean flag for manual review
- `classified_at`: Timestamp of classification

## Model Service Interface

The WasteClassifier requires a model service implementing the `ModelService` protocol:

```python
class ModelService(Protocol):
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
```

### Example Model Service Implementation

```python
class MyMLModelService:
    def __init__(self, model_path):
        self.model = load_model(model_path)
    
    def predict(self, image_path: str) -> tuple[str, float]:
        # Load and preprocess image
        image = load_image(image_path)
        preprocessed = preprocess(image)
        
        # Run inference
        prediction = self.model.predict(preprocessed)
        
        # Extract waste type and confidence
        waste_type = "citrus_fruit" if prediction[0] > 0.5 else "non_citrus_fruit"
        confidence = float(prediction[0] if waste_type == "citrus_fruit" else 1 - prediction[0])
        
        return waste_type, confidence
```

## Configuration

### Manual Review Threshold

The manual review threshold is set to 70% confidence (0.70). Results with confidence below this threshold are flagged for manual review.

This threshold can be accessed via:
```python
WasteClassifier.MANUAL_REVIEW_THRESHOLD  # 0.70
```

## Performance Requirements

- **Classification Time**: Must complete within 3 seconds (Requirement 14.2)
- **Accuracy**: Model service should provide reliable confidence scores
- **Integration**: Seamlessly integrates with existing image analysis pipeline

## Database Schema

Classification results are stored in the submissions table:

```sql
CREATE TABLE submissions (
    submission_id UUID PRIMARY KEY,
    user_id UUID NOT NULL,
    image_path VARCHAR(500) NOT NULL,
    weight_kg DECIMAL(10, 2) NOT NULL,
    waste_type VARCHAR(50),  -- 'citrus_fruit' or 'non_citrus_fruit'
    classification_confidence DECIMAL(5, 4),  -- 0.0000 to 1.0000
    needs_review BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## Error Handling

The classifier handles various error conditions:

- **Empty image path**: Raises `ValueError`
- **Invalid waste type from model**: Raises `ValueError` with descriptive message
- **Invalid confidence range**: Raises `ValueError` in ClassificationResult validation
- **File not found**: Propagates `FileNotFoundError` from model service

## Testing

See `tests/test_waste_classifier.py` for comprehensive unit tests covering:
- Classification accuracy
- Confidence score validation
- Manual review threshold logic
- Error handling
- Integration with model service

## Future Enhancements

Potential improvements for future versions:
- Support for additional waste types beyond citrus/non-citrus
- Configurable manual review thresholds
- Batch classification for multiple images
- Classification result caching
- A/B testing for different model versions
