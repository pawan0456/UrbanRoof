"""
Main DDR Generator Application
Orchestrates the complete workflow from document extraction to report generation
"""

import json
from pathlib import Path
from typing import Dict, List, Tuple
import sys

from ddr_generator import DDRGenerator, format_ddr_for_client
from data_extractor import DataProcessor


class DDRApplication:
    """Main application class for DDR generation"""
    
    def __init__(self):
        self.data_processor = DataProcessor()
        self.ddr_generator = None
        self.inspection_data = None
        self.thermal_data = None
        self.ddr_output = None
    
    def load_document_texts(self, inspection_path: str, thermal_path: str) -> Tuple[str, str]:
        """
        Load text from PDF documents
        
        Args:
            inspection_path: Path to inspection report PDF
            thermal_path: Path to thermal report PDF
        
        Returns:
            Tuple of (inspection_text, thermal_text)
        """
        import pdfplumber
        
        print(f"Loading inspection report from: {inspection_path}")
        inspection_text = ""
        with pdfplumber.open(inspection_path) as pdf:
            for page in pdf.pages:
                inspection_text += page.extract_text() + "\n"
        
        print(f"Loading thermal report from: {thermal_path}")
        thermal_text = ""
        with pdfplumber.open(thermal_path) as pdf:
            for page in pdf.pages:
                thermal_text += page.extract_text() + "\n"
        
        return inspection_text, thermal_text
    
    def process_documents(self, inspection_text: str, thermal_text: str) -> bool:
        """
        Process both documents and extract data
        
        Args:
            inspection_text: Raw inspection report text
            thermal_text: Raw thermal report text
        
        Returns:
            True if processing successful, False otherwise
        """
        print("\n" + "="*80)
        print("PROCESSING DOCUMENTS")
        print("="*80)
        
        try:
            # Extract data from documents
            self.inspection_data, self.thermal_data = self.data_processor.process_documents(
                inspection_text, thermal_text
            )
            
            print(f"✓ Inspection data extracted successfully")
            print(f"  - Property Type: {self.inspection_data.get('property_type', 'N/A')}")
            print(f"  - Inspection Date: {self.inspection_data.get('inspection_date', 'N/A')}")
            print(f"  - Overall Score: {self.inspection_data.get('score', 'N/A')}")
            print(f"  - Impacted Areas: {len(self.inspection_data.get('impacted_areas', {}))}")
            
            print(f"\n✓ Thermal data extracted successfully")
            print(f"  - Thermal Readings: {len(self.thermal_data)}")
            
            # Validate extracted data
            validation = self.data_processor.validate_extracted_data(
                self.inspection_data, self.thermal_data
            )
            
            print(f"\n✓ Data validation complete")
            for field, status in validation['inspection_completeness'].items():
                print(f"  - {field}: {status}")
            
            if validation['warnings']:
                print(f"\n⚠ Warnings:")
                for warning in validation['warnings']:
                    print(f"  - {warning}")
            
            return True
        
        except Exception as e:
            print(f"✗ Error processing documents: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def generate_ddr(self) -> bool:
        """
        Generate the DDR from processed data
        
        Returns:
            True if generation successful, False otherwise
        """
        if not self.inspection_data or not self.thermal_data:
            print("✗ Error: No processed data available. Process documents first.")
            return False
        
        print("\n" + "="*80)
        print("GENERATING DDR REPORT")
        print("="*80)
        
        try:
            # Initialize DDR generator
            self.ddr_generator = DDRGenerator()
            
            # Add inspection data
            self.ddr_generator.add_inspection_data(self.inspection_data)
            print("✓ Inspection data loaded into generator")
            
            # Add thermal data
            self.ddr_generator.add_thermal_data(self.thermal_data)
            print("✓ Thermal data loaded into generator")
            
            # Add impacted areas
            self.ddr_generator.add_impacted_areas(self.inspection_data.get('impacted_areas', {}))
            print("✓ Impacted areas loaded into generator")
            
            # Generate DDR
            self.ddr_output = self.ddr_generator.generate_ddr()
            print("✓ DDR generated successfully")
            
            # Print analysis summary
            print(f"\n✓ Analysis Summary:")
            recurring = self.ddr_generator.identify_recurring_issues()
            print(f"  - Recurring Issues: {len(recurring)}")
            for issue, count, areas in recurring[:3]:
                print(f"    • {issue} (Found in {count} areas)")
            
            root_cause = self.ddr_generator.determine_root_causes()
            print(f"  - Primary Root Cause: {root_cause.primary_cause[:60]}...")
            
            return True
        
        except Exception as e:
            print(f"✗ Error generating DDR: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def save_ddr_json(self, output_path: str = "/mnt/user-data/outputs/ddr_report.json") -> bool:
        """
        Save DDR as JSON
        
        Args:
            output_path: Path to save JSON report
        
        Returns:
            True if successful
        """
        if not self.ddr_output:
            print("✗ Error: No DDR output available")
            return False
        
        try:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(self.ddr_output, f, indent=2, ensure_ascii=False)
            
            print(f"✓ DDR saved to JSON: {output_path}")
            return True
        
        except Exception as e:
            print(f"✗ Error saving JSON: {str(e)}")
            return False
    
    def save_ddr_text(self, output_path: str = "/mnt/user-data/outputs/ddr_report.txt") -> bool:
        """
        Save DDR as formatted text
        
        Args:
            output_path: Path to save text report
        
        Returns:
            True if successful
        """
        if not self.ddr_output:
            print("✗ Error: No DDR output available")
            return False
        
        try:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            formatted_text = format_ddr_for_client(self.ddr_output)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(formatted_text)
            
            print(f"✓ DDR saved to TEXT: {output_path}")
            return True
        
        except Exception as e:
            print(f"✗ Error saving TEXT: {str(e)}")
            return False
    
    def generate_html_report(self, output_path: str = "/mnt/user-data/outputs/ddr_report.html") -> bool:
        """
        Generate professional HTML report
        
        Args:
            output_path: Path to save HTML report
        
        Returns:
            True if successful
        """
        if not self.ddr_output:
            print("✗ Error: No DDR output available")
            return False
        
        try:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            
            html_content = self._generate_html(self.ddr_output)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print(f"✓ DDR saved to HTML: {output_path}")
            return True
        
        except Exception as e:
            print(f"✗ Error saving HTML: {str(e)}")
            return False
    
    def _generate_html(self, ddr: Dict) -> str:
        """Generate HTML representation of DDR"""
        html_parts = []
        
        html_parts.append("""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Detailed Diagnostic Report</title>
            <style>
                * {
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }
                
                body {
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    background-color: #f5f5f5;
                    color: #333;
                    line-height: 1.6;
                }
                
                .container {
                    max-width: 1000px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: white;
                    box-shadow: 0 0 10px rgba(0,0,0,0.1);
                }
                
                header {
                    border-bottom: 4px solid #2c3e50;
                    padding-bottom: 20px;
                    margin-bottom: 30px;
                    text-align: center;
                }
                
                h1 {
                    color: #2c3e50;
                    font-size: 2.5em;
                    margin-bottom: 10px;
                }
                
                .report-meta {
                    color: #7f8c8d;
                    font-size: 0.9em;
                }
                
                section {
                    margin-bottom: 40px;
                    padding-bottom: 20px;
                    border-bottom: 1px solid #ecf0f1;
                }
                
                section:last-child {
                    border-bottom: none;
                }
                
                h2 {
                    color: #2c3e50;
                    font-size: 1.8em;
                    margin-bottom: 20px;
                    padding-bottom: 10px;
                    border-bottom: 2px solid #3498db;
                }
                
                h3 {
                    color: #34495e;
                    font-size: 1.3em;
                    margin-top: 20px;
                    margin-bottom: 10px;
                }
                
                .summary-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                    gap: 15px;
                    margin-bottom: 20px;
                }
                
                .summary-item {
                    background-color: #ecf0f1;
                    padding: 15px;
                    border-radius: 5px;
                    border-left: 4px solid #3498db;
                }
                
                .summary-item label {
                    font-weight: bold;
                    color: #2c3e50;
                    display: block;
                    margin-bottom: 5px;
                }
                
                .summary-item value {
                    color: #555;
                    display: block;
                }
                
                .area-observation {
                    background-color: #f8f9fa;
                    padding: 15px;
                    margin-bottom: 15px;
                    border-radius: 5px;
                    border-left: 4px solid #e74c3c;
                }
                
                .area-title {
                    font-weight: bold;
                    color: #2c3e50;
                    margin-bottom: 10px;
                    font-size: 1.1em;
                }
                
                .severity-critical {
                    background-color: #fadbd8;
                    color: #c0392b;
                    padding: 5px 10px;
                    border-radius: 3px;
                    display: inline-block;
                    font-weight: bold;
                    margin-bottom: 10px;
                }
                
                .severity-high {
                    background-color: #f9e79f;
                    color: #d68910;
                    padding: 5px 10px;
                    border-radius: 3px;
                    display: inline-block;
                    font-weight: bold;
                    margin-bottom: 10px;
                }
                
                .severity-moderate {
                    background-color: #d5f4e6;
                    color: #0e6251;
                    padding: 5px 10px;
                    border-radius: 3px;
                    display: inline-block;
                    font-weight: bold;
                    margin-bottom: 10px;
                }
                
                .severity-low {
                    background-color: #d5f4e6;
                    color: #0e6251;
                    padding: 5px 10px;
                    border-radius: 3px;
                    display: inline-block;
                    font-weight: bold;
                    margin-bottom: 10px;
                }
                
                .finding-list {
                    margin-left: 20px;
                    margin-bottom: 15px;
                }
                
                .finding-list li {
                    margin-bottom: 8px;
                    color: #555;
                }
                
                .root-cause-box {
                    background-color: #eaf2f8;
                    padding: 15px;
                    border-radius: 5px;
                    border-left: 4px solid #2980b9;
                    margin-bottom: 15px;
                }
                
                .root-cause-box label {
                    font-weight: bold;
                    color: #2c3e50;
                    display: block;
                    margin-bottom: 5px;
                }
                
                .recommendation {
                    background-color: #eafaf1;
                    padding: 12px;
                    margin-bottom: 10px;
                    border-radius: 5px;
                    border-left: 4px solid #27ae60;
                    color: #555;
                }
                
                .recommendation-category {
                    font-weight: bold;
                    color: #27ae60;
                    margin-top: 15px;
                    margin-bottom: 10px;
                    font-size: 1.05em;
                }
                
                .warning-box {
                    background-color: #fff3cd;
                    border: 1px solid #ffc107;
                    color: #856404;
                    padding: 15px;
                    border-radius: 5px;
                    margin-bottom: 15px;
                }
                
                .warning-box li {
                    margin-bottom: 5px;
                }
                
                footer {
                    text-align: center;
                    color: #7f8c8d;
                    font-size: 0.9em;
                    padding-top: 20px;
                    border-top: 1px solid #ecf0f1;
                }
                
                .print-button {
                    background-color: #3498db;
                    color: white;
                    padding: 10px 20px;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 1em;
                    margin-bottom: 20px;
                }
                
                .print-button:hover {
                    background-color: #2980b9;
                }
                
                @media print {
                    body {
                        background-color: white;
                    }
                    .print-button {
                        display: none;
                    }
                }
            </style>
        </head>
        <body>
            <div class="container">
        """)
        
        # Header
        html_parts.append(f"""
            <header>
                <h1>DETAILED DIAGNOSTIC REPORT (DDR)</h1>
                <div class="report-meta">
                    <p>Generated: {ddr['report_generated_at']}</p>
                </div>
                <button class="print-button" onclick="window.print()">Print Report</button>
            </header>
        """)
        
        # Section 1: Property Issue Summary
        summary = ddr['1_property_issue_summary']
        html_parts.append("""
            <section>
                <h2>1. Property Issue Summary</h2>
                <div class="summary-grid">
        """)
        
        for key, value in summary.items():
            label = key.replace('_', ' ').title()
            html_parts.append(f"""
                <div class="summary-item">
                    <label>{label}</label>
                    <value>{value}</value>
                </div>
            """)
        
        html_parts.append("</div></section>")
        
        # Section 2: Area-wise Observations
        html_parts.append("""
            <section>
                <h2>2. Area-wise Observations</h2>
        """)
        
        for area, obs in ddr['2_area_wise_observations'].items():
            severity_class = f"severity-{obs['severity'].lower()}"
            html_parts.append(f"""
                <div class="area-observation">
                    <div class="area-title">{area.upper()}</div>
                    <div class="{severity_class}">{obs['severity']}</div>
                    <p><strong>Reasoning:</strong> {obs['severity_reasoning']}</p>
            """)
            
            if obs['negative_findings']:
                html_parts.append("<p><strong>Negative Findings:</strong></p><ul class='finding-list'>")
                for finding in obs['negative_findings']:
                    html_parts.append(f"<li>{finding}</li>")
                html_parts.append("</ul>")
            
            if obs['positive_findings']:
                html_parts.append("<p><strong>Positive Findings:</strong></p><ul class='finding-list'>")
                for finding in obs['positive_findings']:
                    html_parts.append(f"<li>{finding}</li>")
                html_parts.append("</ul>")
            
            if obs['associated_images']:
                html_parts.append(f"<p><strong>Associated Images:</strong> {', '.join(obs['associated_images'])}</p>")
            
            html_parts.append("</div>")
        
        html_parts.append("</section>")
        
        # Section 3: Probable Root Cause
        root_cause = ddr['3_probable_root_cause']
        html_parts.append("""
            <section>
                <h2>3. Probable Root Cause Analysis</h2>
                <div class="root-cause-box">
                    <label>Primary Cause</label>
                    <p>{}</p>
                </div>
                <div class="root-cause-box">
                    <label>Confidence Level</label>
                    <p>{}</p>
                </div>
        """.format(root_cause['primary_cause'], root_cause['confidence_level']))
        
        if root_cause['secondary_causes']:
            html_parts.append("<h3>Secondary Causes</h3><ul class='finding-list'>")
            for cause in root_cause['secondary_causes']:
                html_parts.append(f"<li>{cause}</li>")
            html_parts.append("</ul>")
        
        if root_cause['contributing_factors']:
            html_parts.append("<h3>Contributing Factors</h3><ul class='finding-list'>")
            for factor in root_cause['contributing_factors']:
                html_parts.append(f"<li>{factor}</li>")
            html_parts.append("</ul>")
        
        html_parts.append("</section>")
        
        # Section 5: Recommended Actions
        html_parts.append("""
            <section>
                <h2>5. Recommended Actions</h2>
        """)
        
        recommendations = ddr['5_recommended_actions']
        for priority, items in recommendations.items():
            if items:
                html_parts.append(f'<div class="recommendation-category">{priority.replace("_", " ").upper()}</div>')
                for item in items:
                    html_parts.append(f'<div class="recommendation">{item}</div>')
        
        html_parts.append("</section>")
        
        # Section 7: Missing Information
        if ddr['7_missing_or_unclear_information']:
            html_parts.append("""
                <section>
                    <h2>7. Missing or Unclear Information</h2>
                    <div class="warning-box">
                        <ul>
            """)
            for item in ddr['7_missing_or_unclear_information']:
                html_parts.append(f"<li>{item}</li>")
            html_parts.append("""
                        </ul>
                    </div>
                </section>
            """)
        
        # Footer
        html_parts.append("""
                <footer>
                    <p>This report was generated automatically by the DDR Generator system.</p>
                    <p>For questions or clarifications, please contact the property assessment team.</p>
                </footer>
            </div>
        </body>
        </html>
        """)
        
        return "".join(html_parts)
    
    def display_summary(self):
        """Display summary of generated DDR"""
        if not self.ddr_output:
            print("✗ No DDR output available")
            return
        
        print("\n" + "="*80)
        print("DDR GENERATION SUMMARY")
        print("="*80)
        
        summary = self.ddr_output['1_property_issue_summary']
        print(f"\n📋 Property Details:")
        print(f"   Property Type: {summary['property_type']}")
        print(f"   Inspection Date: {summary['inspection_date']}")
        print(f"   Overall Score: {summary['overall_score']}")
        print(f"   Overall Condition: {summary['overall_condition']}")
        
        print(f"\n⚠️  Critical Findings:")
        print(f"   Total Issues Identified: {summary['total_issues_identified']}")
        if summary['critical_areas']:
            print(f"   Critical Areas: {', '.join(summary['critical_areas'])}")
        else:
            print(f"   Critical Areas: None identified")
        
        if summary['recurring_issues']:
            print(f"\n🔄 Recurring Issues:")
            for issue in summary['recurring_issues']:
                print(f"   • {issue}")
        
        root_cause = self.ddr_output['3_probable_root_cause']
        print(f"\n🎯 Root Cause Analysis:")
        print(f"   Primary Cause: {root_cause['primary_cause'][:80]}...")
        print(f"   Confidence: {root_cause['confidence_level']}")
        
        print(f"\n✅ Outputs Generated:")
        print(f"   • JSON Report: /mnt/user-data/outputs/ddr_report.json")
        print(f"   • Text Report: /mnt/user-data/outputs/ddr_report.txt")
        print(f"   • HTML Report: /mnt/user-data/outputs/ddr_report.html")


def main():
    """Main execution function"""
    
    print("\n" + "="*80)
    print("DETAILED DIAGNOSTIC REPORT (DDR) GENERATOR")
    print("="*80)
    print("\nInitializing DDR generation system...\n")
    
    # Create application instance
    app = DDRApplication()
    
    try:
        # Load documents
        inspection_text, thermal_text = app.load_document_texts(
            "/mnt/user-data/uploads/Sample_Report.pdf",
            "/mnt/user-data/uploads/Thermal_Images.pdf"
        )
        
        # Process documents
        if not app.process_documents(inspection_text, thermal_text):
            print("Failed to process documents")
            sys.exit(1)
        
        # Generate DDR
        if not app.generate_ddr():
            print("Failed to generate DDR")
            sys.exit(1)
        
        # Save outputs
        print("\n" + "="*80)
        print("SAVING OUTPUT FILES")
        print("="*80 + "\n")
        
        app.save_ddr_json()
        app.save_ddr_text()
        app.generate_html_report()
        
        # Display summary
        app.display_summary()
        
        print("\n" + "="*80)
        print("DDR GENERATION COMPLETE")
        print("="*80 + "\n")
        
    except Exception as e:
        print(f"\n✗ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
