"""
Report data models and enums for the Report Generator component.

This module defines the data structures used for report generation including
report formats, time periods, geographic levels, and analysis result models.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional, Dict, Any


class ReportFormat(Enum):
    """Supported report output formats."""
    PDF = "pdf"
    JSON = "json"
    CSV = "csv"


class TimePeriod(Enum):
    """Time period options for report aggregation."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    CUSTOM = "custom"


class GeographicLevel(Enum):
    """Geographic aggregation levels for environmental reports."""
    REGION = "region"
    DISTRICT = "district"
    STATE = "state"


@dataclass
class Report:
    """
    Report container with metadata and content.
    
    Attributes:
        report_id: Unique identifier for the report (UUID)
        report_type: Type of report (analysis, activity, environmental)
        format: Output format (PDF, JSON, CSV)
        content: Report content as bytes
        size_bytes: Size of the report in bytes
        generated_at: Timestamp when report was generated
        version: Report version identifier
        metadata: Additional report metadata
    """
    report_id: str
    report_type: str
    format: ReportFormat
    content: bytes
    size_bytes: int
    generated_at: datetime
    version: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class WasteClassification:
    """
    Waste classification results from image analysis.
    
    Attributes:
        primary_type: Primary waste type identified
        confidence: Confidence score (0.0 to 1.0)
        secondary_types: List of secondary waste types detected
    """
    primary_type: str
    confidence: float
    secondary_types: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        """Validate confidence is within valid range."""
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"Confidence must be between 0.0 and 1.0, got {self.confidence}")


@dataclass
class FragranceScore:
    """
    Fragrance scoring results from ML analysis.
    
    Attributes:
        overall_score: Overall fragrance score (0.0 to 10.0)
        intensity: Fragrance intensity score (0.0 to 10.0)
        quality: Fragrance quality score (0.0 to 10.0)
        longevity: Fragrance longevity score (0.0 to 10.0)
    """
    overall_score: float
    intensity: float
    quality: float
    longevity: float
    
    def __post_init__(self):
        """Validate all scores are within valid range."""
        for field_name in ['overall_score', 'intensity', 'quality', 'longevity']:
            value = getattr(self, field_name)
            if not 0.0 <= value <= 10.0:
                raise ValueError(f"{field_name} must be between 0.0 and 10.0, got {value}")


@dataclass
class EconomicProjection:
    """
    Economic projection for waste processing.
    
    Attributes:
        estimated_value_inr: Estimated market value in INR
        market_demand: Market demand level (low, medium, high)
        processing_cost_inr: Estimated processing cost in INR
        net_value_inr: Net value after processing costs in INR
    """
    estimated_value_inr: float
    market_demand: str
    processing_cost_inr: float
    net_value_inr: float
    
    def __post_init__(self):
        """Validate market demand is a valid value."""
        valid_demands = ['low', 'medium', 'high']
        if self.market_demand not in valid_demands:
            raise ValueError(f"market_demand must be one of {valid_demands}, got {self.market_demand}")
        
        # Validate economic values are non-negative
        if self.estimated_value_inr < 0:
            raise ValueError(f"estimated_value_inr must be non-negative, got {self.estimated_value_inr}")
        if self.processing_cost_inr < 0:
            raise ValueError(f"processing_cost_inr must be non-negative, got {self.processing_cost_inr}")


@dataclass
class EnvironmentalImpact:
    """
    Environmental impact metrics for waste processing.
    
    Attributes:
        co2_reduction_kg: CO2 reduction in kilograms
        waste_diverted_kg: Waste diverted from landfills in kilograms
        resource_conservation_score: Resource conservation score (0.0 to 10.0)
    """
    co2_reduction_kg: float
    waste_diverted_kg: float
    resource_conservation_score: float
    
    def __post_init__(self):
        """Validate environmental metrics are within valid ranges."""
        if self.co2_reduction_kg < 0:
            raise ValueError(f"co2_reduction_kg must be non-negative, got {self.co2_reduction_kg}")
        if self.waste_diverted_kg < 0:
            raise ValueError(f"waste_diverted_kg must be non-negative, got {self.waste_diverted_kg}")
        if not 0.0 <= self.resource_conservation_score <= 10.0:
            raise ValueError(f"resource_conservation_score must be between 0.0 and 10.0, got {self.resource_conservation_score}")


@dataclass
class AnalysisResult:
    """
    Complete analysis result containing all analysis components.
    
    Attributes:
        analysis_id: Unique identifier for the analysis (UUID)
        user_id: User who requested the analysis (UUID)
        image_id: Image that was analyzed (UUID)
        waste_classification: Waste classification results
        fragrance_score: Fragrance scoring results
        economic_projection: Economic projection results
        environmental_impact: Environmental impact metrics
        gps_coordinates: Optional GPS coordinates where image was taken
        created_at: Timestamp when analysis was created
        processing_time_ms: Processing time in milliseconds
    """
    analysis_id: str
    user_id: str
    image_id: str
    waste_classification: WasteClassification
    fragrance_score: FragranceScore
    economic_projection: EconomicProjection
    environmental_impact: EnvironmentalImpact
    created_at: datetime
    processing_time_ms: int
    gps_coordinates: Optional[Dict[str, float]] = None
    
    def __post_init__(self):
        """Validate processing time is non-negative."""
        if self.processing_time_ms < 0:
            raise ValueError(f"processing_time_ms must be non-negative, got {self.processing_time_ms}")
