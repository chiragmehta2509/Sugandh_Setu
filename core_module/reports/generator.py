"""
Report generator for creating formatted reports.
"""

import json
import csv
import io
import uuid
import gzip
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List

from core_module.reports.models import (
    Report, ReportFormat, TimePeriod, GeographicLevel,
    AnalysisResult, WasteClassification, FragranceScore,
    EconomicProjection, EnvironmentalImpact
)


class ReportGenerator:
    """
    Generates formatted reports optimized for low-bandwidth networks.
    
    Supports analysis results, activity reports, and environmental impact reports
    in multiple formats (PDF, JSON, CSV) and languages.
    """
    
    def __init__(self, db_manager, template_engine=None):
        """
        Initialize report generator.
        
        Args:
            db_manager: DatabaseManager instance
            template_engine: TemplateEngine for rendering reports (optional)
        """
        self.db_manager = db_manager
        self.template_engine = template_engine
        self.version = "1.0"
    
    def generate_analysis_report(
        self, 
        analysis_id: str, 
        format: ReportFormat, 
        language: str = 'en'
    ) -> Report:
        """
        Generate analysis results report.
        
        Args:
            analysis_id: Analysis ID to generate report for
            format: Report format (PDF, JSON, CSV)
            language: Language code for multilingual rendering
            
        Returns:
            Report object with content and metadata
            
        Raises:
            ValueError: If analysis_id not found or invalid format
        """
        # Query analysis data from database
        query = """
            SELECT 
                analysis_id, user_id, image_id,
                waste_classification, fragrance_score,
                economic_projection, environmental_impact,
                gps_coordinates, created_at, processing_time_ms
            FROM analysis_results
            WHERE analysis_id = %(analysis_id)s
        """
        
        result = self.db_manager.execute_query(query, {'analysis_id': analysis_id})
        
        if not result.rows:
            raise ValueError(f"Analysis {analysis_id} not found")
        
        row = result.rows[0]
        
        # Build analysis data structure
        analysis_data = {
            'report_id': str(uuid.uuid4()),
            'generated_at': datetime.utcnow().isoformat() + 'Z',
            'version': self.version,
            'analysis': {
                'analysis_id': row[0],
                'user_id': row[1],
                'image_id': row[2],
                'waste_classification': row[3],
                'fragrance_score': row[4],
                'economic_projection': row[5],
                'environmental_impact': row[6],
                'gps_coordinates': row[7],
                'created_at': row[8].isoformat() + 'Z' if row[8] else None,
                'processing_time_ms': row[9]
            }
        }
        
        # Generate content based on format
        if format == ReportFormat.JSON:
            content = json.dumps(analysis_data, indent=2).encode('utf-8')
        elif format == ReportFormat.CSV:
            content = self._generate_analysis_csv(analysis_data)
        elif format == ReportFormat.PDF:
            # For MVP, generate JSON and note PDF generation would require additional library
            content = json.dumps(analysis_data, indent=2).encode('utf-8')
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        # Compress content
        compressed_content = gzip.compress(content)
        
        return Report(
            report_id=analysis_data['report_id'],
            report_type='analysis',
            format=format,
            content=compressed_content,
            size_bytes=len(compressed_content),
            generated_at=datetime.utcnow(),
            version=self.version,
            metadata={
                'analysis_id': analysis_id,
                'language': language,
                'compressed': True,
                'original_size': len(content)
            }
        )
    
    def generate_activity_report(
        self,
        user_id: str,
        time_period: TimePeriod,
        format: ReportFormat,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        page: int = 1,
        page_size: int = 1000
    ) -> Report:
        """
        Generate user activity report.
        
        Args:
            user_id: User ID to generate report for
            time_period: Time period for aggregation
            format: Report format
            start_date: Start date for custom period (ISO format)
            end_date: End date for custom period (ISO format)
            page: Page number for pagination
            page_size: Records per page (max 1000)
            
        Returns:
            Report object with paginated activity data
        """
        # Calculate date range based on time period
        end_dt = datetime.utcnow()
        
        if time_period == TimePeriod.DAILY:
            start_dt = end_dt - timedelta(days=1)
        elif time_period == TimePeriod.WEEKLY:
            start_dt = end_dt - timedelta(weeks=1)
        elif time_period == TimePeriod.MONTHLY:
            start_dt = end_dt - timedelta(days=30)
        elif time_period == TimePeriod.CUSTOM:
            if not start_date or not end_date:
                raise ValueError("start_date and end_date required for custom period")
            start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        else:
            raise ValueError(f"Invalid time period: {time_period}")
        
        # Ensure page_size doesn't exceed limit
        page_size = min(page_size, 1000)
        offset = (page - 1) * page_size
        
        # Query activity logs
        count_query = """
            SELECT COUNT(*) 
            FROM activity_logs
            WHERE user_id = %(user_id)s
            AND timestamp BETWEEN %(start_date)s AND %(end_date)s
        """
        
        data_query = """
            SELECT 
                log_id, user_id, action_type, timestamp,
                metadata, ip_address, success
            FROM activity_logs
            WHERE user_id = %(user_id)s
            AND timestamp BETWEEN %(start_date)s AND %(end_date)s
            ORDER BY timestamp DESC
            LIMIT %(limit)s OFFSET %(offset)s
        """
        
        params = {
            'user_id': user_id,
            'start_date': start_dt,
            'end_date': end_dt,
            'limit': page_size,
            'offset': offset
        }
        
        count_result = self.db_manager.execute_query(count_query, params)
        total_records = count_result.rows[0][0] if count_result.rows else 0
        
        data_result = self.db_manager.execute_query(data_query, params)
        
        # Build activity data
        activities = []
        for row in data_result.rows:
            activities.append({
                'log_id': row[0],
                'user_id': row[1],
                'action_type': row[2],
                'timestamp': row[3].isoformat() + 'Z' if row[3] else None,
                'metadata': row[4],
                'ip_address': str(row[5]) if row[5] else None,
                'success': row[6]
            })
        
        total_pages = (total_records + page_size - 1) // page_size
        
        activity_data = {
            'report_id': str(uuid.uuid4()),
            'generated_at': datetime.utcnow().isoformat() + 'Z',
            'version': self.version,
            'time_period': time_period.value,
            'start_date': start_dt.isoformat() + 'Z',
            'end_date': end_dt.isoformat() + 'Z',
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total_records': total_records,
                'total_pages': total_pages
            },
            'activities': activities
        }
        
        # Generate content based on format
        if format == ReportFormat.JSON:
            content = json.dumps(activity_data, indent=2).encode('utf-8')
        elif format == ReportFormat.CSV:
            content = self._generate_activity_csv(activity_data)
        elif format == ReportFormat.PDF:
            content = json.dumps(activity_data, indent=2).encode('utf-8')
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        # Compress content
        compressed_content = gzip.compress(content)
        
        return Report(
            report_id=activity_data['report_id'],
            report_type='activity',
            format=format,
            content=compressed_content,
            size_bytes=len(compressed_content),
            generated_at=datetime.utcnow(),
            version=self.version,
            metadata={
                'user_id': user_id,
                'time_period': time_period.value,
                'page': page,
                'page_size': page_size,
                'total_records': total_records,
                'total_pages': total_pages,
                'compressed': True,
                'original_size': len(content)
            }
        )
    
    def generate_environmental_report(
        self,
        geographic_level: GeographicLevel,
        region_id: str,
        time_period: TimePeriod,
        format: ReportFormat,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Report:
        """
        Generate environmental impact report.
        
        Args:
            geographic_level: Geographic aggregation level
            region_id: Region identifier
            time_period: Time period for aggregation
            format: Report format
            start_date: Start date for custom period (ISO format)
            end_date: End date for custom period (ISO format)
            
        Returns:
            Report object with environmental metrics
        """
        # Calculate date range
        end_dt = datetime.utcnow()
        
        if time_period == TimePeriod.DAILY:
            start_dt = end_dt - timedelta(days=1)
        elif time_period == TimePeriod.WEEKLY:
            start_dt = end_dt - timedelta(weeks=1)
        elif time_period == TimePeriod.MONTHLY:
            start_dt = end_dt - timedelta(days=30)
        elif time_period == TimePeriod.CUSTOM:
            if not start_date or not end_date:
                raise ValueError("start_date and end_date required for custom period")
            start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        else:
            raise ValueError(f"Invalid time period: {time_period}")
        
        # Query environmental impact data
        # For MVP, we aggregate from analysis_results table
        query = """
            SELECT 
                COUNT(*) as total_analyses,
                SUM((environmental_impact->>'co2_reduction_kg')::float) as total_co2_reduction,
                SUM((environmental_impact->>'waste_diverted_kg')::float) as total_waste_diverted,
                AVG((environmental_impact->>'resource_conservation_score')::float) as avg_conservation_score
            FROM analysis_results
            WHERE created_at BETWEEN %(start_date)s AND %(end_date)s
        """
        
        params = {
            'start_date': start_dt,
            'end_date': end_dt
        }
        
        result = self.db_manager.execute_query(query, params)
        
        if result.rows:
            row = result.rows[0]
            total_analyses = row[0] or 0
            total_co2_reduction = float(row[1]) if row[1] else 0.0
            total_waste_diverted = float(row[2]) if row[2] else 0.0
            avg_conservation_score = float(row[3]) if row[3] else 0.0
        else:
            total_analyses = 0
            total_co2_reduction = 0.0
            total_waste_diverted = 0.0
            avg_conservation_score = 0.0
        
        environmental_data = {
            'report_id': str(uuid.uuid4()),
            'generated_at': datetime.utcnow().isoformat() + 'Z',
            'version': self.version,
            'geographic_level': geographic_level.value,
            'region_id': region_id,
            'time_period': time_period.value,
            'start_date': start_dt.isoformat() + 'Z',
            'end_date': end_dt.isoformat() + 'Z',
            'metrics': {
                'total_analyses': total_analyses,
                'total_waste_processed_kg': total_waste_diverted,
                'co2_reduction_kg': total_co2_reduction,
                'resource_conservation_score': round(avg_conservation_score, 2)
            }
        }
        
        # Generate content based on format
        if format == ReportFormat.JSON:
            content = json.dumps(environmental_data, indent=2).encode('utf-8')
        elif format == ReportFormat.CSV:
            content = self._generate_environmental_csv(environmental_data)
        elif format == ReportFormat.PDF:
            content = json.dumps(environmental_data, indent=2).encode('utf-8')
        else:
            raise ValueError(f"Unsupported format: {format}")
        
        # Compress content
        compressed_content = gzip.compress(content)
        
        return Report(
            report_id=environmental_data['report_id'],
            report_type='environmental',
            format=format,
            content=compressed_content,
            size_bytes=len(compressed_content),
            generated_at=datetime.utcnow(),
            version=self.version,
            metadata={
                'geographic_level': geographic_level.value,
                'region_id': region_id,
                'time_period': time_period.value,
                'compressed': True,
                'original_size': len(content),
                'metrics': environmental_data['metrics']
            }
        )
    
    def _generate_analysis_csv(self, data: Dict[str, Any]) -> bytes:
        """Generate CSV format for analysis report."""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Field', 'Value'])
        
        # Write metadata
        writer.writerow(['Report ID', data['report_id']])
        writer.writerow(['Generated At', data['generated_at']])
        writer.writerow(['Version', data['version']])
        
        # Write analysis data
        analysis = data['analysis']
        writer.writerow(['Analysis ID', analysis['analysis_id']])
        writer.writerow(['User ID', analysis['user_id']])
        writer.writerow(['Image ID', analysis['image_id']])
        
        # Flatten nested structures
        if analysis.get('waste_classification'):
            wc = analysis['waste_classification']
            writer.writerow(['Waste Type', wc.get('primary_type', '')])
            writer.writerow(['Confidence', wc.get('confidence', '')])
        
        if analysis.get('fragrance_score'):
            fs = analysis['fragrance_score']
            writer.writerow(['Fragrance Overall Score', fs.get('overall_score', '')])
            writer.writerow(['Fragrance Intensity', fs.get('intensity', '')])
            writer.writerow(['Fragrance Quality', fs.get('quality', '')])
            writer.writerow(['Fragrance Longevity', fs.get('longevity', '')])
        
        if analysis.get('economic_projection'):
            ep = analysis['economic_projection']
            writer.writerow(['Estimated Value (INR)', ep.get('estimated_value_inr', '')])
            writer.writerow(['Market Demand', ep.get('market_demand', '')])
            writer.writerow(['Processing Cost (INR)', ep.get('processing_cost_inr', '')])
            writer.writerow(['Net Value (INR)', ep.get('net_value_inr', '')])
        
        if analysis.get('environmental_impact'):
            ei = analysis['environmental_impact']
            writer.writerow(['CO2 Reduction (kg)', ei.get('co2_reduction_kg', '')])
            writer.writerow(['Waste Diverted (kg)', ei.get('waste_diverted_kg', '')])
            writer.writerow(['Resource Conservation Score', ei.get('resource_conservation_score', '')])
        
        return output.getvalue().encode('utf-8')
    
    def _generate_activity_csv(self, data: Dict[str, Any]) -> bytes:
        """Generate CSV format for activity report."""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Log ID', 'User ID', 'Action Type', 'Timestamp', 'IP Address', 'Success'])
        
        # Write activity rows
        for activity in data['activities']:
            writer.writerow([
                activity['log_id'],
                activity['user_id'],
                activity['action_type'],
                activity['timestamp'],
                activity.get('ip_address', ''),
                activity['success']
            ])
        
        return output.getvalue().encode('utf-8')
    
    def _generate_environmental_csv(self, data: Dict[str, Any]) -> bytes:
        """Generate CSV format for environmental report."""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Metric', 'Value'])
        
        # Write metadata
        writer.writerow(['Report ID', data['report_id']])
        writer.writerow(['Generated At', data['generated_at']])
        writer.writerow(['Geographic Level', data['geographic_level']])
        writer.writerow(['Region ID', data['region_id']])
        writer.writerow(['Time Period', data['time_period']])
        writer.writerow(['Start Date', data['start_date']])
        writer.writerow(['End Date', data['end_date']])
        
        # Write metrics
        metrics = data['metrics']
        writer.writerow(['Total Analyses', metrics['total_analyses']])
        writer.writerow(['Total Waste Processed (kg)', metrics['total_waste_processed_kg']])
        writer.writerow(['CO2 Reduction (kg)', metrics['co2_reduction_kg']])
        writer.writerow(['Resource Conservation Score', metrics['resource_conservation_score']])
        
        return output.getvalue().encode('utf-8')
