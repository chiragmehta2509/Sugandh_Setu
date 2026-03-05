"""
Demo script showing usage of report data models.

This script demonstrates how to create and use the report data models
for the SugandhSetu Core Module.
"""

from datetime import datetime
from core_module.reports import (
    ReportFormat,
    TimePeriod,
    GeographicLevel,
    Report,
    WasteClassification,
    FragranceScore,
    EconomicProjection,
    EnvironmentalImpact,
    AnalysisResult,
)


def demo_enums():
    """Demonstrate enum usage."""
    print("=== Report Enums Demo ===\n")
    
    print("Available Report Formats:")
    for format_type in ReportFormat:
        print(f"  - {format_type.name}: {format_type.value}")
    
    print("\nAvailable Time Periods:")
    for period in TimePeriod:
        print(f"  - {period.name}: {period.value}")
    
    print("\nAvailable Geographic Levels:")
    for level in GeographicLevel:
        print(f"  - {level.name}: {level.value}")
    print()


def demo_waste_classification():
    """Demonstrate WasteClassification model."""
    print("=== Waste Classification Demo ===\n")
    
    classification = WasteClassification(
        primary_type="flower_waste",
        confidence=0.95,
        secondary_types=["leaf_waste", "stem_waste"]
    )
    
    print(f"Primary Type: {classification.primary_type}")
    print(f"Confidence: {classification.confidence * 100:.1f}%")
    print(f"Secondary Types: {', '.join(classification.secondary_types)}")
    print()


def demo_fragrance_score():
    """Demonstrate FragranceScore model."""
    print("=== Fragrance Score Demo ===\n")
    
    score = FragranceScore(
        overall_score=8.2,
        intensity=7.5,
        quality=8.9,
        longevity=8.0
    )
    
    print(f"Overall Score: {score.overall_score}/10.0")
    print(f"Intensity: {score.intensity}/10.0")
    print(f"Quality: {score.quality}/10.0")
    print(f"Longevity: {score.longevity}/10.0")
    print()


def demo_economic_projection():
    """Demonstrate EconomicProjection model."""
    print("=== Economic Projection Demo ===\n")
    
    projection = EconomicProjection(
        estimated_value_inr=1250.0,
        market_demand="high",
        processing_cost_inr=300.0,
        net_value_inr=950.0
    )
    
    print(f"Estimated Value: ₹{projection.estimated_value_inr:.2f}")
    print(f"Market Demand: {projection.market_demand}")
    print(f"Processing Cost: ₹{projection.processing_cost_inr:.2f}")
    print(f"Net Value: ₹{projection.net_value_inr:.2f}")
    print()


def demo_environmental_impact():
    """Demonstrate EnvironmentalImpact model."""
    print("=== Environmental Impact Demo ===\n")
    
    impact = EnvironmentalImpact(
        co2_reduction_kg=2.5,
        waste_diverted_kg=5.0,
        resource_conservation_score=7.8
    )
    
    print(f"CO2 Reduction: {impact.co2_reduction_kg} kg")
    print(f"Waste Diverted: {impact.waste_diverted_kg} kg")
    print(f"Resource Conservation Score: {impact.resource_conservation_score}/10.0")
    print()


def demo_complete_analysis():
    """Demonstrate complete AnalysisResult with all components."""
    print("=== Complete Analysis Result Demo ===\n")
    
    # Create all components
    classification = WasteClassification(
        primary_type="flower_waste",
        confidence=0.95,
        secondary_types=["leaf_waste"]
    )
    
    fragrance = FragranceScore(
        overall_score=8.2,
        intensity=7.5,
        quality=8.9,
        longevity=8.0
    )
    
    economic = EconomicProjection(
        estimated_value_inr=1250.0,
        market_demand="high",
        processing_cost_inr=300.0,
        net_value_inr=950.0
    )
    
    environmental = EnvironmentalImpact(
        co2_reduction_kg=2.5,
        waste_diverted_kg=5.0,
        resource_conservation_score=7.8
    )
    
    # Create complete analysis result
    analysis = AnalysisResult(
        analysis_id="550e8400-e29b-41d4-a716-446655440000",
        user_id="123e4567-e89b-12d3-a456-426614174000",
        image_id="789e0123-e45b-67c8-d901-234567890abc",
        waste_classification=classification,
        fragrance_score=fragrance,
        economic_projection=economic,
        environmental_impact=environmental,
        created_at=datetime.utcnow(),
        processing_time_ms=250,
        gps_coordinates={"latitude": 28.6139, "longitude": 77.2090}
    )
    
    print(f"Analysis ID: {analysis.analysis_id}")
    print(f"User ID: {analysis.user_id}")
    print(f"Image ID: {analysis.image_id}")
    print(f"Processing Time: {analysis.processing_time_ms}ms")
    print(f"GPS: {analysis.gps_coordinates['latitude']}, {analysis.gps_coordinates['longitude']}")
    print(f"\nWaste Type: {analysis.waste_classification.primary_type}")
    print(f"Fragrance Score: {analysis.fragrance_score.overall_score}/10.0")
    print(f"Economic Value: ₹{analysis.economic_projection.net_value_inr:.2f}")
    print(f"CO2 Reduction: {analysis.environmental_impact.co2_reduction_kg} kg")
    print()


def demo_report_creation():
    """Demonstrate Report model creation."""
    print("=== Report Creation Demo ===\n")
    
    # Create reports in different formats
    for format_type in [ReportFormat.PDF, ReportFormat.JSON, ReportFormat.CSV]:
        report = Report(
            report_id=f"report-{format_type.value}-001",
            report_type="analysis",
            format=format_type,
            content=b"Sample report content",
            size_bytes=len(b"Sample report content"),
            generated_at=datetime.utcnow(),
            version="1.0",
            metadata={
                "language": "en",
                "user_id": "123e4567-e89b-12d3-a456-426614174000"
            }
        )
        
        print(f"Report ID: {report.report_id}")
        print(f"Format: {report.format.value.upper()}")
        print(f"Type: {report.report_type}")
        print(f"Size: {report.size_bytes} bytes")
        print(f"Version: {report.version}")
        print(f"Language: {report.metadata.get('language')}")
        print()


def main():
    """Run all demos."""
    print("\n" + "="*60)
    print("SugandhSetu Report Models Demo")
    print("="*60 + "\n")
    
    demo_enums()
    demo_waste_classification()
    demo_fragrance_score()
    demo_economic_projection()
    demo_environmental_impact()
    demo_complete_analysis()
    demo_report_creation()
    
    print("="*60)
    print("Demo completed successfully!")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
