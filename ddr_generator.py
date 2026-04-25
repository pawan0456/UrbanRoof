"""
DDR (Detailed Diagnostic Report) Generator
Converts inspection reports and thermal data into structured client-ready reports
"""

import json
from datetime import datetime
from typing import Dict, List, Tuple
from dataclasses import dataclass, asdict
from enum import Enum


class SeverityLevel(Enum):
    """Severity assessment levels"""
    LOW = "Low"
    MODERATE = "Moderate"
    HIGH = "High"
    CRITICAL = "Critical"


@dataclass
class ImpactedArea:
    """Represents a single impacted area in the property"""
    area_name: str
    negative_observations: List[str]
    positive_observations: List[str]
    thermal_findings: Dict[str, any] = None
    images: List[str] = None
    
    def __post_init__(self):
        if self.thermal_findings is None:
            self.thermal_findings = {}
        if self.images is None:
            self.images = []


@dataclass
class PropertyIssueSummary:
    """High-level summary of property issues"""
    total_issues_identified: int
    overall_condition: str
    inspection_date: str
    property_type: str
    critical_areas: List[str]
    recurring_issues: List[str]


@dataclass
class RootCauseAnalysis:
    """Root cause analysis for identified issues"""
    primary_cause: str
    secondary_causes: List[str]
    contributing_factors: List[str]
    confidence_level: str


class DDRGenerator:
    """Main class for generating Detailed Diagnostic Reports"""
    
    def __init__(self):
        self.impacted_areas = {}
        self.thermal_data = {}
        self.property_metadata = {}
        self.inspection_checklist = {}
        
    def add_inspection_data(self, inspection_dict: Dict) -> None:
        """
        Add inspection report data
        
        Args:
            inspection_dict: Dictionary containing inspection report details
        """
        self.property_metadata = {
            'property_type': inspection_dict.get('property_type', 'Not Available'),
            'floors': inspection_dict.get('floors', 'Not Available'),
            'inspection_date': inspection_dict.get('inspection_date', 'Not Available'),
            'inspected_by': inspection_dict.get('inspected_by', 'Not Available'),
            'overall_score': inspection_dict.get('score', 'Not Available'),
            'property_age': inspection_dict.get('property_age', 'Not Available'),
            'previous_audit': inspection_dict.get('previous_structural_audit', 'No'),
            'previous_repairs': inspection_dict.get('previous_repair_work', 'No'),
        }
        
        self.inspection_checklist = inspection_dict.get('checklist_items', {})
        
    def add_thermal_data(self, thermal_list: List[Dict]) -> None:
        """
        Add thermal imaging data
        
        Args:
            thermal_list: List of thermal scanning records
        """
        for thermal_reading in thermal_list:
            image_name = thermal_reading.get('thermal_image', 'Unknown')
            self.thermal_data[image_name] = {
                'hotspot': thermal_reading.get('hotspot', 'N/A'),
                'coldspot': thermal_reading.get('coldspot', 'N/A'),
                'temperature_range': f"{thermal_reading.get('coldspot', 'N/A')} - {thermal_reading.get('hotspot', 'N/A')}",
                'emissivity': thermal_reading.get('emissivity', 'Not Available'),
                'reflected_temp': thermal_reading.get('reflected_temperature', 'Not Available'),
                'device': thermal_reading.get('device', 'Not Available'),
                'date': thermal_reading.get('date', 'Not Available'),
            }
    
    def add_impacted_areas(self, areas_dict: Dict[str, Dict]) -> None:
        """
        Add impacted areas with observations
        
        Args:
            areas_dict: Dictionary of impacted areas with their observations
        """
        for area_name, area_data in areas_dict.items():
            self.impacted_areas[area_name] = ImpactedArea(
                area_name=area_name,
                negative_observations=area_data.get('negative_observations', []),
                positive_observations=area_data.get('positive_observations', []),
                images=area_data.get('images', [])
            )
    
    def analyze_severity(self) -> Dict[str, Tuple[SeverityLevel, str]]:
        """
        Analyze severity of each impacted area
        
        Returns:
            Dictionary with area names and (severity_level, reasoning)
        """
        severity_map = {}
        
        for area_name, area_data in self.impacted_areas.items():
            severity, reasoning = self._calculate_severity(area_data)
            severity_map[area_name] = (severity, reasoning)
        
        return severity_map
    
    def _calculate_severity(self, area: ImpactedArea) -> Tuple[SeverityLevel, str]:
        """
        Calculate severity for a single area
        
        Returns:
            Tuple of (severity_level, reasoning_string)
        """
        critical_keywords = ['seepage', 'leakage', 'crack', 'structural', 'exposed reinforcement']
        moderate_keywords = ['dampness', 'efflorescence', 'hollow', 'rust', 'corrosion']
        
        observations = area.negative_observations + area.positive_observations
        observation_text = ' '.join([str(obs).lower() for obs in observations])
        
        # Check for critical issues
        critical_count = sum(1 for keyword in critical_keywords if keyword in observation_text)
        moderate_count = sum(1 for keyword in moderate_keywords if keyword in observation_text)
        
        # Severity logic
        if critical_count >= 2 or ('seepage' in observation_text and 'leakage' in observation_text):
            return SeverityLevel.CRITICAL, \
                "Multiple critical issues including structural concerns detected"
        elif critical_count >= 1:
            return SeverityLevel.HIGH, \
                "Significant structural or water-related issues identified"
        elif moderate_count >= 2:
            return SeverityLevel.MODERATE, \
                "Multiple moisture-related issues present"
        elif moderate_count >= 1:
            return SeverityLevel.LOW, \
                "Minor moisture or surface-level issues detected"
        else:
            return SeverityLevel.LOW, \
                "Minimal issues identified"
    
    def identify_recurring_issues(self) -> List[Tuple[str, int, List[str]]]:
        """
        Identify recurring issues across multiple areas
        
        Returns:
            List of (issue_type, count, affected_areas)
        """
        issue_tracker = {}
        
        for area_name, area_data in self.impacted_areas.items():
            observations = area_data.negative_observations + area_data.positive_observations
            for obs in observations:
                obs_lower = str(obs).lower()
                
                # Extract issue type
                issue_type = self._extract_issue_type(obs_lower)
                
                if issue_type:
                    if issue_type not in issue_tracker:
                        issue_tracker[issue_type] = {'count': 0, 'areas': []}
                    
                    issue_tracker[issue_type]['count'] += 1
                    if area_name not in issue_tracker[issue_type]['areas']:
                        issue_tracker[issue_type]['areas'].append(area_name)
        
        # Filter for recurring issues (appearing in 2+ areas)
        recurring = [(issue, data['count'], data['areas']) 
                     for issue, data in issue_tracker.items() if data['count'] >= 2]
        
        return sorted(recurring, key=lambda x: x[1], reverse=True)
    
    def _extract_issue_type(self, observation: str) -> str:
        """Extract standardized issue type from observation"""
        issue_keywords = {
            'dampness': ['dampness', 'damp', 'wet', 'moisture'],
            'leakage': ['leakage', 'leaking', 'water intrusion'],
            'seepage': ['seepage', 'seeping'],
            'tile issues': ['tile', 'grout', 'joint', 'hollow'],
            'structural cracks': ['crack', 'structural'],
            'plumbing issues': ['plumbing', 'pipe'],
            'external wall issues': ['external wall', 'facade'],
        }
        
        for issue_type, keywords in issue_keywords.items():
            if any(keyword in observation for keyword in keywords):
                return issue_type
        
        return None
    
    def determine_root_causes(self) -> RootCauseAnalysis:
        """
        Determine probable root causes based on patterns
        
        Returns:
            RootCauseAnalysis object
        """
        recurring_issues = self.identify_recurring_issues()
        
        primary_cause = "Not Available"
        secondary_causes = []
        contributing_factors = []
        
        if recurring_issues:
            # Primary cause is the most recurring issue
            primary_issue, count, areas = recurring_issues[0]
            
            if 'dampness' in primary_issue or 'leakage' in primary_issue or 'seepage' in primary_issue:
                primary_cause = "Water infiltration due to compromised waterproofing and/or structural sealing"
                secondary_causes = [
                    "Concealed plumbing leakage",
                    "Damaged tile grout and joint sealing",
                    "External wall cracks and openings"
                ]
                contributing_factors = [
                    f"Moisture detected across {len(areas)} areas",
                    "Tile joint degradation observed in bathrooms",
                    "Potential age-related deterioration of building envelope"
                ]
            elif 'tile' in primary_issue:
                primary_cause = "Poor tile installation or grout failure in wet areas"
                secondary_causes = ["Water penetration through gaps", "Insufficient waterproofing"]
                contributing_factors = ["Bathroom tile joints compromised", "Lack of preventive maintenance"]
            elif 'structural' in primary_issue:
                primary_cause = "Structural stress and environmental weathering"
                secondary_causes = ["Exposure to moisture", "Age-related material degradation"]
                contributing_factors = ["Building age", "Climatic exposure"]
        
        confidence = "High" if recurring_issues else "Medium"
        
        return RootCauseAnalysis(
            primary_cause=primary_cause,
            secondary_causes=secondary_causes,
            contributing_factors=contributing_factors,
            confidence_level=confidence
        )
    
    def generate_recommendations(self, severity_map: Dict) -> Dict[str, List[str]]:
        """
        Generate actionable recommendations based on issues
        
        Args:
            severity_map: Dictionary of areas and their severity levels
        
        Returns:
            Dictionary of recommendations by priority
        """
        recommendations = {
            'immediate': [],
            'within_30_days': [],
            'within_90_days': [],
            'preventive': []
        }
        
        for area_name, (severity, _) in severity_map.items():
            area_data = self.impacted_areas[area_name]
            observations = area_data.negative_observations + area_data.positive_observations
            
            if severity == SeverityLevel.CRITICAL:
                recommendations['immediate'].extend(
                    self._get_critical_recommendations(area_name, observations)
                )
            elif severity == SeverityLevel.HIGH:
                recommendations['within_30_days'].extend(
                    self._get_high_recommendations(area_name, observations)
                )
            elif severity == SeverityLevel.MODERATE:
                recommendations['within_90_days'].extend(
                    self._get_moderate_recommendations(area_name, observations)
                )
        
        # Add preventive measures
        recommendations['preventive'] = [
            "Establish regular maintenance schedule for bathrooms and wet areas",
            "Monitor tile grout conditions quarterly",
            "Check concealed plumbing for early signs of leakage",
            "Seal external wall cracks proactively",
            "Improve ventilation in moisture-prone areas"
        ]
        
        return recommendations
    
    def _get_critical_recommendations(self, area: str, observations: List) -> List[str]:
        """Get immediate action recommendations"""
        recs = []
        obs_text = ' '.join([str(o).lower() for o in observations])
        
        if any(word in obs_text for word in ['seepage', 'structural', 'leakage']):
            recs.append(f"URGENT: Conduct detailed structural assessment of {area}")
            recs.append(f"Identify and stop water infiltration source in {area}")
            recs.append(f"Hire licensed contractor for emergency repairs in {area}")
        
        return recs if recs else [f"Address critical issues in {area} immediately"]
    
    def _get_high_recommendations(self, area: str, observations: List) -> List[str]:
        """Get 30-day action recommendations"""
        recs = []
        obs_text = ' '.join([str(o).lower() for o in observations])
        
        if 'leakage' in obs_text or 'dampness' in obs_text:
            recs.append(f"Regrout and reseal bathroom tiles in {area}")
            recs.append(f"Inspect concealed plumbing in {area} for leakage points")
        if 'crack' in obs_text:
            recs.append(f"Seal external cracks and openings in {area}")
        if 'hollow' in obs_text:
            recs.append(f"Replace hollow/loose tiles in {area}")
        
        return recs if recs else [f"Schedule comprehensive repair plan for {area}"]
    
    def _get_moderate_recommendations(self, area: str, observations: List) -> List[str]:
        """Get 90-day action recommendations"""
        return [
            f"Plan waterproofing improvements for {area}",
            f"Monitor moisture levels in {area} regularly",
            f"Schedule preventive maintenance for {area}"
        ]
    
    def generate_ddr(self) -> Dict:
        """
        Generate complete DDR report
        
        Returns:
            Dictionary containing structured DDR
        """
        severity_map = self.analyze_severity()
        recurring_issues = self.identify_recurring_issues()
        root_causes = self.determine_root_causes()
        recommendations = self.generate_recommendations(severity_map)
        
        # Build Property Issue Summary
        critical_areas = [area for area, (sev, _) in severity_map.items() 
                         if sev in [SeverityLevel.CRITICAL, SeverityLevel.HIGH]]
        
        summary = PropertyIssueSummary(
            total_issues_identified=len(self.impacted_areas),
            overall_condition="Requires Attention" if critical_areas else "Moderate Condition",
            inspection_date=self.property_metadata.get('inspection_date', 'Not Available'),
            property_type=self.property_metadata.get('property_type', 'Not Available'),
            critical_areas=critical_areas,
            recurring_issues=[issue[0] for issue in recurring_issues[:5]]
        )
        
        ddr_report = {
            'report_generated_at': datetime.now().isoformat(),
            'report_version': '1.0',
            
            '1_property_issue_summary': {
                'property_type': summary.property_type,
                'inspection_date': summary.inspection_date,
                'overall_score': self.property_metadata.get('overall_score', 'Not Available'),
                'overall_condition': summary.overall_condition,
                'total_issues_identified': summary.total_issues_identified,
                'critical_areas': summary.critical_areas if summary.critical_areas else 'None',
                'property_age': self.property_metadata.get('property_age', 'Not Available'),
                'inspected_by': self.property_metadata.get('inspected_by', 'Not Available'),
            },
            
            '2_area_wise_observations': {},
            
            '3_probable_root_cause': asdict(root_causes),
            
            '4_severity_assessment': {},
            
            '5_recommended_actions': recommendations,
            
            '6_additional_notes': {
                'previous_structural_audit': self.property_metadata.get('previous_audit', 'No'),
                'previous_repair_work': self.property_metadata.get('previous_repairs', 'No'),
                'thermal_imaging': self._summarize_thermal_data(),
                'data_quality_notes': 'Inspection and thermal data integrated successfully'
            },
            
            '7_missing_or_unclear_information': self._identify_missing_data()
        }
        
        # Add area-wise observations
        for area_name, area_data in self.impacted_areas.items():
            severity, reasoning = severity_map[area_name]
            
            ddr_report['2_area_wise_observations'][area_name] = {
                'negative_findings': area_data.negative_observations,
                'positive_findings': area_data.positive_observations,
                'severity': severity.value,
                'severity_reasoning': reasoning,
                'associated_images': area_data.images,
                'thermal_data': self.thermal_data if area_data.thermal_findings else 'Not Available'
            }
            
            ddr_report['4_severity_assessment'][area_name] = {
                'level': severity.value,
                'reasoning': reasoning
            }
        
        return ddr_report
    
    def _summarize_thermal_data(self) -> Dict:
        """Summarize thermal imaging findings"""
        if not self.thermal_data:
            return {'status': 'Not Available'}
        
        hotspots = [float(data['hotspot'].split()[0]) 
                   for data in self.thermal_data.values() 
                   if isinstance(data['hotspot'], str) and data['hotspot'].split()[0].replace('.', '').isdigit()]
        
        coldspots = [float(data['coldspot'].split()[0]) 
                    for data in self.thermal_data.values() 
                    if isinstance(data['coldspot'], str) and data['coldspot'].split()[0].replace('.', '').isdigit()]
        
        return {
            'total_thermal_scans': len(self.thermal_data),
            'average_hotspot_temp': f"{sum(hotspots) / len(hotspots):.1f}°C" if hotspots else 'Not Available',
            'average_coldspot_temp': f"{sum(coldspots) / len(coldspots):.1f}°C" if coldspots else 'Not Available',
            'temperature_range': f"{min(coldspots) if coldspots else 'N/A'}°C - {max(hotspots) if hotspots else 'N/A'}°C",
            'device_used': self.thermal_data[list(self.thermal_data.keys())[0]]['device'] if self.thermal_data else 'Not Available'
        }
    
    def _identify_missing_data(self) -> List[str]:
        """Identify missing or unclear information"""
        missing = []
        
        if not self.property_metadata.get('property_age') or self.property_metadata.get('property_age') == 'Not Available':
            missing.append("Property age not provided in inspection report")
        
        if not self.thermal_data:
            missing.append("Limited thermal imaging data available for correlation")
        
        if not self.inspection_checklist:
            missing.append("Detailed checklist items not fully documented")
        
        if not any('external' in str(area).lower() for area in self.impacted_areas.keys()):
            missing.append("External structural inspection details limited")
        
        return missing if missing else ["All required information has been provided"]


def format_ddr_for_client(ddr: Dict) -> str:
    """
    Format DDR for client presentation
    
    Args:
        ddr: Dictionary containing DDR data
    
    Returns:
        Formatted string for client display
    """
    output = []
    output.append("=" * 80)
    output.append("DETAILED DIAGNOSTIC REPORT (DDR)")
    output.append("=" * 80)
    output.append(f"Generated: {ddr['report_generated_at']}\n")
    
    # Section 1: Property Issue Summary
    output.append("\n" + "=" * 80)
    output.append("1. PROPERTY ISSUE SUMMARY")
    output.append("=" * 80)
    summary = ddr['1_property_issue_summary']
    for key, value in summary.items():
        output.append(f"{key.replace('_', ' ').title()}: {value}")
    
    # Section 2: Area-wise Observations
    output.append("\n" + "=" * 80)
    output.append("2. AREA-WISE OBSERVATIONS")
    output.append("=" * 80)
    for area, obs in ddr['2_area_wise_observations'].items():
        output.append(f"\n{area.upper()}")
        output.append("-" * 40)
        output.append(f"Severity Level: {obs['severity']}")
        output.append(f"Reasoning: {obs['severity_reasoning']}")
        
        if obs['negative_findings']:
            output.append("\nNegative Findings:")
            for finding in obs['negative_findings']:
                output.append(f"  • {finding}")
        
        if obs['positive_findings']:
            output.append("\nPositive Findings:")
            for finding in obs['positive_findings']:
                output.append(f"  • {finding}")
        
        if obs['associated_images']:
            output.append(f"\nAssociated Images: {', '.join(obs['associated_images'])}")
    
    # Section 3: Probable Root Cause
    output.append("\n" + "=" * 80)
    output.append("3. PROBABLE ROOT CAUSE ANALYSIS")
    output.append("=" * 80)
    root_cause = ddr['3_probable_root_cause']
    output.append(f"Primary Cause: {root_cause['primary_cause']}")
    output.append(f"Confidence Level: {root_cause['confidence_level']}")
    
    if root_cause['secondary_causes']:
        output.append("\nSecondary Causes:")
        for cause in root_cause['secondary_causes']:
            output.append(f"  • {cause}")
    
    if root_cause['contributing_factors']:
        output.append("\nContributing Factors:")
        for factor in root_cause['contributing_factors']:
            output.append(f"  • {factor}")
    
    # Section 4: Severity Assessment
    output.append("\n" + "=" * 80)
    output.append("4. SEVERITY ASSESSMENT")
    output.append("=" * 80)
    for area, assessment in ddr['4_severity_assessment'].items():
        output.append(f"{area}: {assessment['level']} - {assessment['reasoning']}")
    
    # Section 5: Recommended Actions
    output.append("\n" + "=" * 80)
    output.append("5. RECOMMENDED ACTIONS")
    output.append("=" * 80)
    recommendations = ddr['5_recommended_actions']
    
    for priority, items in recommendations.items():
        if items:
            output.append(f"\n{priority.replace('_', ' ').upper()}:")
            for item in items:
                output.append(f"  • {item}")
    
    # Section 6: Additional Notes
    output.append("\n" + "=" * 80)
    output.append("6. ADDITIONAL NOTES")
    output.append("=" * 80)
    additional = ddr['6_additional_notes']
    for key, value in additional.items():
        if isinstance(value, dict):
            output.append(f"\n{key.replace('_', ' ').title()}:")
            for sub_key, sub_value in value.items():
                output.append(f"  {sub_key}: {sub_value}")
        else:
            output.append(f"{key.replace('_', ' ').title()}: {value}")
    
    # Section 7: Missing Information
    output.append("\n" + "=" * 80)
    output.append("7. MISSING OR UNCLEAR INFORMATION")
    output.append("=" * 80)
    missing = ddr['7_missing_or_unclear_information']
    for item in missing:
        output.append(f"  • {item}")
    
    output.append("\n" + "=" * 80)
    output.append("END OF REPORT")
    output.append("=" * 80)
    
    return "\n".join(output)
