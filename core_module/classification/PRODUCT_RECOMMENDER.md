# ProductRecommender Component

## Overview

The ProductRecommender component provides product recommendations based on waste classification. It queries the `product_recommendations` database table to retrieve appropriate products that can be made from citrus or non-citrus fruit waste.

## Implementation

**File**: `core_module/classification/recommender.py`

### Class: ProductRecommender

The ProductRecommender class retrieves product recommendations from the database based on waste type classification.

#### Constructor

```python
def __init__(self, db_manager: DatabaseManager):
    """
    Initialize product recommender with database manager.
    
    Args:
        db_manager: Database manager for querying product recommendations
    """
```

#### Methods

##### get_recommendations(waste_type: WasteType) -> List[ProductRecommendation]

Retrieves product recommendations based on waste classification.

**Parameters:**
- `waste_type`: WasteType enum (CITRUS_FRUIT or NON_CITRUS_FRUIT)

**Returns:**
- List of ProductRecommendation objects with:
  - product_name: Name of the recommended product
  - description: Brief description of the product and its uses
  - economic_value_inr: Potential economic value in Indian Rupees
  - processing_method: Method for processing waste into product

**Raises:**
- ValueError: If waste_type is not a valid WasteType enum

## Product Recommendations

### Citrus Fruit Waste

For citrus fruit waste (oranges, lemons, limes, etc.), the system recommends:

1. **Essential Oil Extraction** (₹150)
   - Extract aromatic oils from citrus peels for perfumes and aromatherapy
   - Processing: Steam distillation or cold pressing

2. **Scented Candles** (₹80)
   - Create natural scented candles using citrus peel wax and oils
   - Processing: Wax extraction and molding

3. **Aroma Perfume** (₹200)
   - Produce natural perfumes and air fresheners from citrus essence
   - Processing: Essence extraction and blending

### Non-Citrus Fruit Waste

For non-citrus fruit waste (apples, bananas, mangoes, etc.), the system recommends:

1. **Organic Compost** (₹50)
   - Convert fruit waste into nutrient-rich compost for agriculture
   - Processing: Aerobic decomposition

2. **Bio-Fertilizer** (₹75)
   - Produce organic bio-fertilizer for sustainable farming
   - Processing: Microbial fermentation

## Database Schema

The component queries the `product_recommendations` table:

```sql
CREATE TABLE product_recommendations (
    recommendation_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    waste_type VARCHAR(50) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    economic_value_inr DECIMAL(10, 2),
    processing_method TEXT
);
```

## Usage Example

```python
from core_module.classification.classifier import WasteType
from core_module.classification.recommender import ProductRecommender
from core_module.database.manager import DatabaseManager

# Initialize components
db_manager = DatabaseManager(db_config)
recommender = ProductRecommender(db_manager)

# Get recommendations for citrus fruit
citrus_recs = recommender.get_recommendations(WasteType.CITRUS_FRUIT)

for rec in citrus_recs:
    print(f"{rec.product_name}: ₹{rec.economic_value_inr}")
    print(f"  {rec.description}")
    print(f"  Processing: {rec.processing_method}")
```

## Requirements Validation

✓ **Requirement 15.1**: Recommend oil extraction, candle making, and aroma perfume for citrus fruit
✓ **Requirement 15.2**: Recommend composting and bio-fertilizer for non-citrus fruit
✓ **Requirement 15.4**: Include brief description of each recommended product
✓ **Requirement 15.5**: Display potential economic value for each recommendation

## Testing

### Demo Script

Run the demo script to see the ProductRecommender in action:

```bash
python examples/product_recommender_demo.py
```

The demo script demonstrates:
- Citrus fruit waste recommendations (3 products)
- Non-citrus fruit waste recommendations (2 products)
- Product details including descriptions, economic values, and processing methods
- Requirements validation

### Integration with Waste Classifier

The ProductRecommender is designed to work seamlessly with the WasteClassifier:

```python
# Classify waste
classification = classifier.classify_waste(image_path)

# Get recommendations based on classification
recommendations = recommender.get_recommendations(classification.waste_type)
```

## Design Patterns

- **Dependency Injection**: Database manager is injected via constructor
- **Protocol-based Interface**: Uses Protocol for database manager dependency
- **Data Classes**: Uses dataclasses for clean data models
- **Enum-based Types**: Uses WasteType enum for type safety

## Performance Considerations

- Recommendations are retrieved from database with a single query
- Results are ordered by economic value (descending) for better user experience
- Database query uses indexed waste_type column for fast lookups
- Consider caching recommendations since they are static data

## Future Enhancements

Potential improvements for future iterations:

1. **Personalized Recommendations**: Consider user location, available resources, and past activities
2. **Seasonal Variations**: Adjust economic values based on market conditions
3. **Detailed Processing Guides**: Link to step-by-step processing instructions
4. **Success Stories**: Include examples of users who successfully created these products
5. **Market Connections**: Connect users with buyers for their products
6. **Video Tutorials**: Add video links for processing methods
7. **Equipment Requirements**: List required equipment and estimated costs

## Related Components

- **WasteClassifier**: Classifies waste as citrus or non-citrus fruit
- **EnhancedReportGenerator**: Includes recommendations in PDF reports
- **SubmissionAPI**: Returns recommendations with submission results

## Task Completion

**Task 8.1**: Create ProductRecommender class ✓

Implementation includes:
- ✓ ProductRecommender class with get_recommendations method
- ✓ Returns oil extraction, candle making, aroma perfume for citrus fruit
- ✓ Returns composting, bio-fertilizer for non-citrus fruit
- ✓ Includes product descriptions from database
- ✓ Includes economic values from database
- ✓ Demo script for verification
- ✓ Documentation

All requirements (15.1, 15.2, 15.4, 15.5) have been validated and met.
