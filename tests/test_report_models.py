"""
Unit tests for report data models and enums.

Tests the report models including enums, dataclasses, and validation logic.
"""

import pytest
from datetime import datetime
from core_module.reports.models import (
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


class TestEnums:
    """Test report enum types."""
    
    def test_report_format_values(self):
        """Test ReportFormat enum has correct values."""
        assert ReportFormat.PDF.value == "pdf"
        assert ReportFormat.JSON.value == "json"
        assert ReportFormat.CSV.value == "csv"
    
    def test_time_period_values(self):
        """Test TimePeriod enum has correct values."""
        assert TimePeriod.DAILY.value == "daily"
        assert TimePeriod.WEEKLY.value == "weekly"
        assert TimePeriod.MONTHLY.value == "monthly"
        assert TimePeriod.CUSTOM.value == "custom"
    
    def test_geographic_level_values(self):
        """Test GeographicLevel enum has correct values."""
        assert GeographicLevel.REGION.value == "region"
        assert GeographicLevel.DISTRICT.value == "district"
        assert GeographicLevel.STATE.value == "state"


class TestReport:
    """Test Report dataclass."""
    
    def test_report_creation(self):
        """Test creating a Report instance."""
        now = datetime.utcnow()
        report = Report(
            report_id="test-123",
            report_type="analysis",
            format=ReportFormat.PDF,
            content=b"test content",
            size_bytes=12,
            generated_at=now,
            version="1.0",
            metadata={"language": "en"}
        )
        
        assert report.report_id == "test-123"
        assert report.report_type == "analysis"
        assert report.format == ReportFormat.PDF
        assert report.content == b"test content"
        assert report.size_bytes == 12
        assert report.generated_at == now
        assert report.version == "1.0"
        assert report.metadata == {"language": "en"}
    
    def test_report_default_metadata(self):
        """Test Report has empty dict as default metadata."""
        now = datetime.utcnow()
        report = Report(
            report_id="test-123",
            report_type="analysis",
            format=ReportFormat.JSON,
            content=b"{}",
            size_bytes=2,
            generated_at=now,
            version="1.0"
        )
        
        assert report.metadata == {}


class TestWasteClassification:
    """Test WasteClassification dataclass."""
    
    def test_waste_classification_creation(self):
        """Test creating a WasteClassification instance."""
        classification = WasteClassification(
            primary_type="flower_waste",
            confidence=0.95,
            secondary_types=["leaf_waste", "stem_waste"]
        )
        
        assert classification.primary_type == "flower_waste"
        assert classification.confidence == 0.95
        assert classification.secondary_types == ["leaf_waste", "stem_waste"]
    
    def test_waste_classification_default_secondary_types(self):
        """Test WasteClassification has empty list as default secondary_types."""
        classification = WasteClassification(
            primary_type="flower_waste",
            confidence=0.95
        )
        
        assert classification.secondary_types == []
    
    def test_waste_classification_confidence_validation(self):
        """Test confidence must be between 0.0 and 1.0."""
        # Valid confidence values
        WasteClassification(primary_type="test", confidence=0.0)
        WasteClassification(primary_type="test", confidence=0.5)
        WasteClassification(primary_type="test", confidence=1.0)
        
        # Invalid confidence values
        with pytest.raises(ValueError, match="Confidence must be between 0.0 and 1.0"):
            WasteClassification(primary_type="test", confidence=-0.1)
        
        with pytest.raises(ValueError, match="Confidence must be between 0.0 and 1.0"):
            WasteClassification(primary_type="test", confidence=1.1)


class TestFragranceScore:
    """Test FragranceScore dataclass."""
    
    def test_fragrance_score_creation(self):
        """Test creating a FragranceScore instance."""
        score = FragranceScore(
            overall_score=8.2,
            intensity=7.5,
            quality=8.9,
            longevity=8.0
        )
        
        assert score.overall_score == 8.2
        assert score.intensity == 7.5
        assert score.quality == 8.9
        assert score.longevity == 8.0
    
    def test_fragrance_score_validation(self):
        """Test all scores must be between 0.0 and 10.0."""
        # Valid scores
        FragranceScore(overall_score=0.0, intensity=5.0, quality=10.0, longevity=7.5)
        
        # Invalid overall_score
        with pytest.raises(ValueError, match="overall_score must be between 0.0 and 10.0"):
            FragranceScore(overall_score=-0.1, intensity=5.0, quality=5.0, longevity=5.0)
        
        with pytest.raises(ValueError, match="overall_score must be between 0.0 and 10.0"):
            FragranceScore(overall_score=10.1, intensity=5.0, quality=5.0, longevity=5.0)
        
        # Invalid intensity
        with pytest.raises(ValueError, match="intensity must be between 0.0 and 10.0"):
            FragranceScore(overall_score=5.0, intensity=-0.1, quality=5.0, longevity=5.0)
        
        # Invalid quality
        with pytest.raises(ValueError, match="quality must be between 0.0 and 10.0"):
            FragranceScore(overall_score=5.0, intensity=5.0, quality=10.1, longevity=5.0)
        
        # Invalid longevity
        with pytest.raises(ValueError, match="longevity must be between 0.0 and 10.0"):
            FragranceScore(overall_score=5.0, intensity=5.0, quality=5.0, longevity=-0.1)


class TestEconomicProjection:
    """Test EconomicProjection dataclass."""
    
    def test_economic_projection_creation(self):
        """Test creating an EconomicProjection instance."""
        projection = EconomicProjection(
            estimated_value_inr=1250.0,
            market_demand="high",
            processing_cost_inr=300.0,
            net_value_inr=950.0
        )
        
        assert projection.estimated_value_inr == 1250.0
        assert projection.market_demand == "high"
        assert projection.processing_cost_inr == 300.0
        assert projection.net_value_inr == 950.0
    
    def test_economic_projection_market_demand_validation(self):
        """Test market_demand must be low, medium, or high."""
        # Valid market demands
        EconomicProjection(estimated_value_inr=100, market_demand="low", 
                          processing_cost_inr=50, net_value_inr=50)
        EconomicProjection(estimated_value_inr=100, market_demand="medium", 
                          processing_cost_inr=50, net_value_inr=50)
        EconomicProjection(estimated_value_inr=100, market_demand="high", 
                          processing_cost_inr=50, net_value_inr=50)
        
        # Invalid market demand
        with pytest.raises(ValueError, match="market_demand must be one of"):
            EconomicProjection(estimated_value_inr=100, market_demand="invalid", 
                             processing_cost_inr=50, net_value_inr=50)
    
    def test_economic_projection_value_validation(self):
        """Test economic values must be non-negative."""
        # Valid values
        EconomicProjection(estimated_value_inr=0, market_demand="low", 
                          processing_cost_inr=0, net_value_inr=0)
        
        # Invalid estimated_value_inr
        with pytest.raises(ValueError, match="estimated_value_inr must be non-negative"):
            EconomicProjection(estimated_value_inr=-100, market_demand="low", 
                             processing_cost_inr=50, net_value_inr=50)
        
        # Invalid processing_cost_inr
        with pytest.raises(ValueError, match="processing_cost_inr must be non-negative"):
            EconomicProjection(estimated_value_inr=100, market_demand="low", 
                             processing_cost_inr=-50, net_value_inr=50)


class TestEnvironmentalImpact:
    """Test EnvironmentalImpact dataclass."""
    
    def test_environmental_impact_creation(self):
        """Test creating an EnvironmentalImpact instance."""
        impact = EnvironmentalImpact(
            co2_reduction_kg=2.5,
            waste_diverted_kg=5.0,
            resource_conservation_score=7.8
        )
        
        assert impact.co2_reduction_kg == 2.5
        assert impact.waste_diverted_kg == 5.0
        assert impact.resource_conservation_score == 7.8
    
    def test_environmental_impact_validation(self):
        """Test environmental metrics validation."""
        # Valid values
        EnvironmentalImpact(co2_reduction_kg=0, waste_diverted_kg=0, 
                           resource_conservation_score=0.0)
        EnvironmentalImpact(co2_reduction_kg=100, waste_diverted_kg=200, 
                           resource_conservation_score=10.0)
        
        # Invalid co2_reduction_kg
        with pytest.raises(ValueError, match="co2_reduction_kg must be non-negative"):
            EnvironmentalImpact(co2_reduction_kg=-1, waste_diverted_kg=5, 
                               resource_conservation_score=5.0)
        
        # Invalid waste_diverted_kg
        with pytest.raises(ValueError, match="waste_diverted_kg must be non-negative"):
            EnvironmentalImpact(co2_reduction_kg=5, waste_diverted_kg=-1, 
                               resource_conservation_score=5.0)
        
        # Invalid resource_conservation_score
        with pytest.raises(ValueError, match="resource_conservation_score must be between 0.0 and 10.0"):
            EnvironmentalImpact(co2_reduction_kg=5, waste_diverted_kg=5, 
                               resource_conservation_score=-0.1)
        
        with pytest.raises(ValueError, match="resource_conservation_score must be between 0.0 and 10.0"):
            EnvironmentalImpact(co2_reduction_kg=5, waste_diverted_kg=5, 
                               resource_conservation_score=10.1)


class TestAnalysisResult:
    """Test AnalysisResult dataclass."""
    
    def test_analysis_result_creation(self):
        """Test creating an AnalysisResult instance."""
        now = datetime.utcnow()
        
        classification = WasteClassification(
            primary_type="flower_waste",
            confidence=0.95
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
        
        result = AnalysisResult(
            analysis_id="analysis-123",
            user_id="user-456",
            image_id="image-789",
            waste_classification=classification,
            fragrance_score=fragrance,
            economic_projection=economic,
            environmental_impact=environmental,
            created_at=now,
            processing_time_ms=250,
            gps_coordinates={"latitude": 28.6139, "longitude": 77.2090}
        )
        
        assert result.analysis_id == "analysis-123"
        assert result.user_id == "user-456"
        assert result.image_id == "image-789"
        assert result.waste_classification == classification
        assert result.fragrance_score == fragrance
        assert result.economic_projection == economic
        assert result.environmental_impact == environmental
        assert result.created_at == now
        assert result.processing_time_ms == 250
        assert result.gps_coordinates == {"latitude": 28.6139, "longitude": 77.2090}
    
    def test_analysis_result_optional_gps(self):
        """Test AnalysisResult with no GPS coordinates."""
        now = datetime.utcnow()
        
        result = AnalysisResult(
            analysis_id="analysis-123",
            user_id="user-456",
            image_id="image-789",
            waste_classification=WasteClassification(primary_type="test", confidence=0.9),
            fragrance_score=FragranceScore(overall_score=5, intensity=5, quality=5, longevity=5),
            economic_projection=EconomicProjection(estimated_value_inr=100, market_demand="low", 
                                                   processing_cost_inr=50, net_value_inr=50),
            environmental_impact=EnvironmentalImpact(co2_reduction_kg=1, waste_diverted_kg=2, 
                                                     resource_conservation_score=5.0),
            created_at=now,
            processing_time_ms=250
        )
        
        assert result.gps_coordinates is None
    
    def test_analysis_result_processing_time_validation(self):
        """Test processing_time_ms must be non-negative."""
        now = datetime.utcnow()
        
        # Valid processing time
        AnalysisResult(
            analysis_id="test",
            user_id="test",
            image_id="test",
            waste_classification=WasteClassification(primary_type="test", confidence=0.9),
            fragrance_score=FragranceScore(overall_score=5, intensity=5, quality=5, longevity=5),
            economic_projection=EconomicProjection(estimated_value_inr=100, market_demand="low", 
                                                   processing_cost_inr=50, net_value_inr=50),
            environmental_impact=EnvironmentalImpact(co2_reduction_kg=1, waste_diverted_kg=2, 
                                                     resource_conservation_score=5.0),
            created_at=now,
            processing_time_ms=0
        )
        
        # Invalid processing time
        with pytest.raises(ValueError, match="processing_time_ms must be non-negative"):
            AnalysisResult(
                analysis_id="test",
                user_id="test",
                image_id="test",
                waste_classification=WasteClassification(primary_type="test", confidence=0.9),
                fragrance_score=FragranceScore(overall_score=5, intensity=5, quality=5, longevity=5),
                economic_projection=EconomicProjection(estimated_value_inr=100, market_demand="low", 
                                                       processing_cost_inr=50, net_value_inr=50),
                environmental_impact=EnvironmentalImpact(co2_reduction_kg=1, waste_diverted_kg=2, 
                                                         resource_conservation_score=5.0),
                created_at=now,
                processing_time_ms=-1
            )


class TestModelIntegration:
    """Test integration between models."""
    
    def test_complete_analysis_workflow(self):
        """Test creating a complete analysis result with all components."""
        now = datetime.utcnow()
        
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
        
        # Create analysis result
        analysis = AnalysisResult(
            analysis_id="analysis-123",
            user_id="user-456",
            image_id="image-789",
            waste_classification=classification,
            fragrance_score=fragrance,
            economic_projection=economic,
            environmental_impact=environmental,
            created_at=now,
            processing_time_ms=250,
            gps_coordinates={"latitude": 28.6139, "longitude": 77.2090}
        )
        
        # Verify all components are accessible
        assert analysis.waste_classification.primary_type == "flower_waste"
        assert analysis.fragrance_score.overall_score == 8.2
        assert analysis.economic_projection.market_demand == "high"
        assert analysis.environmental_impact.co2_reduction_kg == 2.5
    
    def test_report_with_different_formats(self):
        """Test creating reports with different formats."""
        now = datetime.utcnow()
        
        for format_type in [ReportFormat.PDF, ReportFormat.JSON, ReportFormat.CSV]:
            report = Report(
                report_id=f"report-{format_type.value}",
                report_type="analysis",
                format=format_type,
                content=b"test content",
                size_bytes=12,
                generated_at=now,
                version="1.0"
            )
            
            assert report.format == format_type
            assert report.format.value in ["pdf", "json", "csv"]
