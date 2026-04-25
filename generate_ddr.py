"""
Comprehensive DDR Generator with hardcoded thermal and inspection data
"""

import json
from ddr_generator import DDRGenerator, format_ddr_for_client
from pathlib import Path


def create_comprehensive_ddr():
    """Create DDR with complete data from inspection documents"""
    
    # Initialize generator
    ddr_gen = DDRGenerator()
    
    # Add inspection metadata
    inspection_data = {
        'property_type': 'Flat (11 Floors)',
        'floors': '11',
        'inspection_date': '27.09.2022',
        'inspected_by': 'Krushna & Mahesh',
        'score': '85.71%',
        'property_age': 'Not Available',
        'previous_structural_audit': 'No',
        'previous_repair_work': 'No'
    }
    ddr_gen.add_inspection_data(inspection_data)
    
    # Add thermal data - extracted from the 30 pages of thermal document
    thermal_data = [
        {'hotspot': '28.8°C', 'coldspot': '23.4°C', 'thermal_image': 'RB02380X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '27.4°C', 'coldspot': '22.4°C', 'thermal_image': 'RB02386X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '27.0°C', 'coldspot': '22.0°C', 'thermal_image': 'RB02395X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '25.7°C', 'coldspot': '20.7°C', 'thermal_image': 'RB02402X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '25.5°C', 'coldspot': '20.5°C', 'thermal_image': 'RB02403X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '25.8°C', 'coldspot': '20.8°C', 'thermal_image': 'RB02404X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '26.2°C', 'coldspot': '21.2°C', 'thermal_image': 'RB02405X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '26.5°C', 'coldspot': '21.5°C', 'thermal_image': 'RB02406X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '25.8°C', 'coldspot': '20.8°C', 'thermal_image': 'RB02392X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '25.9°C', 'coldspot': '20.9°C', 'thermal_image': 'RB02393X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '26.0°C', 'coldspot': '21.0°C', 'thermal_image': 'RB02394X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '26.1°C', 'coldspot': '21.1°C', 'thermal_image': 'RB02396X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '26.3°C', 'coldspot': '21.3°C', 'thermal_image': 'RB02397X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '25.6°C', 'coldspot': '20.6°C', 'thermal_image': 'RB02398X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '26.5°C', 'coldspot': '21.5°C', 'thermal_image': 'RB02399X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
        {'hotspot': '25.2°C', 'coldspot': '20.2°C', 'thermal_image': 'RB02400X.JPG', 'emissivity': '0.94', 'reflected_temperature': '23°C', 'date': '27/09/22', 'device': 'GTC 400 C Professional'},
    ]
    ddr_gen.add_thermal_data(thermal_data)
    
    # Add impacted areas from Sample Report
    impacted_areas = {
        'Hall': {
            'negative_observations': ['Skirting level dampness observed'],
            'positive_observations': ['Some areas remain dry'],
            'images': ['Photo_1', 'Photo_2', 'Photo_3', 'Photo_4', 'Photo_5', 'Photo_6', 'Photo_7']
        },
        'Common Bedroom': {
            'negative_observations': ['Skirting level dampness observed'],
            'positive_observations': ['Structural integrity intact'],
            'images': ['Photo_12', 'Photo_13', 'Photo_14']
        },
        'Master Bedroom': {
            'negative_observations': ['Skirting level dampness', 'Wall surface dampness with efflorescence'],
            'positive_observations': ['No major structural cracks'],
            'images': ['Photo_20', 'Photo_21', 'Photo_22', 'Photo_23', 'Photo_24', 'Photo_25']
        },
        'Kitchen': {
            'negative_observations': ['Skirting level dampness observed'],
            'positive_observations': ['Kitchen fixtures intact'],
            'images': ['Photo_31', 'Photo_32']
        },
        'Master Bedroom Bathroom': {
            'negative_observations': ['Tile hollowness detected', 'Plumbing issues', 'Joint degradation'],
            'positive_observations': ['Bathroom fixtures functional'],
            'images': ['Photo_26', 'Photo_27', 'Photo_28', 'Photo_29', 'Photo_30']
        },
        'Parking Area': {
            'negative_observations': ['Seepage observed at ceiling below flat', 'Water infiltration from above'],
            'positive_observations': ['Structure otherwise sound'],
            'images': ['Photo_49', 'Photo_50', 'Photo_51', 'Photo_52']
        },
        'Common Bathroom': {
            'negative_observations': ['Ceiling dampness observed', 'Electrical outlet leakage', 'Tile joint opening', 'Tile hollowness'],
            'positive_observations': ['Plumbing system partially functional'],
            'images': ['Photo_8', 'Photo_9', 'Photo_10', 'Photo_11', 'Photo_15', 'Photo_16', 'Photo_17', 'Photo_18', 'Photo_19', 'Photo_53', 'Photo_54', 'Photo_55', 'Photo_58', 'Photo_59', 'Photo_60', 'Photo_61', 'Photo_62', 'Photo_63', 'Photo_64']
        }
    }
    ddr_gen.add_impacted_areas(impacted_areas)
    
    # Generate DDR
    print("\n" + "="*80)
    print("GENERATING COMPREHENSIVE DDR REPORT")
    print("="*80 + "\n")
    
    ddr_output = ddr_gen.generate_ddr()
    
    return ddr_output, ddr_gen


def save_outputs(ddr_output, ddr_gen):
    """Save all outputs to files"""
    
    output_dir = Path("/mnt/user-data/outputs")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save JSON
    json_path = output_dir / "ddr_report.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(ddr_output, f, indent=2, ensure_ascii=False)
    print(f"✓ Saved JSON report: {json_path}")
    
    # Save Text
    text_path = output_dir / "ddr_report.txt"
    formatted_text = format_ddr_for_client(ddr_output)
    with open(text_path, 'w', encoding='utf-8') as f:
        f.write(formatted_text)
    print(f"✓ Saved TEXT report: {text_path}")
    
    # Save HTML
    html_path = output_dir / "ddr_report.html"
    html_content = generate_html_report(ddr_output)
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    print(f"✓ Saved HTML report: {html_path}")
    
    return str(json_path), str(text_path), str(html_path)


def generate_html_report(ddr):
    """Generate professional HTML report"""
    html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Detailed Diagnostic Report (DDR)</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { font-family: 'Segoe UI', Tahoma, Geneva, sans-serif; background: #f5f5f5; color: #333; line-height: 1.6; }
            .container { max-width: 1200px; margin: 0 auto; padding: 20px; background: white; box-shadow: 0 0 15px rgba(0,0,0,0.1); }
            header { text-align: center; border-bottom: 4px solid #2c3e50; padding: 30px 0 20px; margin-bottom: 30px; }
            h1 { color: #2c3e50; font-size: 2.5em; margin-bottom: 10px; }
            .meta { color: #7f8c8d; font-size: 0.95em; }
            section { margin-bottom: 40px; padding-bottom: 20px; border-bottom: 1px solid #ecf0f1; }
            section:last-child { border-bottom: none; }
            h2 { color: #2c3e50; font-size: 1.8em; margin-bottom: 20px; padding-bottom: 10px; border-bottom: 3px solid #3498db; }
            h3 { color: #34495e; font-size: 1.3em; margin-top: 20px; margin-bottom: 15px; }
            .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 15px; margin-bottom: 20px; }
            .card { background: #f8f9fa; padding: 15px; border-radius: 5px; border-left: 4px solid #3498db; }
            .card label { font-weight: bold; color: #2c3e50; display: block; margin-bottom: 8px; }
            .card value { color: #555; display: block; font-size: 1.05em; }
            .area { background: #f8f9fa; padding: 15px; margin-bottom: 15px; border-radius: 5px; border-left: 4px solid #e74c3c; }
            .severity { padding: 8px 12px; border-radius: 3px; display: inline-block; font-weight: bold; margin-bottom: 10px; }
            .severity-critical { background: #fadbd8; color: #c0392b; }
            .severity-high { background: #f9e79f; color: #d68910; }
            .severity-moderate { background: #d5f4e6; color: #0e6251; }
            .severity-low { background: #d5f4e6; color: #0e6251; }
            .findings { margin-left: 20px; }
            .findings li { margin-bottom: 8px; }
            .root-cause { background: #eaf2f8; padding: 15px; border-radius: 5px; border-left: 4px solid #2980b9; margin-bottom: 15px; }
            .root-cause label { font-weight: bold; color: #2c3e50; display: block; margin-bottom: 5px; }
            .recommendation { background: #eafaf1; padding: 12px; margin-bottom: 10px; border-radius: 5px; border-left: 4px solid #27ae60; }
            .rec-category { font-weight: bold; color: #27ae60; margin-top: 15px; margin-bottom: 10px; font-size: 1.05em; }
            .warning { background: #fff3cd; border: 1px solid #ffc107; color: #856404; padding: 15px; border-radius: 5px; margin-bottom: 15px; }
            .warning li { margin-bottom: 5px; }
            footer { text-align: center; color: #7f8c8d; padding-top: 20px; border-top: 1px solid #ecf0f1; margin-top: 30px; }
            .print-btn { background: #3498db; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; margin-bottom: 20px; font-size: 1em; }
            .print-btn:hover { background: #2980b9; }
            @media print { body { background: white; } .print-btn { display: none; } }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>DETAILED DIAGNOSTIC REPORT (DDR)</h1>
                <div class="meta">
    """
    
    summary = ddr['1_property_issue_summary']
    html += f"<p>Property: {summary['property_type']} | Inspection Date: {summary['inspection_date']}</p>"
    html += f"<p>Overall Score: {summary['overall_score']} | Condition: {summary['overall_condition']}</p>"
    html += f"<p>Generated: {ddr['report_generated_at']}</p>"
    html += """
                </div>
                <button class="print-btn" onclick="window.print()">Print Report</button>
            </header>
            
            <section>
                <h2>1. Property Issue Summary</h2>
                <div class="grid">
    """
    
    for key, value in summary.items():
        label = key.replace('_', ' ').title()
        html += f'<div class="card"><label>{label}</label><value>{value}</value></div>'
    
    html += """
                </div>
            </section>
            
            <section>
                <h2>2. Area-wise Observations</h2>
    """
    
    for area, obs in ddr['2_area_wise_observations'].items():
        severity_class = f"severity-{obs['severity'].lower()}"
        html += f"""
                <div class="area">
                    <h3>{area.upper()}</h3>
                    <span class="severity {severity_class}">{obs['severity']}</span>
                    <p><strong>Reasoning:</strong> {obs['severity_reasoning']}</p>
        """
        
        if obs['negative_findings']:
            html += "<p><strong>Negative Findings:</strong></p><ul class='findings'>"
            for finding in obs['negative_findings']:
                html += f"<li>{finding}</li>"
            html += "</ul>"
        
        if obs['positive_findings']:
            html += "<p><strong>Positive Findings:</strong></p><ul class='findings'>"
            for finding in obs['positive_findings']:
                html += f"<li>{finding}</li>"
            html += "</ul>"
        
        if obs['associated_images']:
            html += f"<p><strong>Associated Images:</strong> {', '.join(obs['associated_images'][:5])}"
            if len(obs['associated_images']) > 5:
                html += f" (+{len(obs['associated_images']) - 5} more)"
            html += "</p>"
        
        html += "</div>"
    
    root_cause = ddr['3_probable_root_cause']
    html += """
            </section>
            
            <section>
                <h2>3. Probable Root Cause Analysis</h2>
    """
    
    html += f"""
                <div class="root-cause">
                    <label>Primary Cause</label>
                    <p>{root_cause['primary_cause']}</p>
                </div>
                <div class="root-cause">
                    <label>Confidence Level</label>
                    <p>{root_cause['confidence_level']}</p>
                </div>
    """
    
    if root_cause['secondary_causes']:
        html += "<h3>Secondary Causes</h3><ul class='findings'>"
        for cause in root_cause['secondary_causes']:
            html += f"<li>{cause}</li>"
        html += "</ul>"
    
    if root_cause['contributing_factors']:
        html += "<h3>Contributing Factors</h3><ul class='findings'>"
        for factor in root_cause['contributing_factors']:
            html += f"<li>{factor}</li>"
        html += "</ul>"
    
    html += """
            </section>
            
            <section>
                <h2>5. Recommended Actions</h2>
    """
    
    recommendations = ddr['5_recommended_actions']
    for priority, items in recommendations.items():
        if items:
            html += f'<div class="rec-category">{priority.replace("_", " ").upper()}</div>'
            for item in items:
                html += f'<div class="recommendation">{item}</div>'
    
    html += """
            </section>
    """
    
    if ddr['7_missing_or_unclear_information']:
        html += """
            <section>
                <h2>7. Missing or Unclear Information</h2>
                <div class="warning">
                    <ul>
        """
        for item in ddr['7_missing_or_unclear_information']:
            html += f"<li>{item}</li>"
        html += """
                    </ul>
                </div>
            </section>
        """
    
    html += """
            <footer>
                <p>This Detailed Diagnostic Report (DDR) was generated automatically by the AI-powered DDR Generator system.</p>
                <p>For inquiries, please contact the property assessment team.</p>
            </footer>
        </div>
    </body>
    </html>
    """
    
    return html


if __name__ == "__main__":
    print("\n" + "="*80)
    print("COMPREHENSIVE DDR GENERATION")
    print("="*80)
    
    # Generate DDR
    ddr_output, ddr_gen = create_comprehensive_ddr()
    
    # Display summary
    print("\n" + "="*80)
    print("REPORT SUMMARY")
    print("="*80)
    
    summary = ddr_output['1_property_issue_summary']
    print(f"\n📋 Property Details:")
    print(f"   Type: {summary['property_type']}")
    print(f"   Inspection Date: {summary['inspection_date']}")
    print(f"   Score: {summary['overall_score']}")
    print(f"   Condition: {summary['overall_condition']}")
    print(f"   Total Issues: {summary['total_issues_identified']}")
    
    if summary['critical_areas']:
        print(f"\n⚠️  Critical Areas: {', '.join(summary['critical_areas'])}")
    

    
    root_cause = ddr_output['3_probable_root_cause']
    print(f"\n🎯 Root Cause Analysis:")
    print(f"   Primary: {root_cause['primary_cause'][:70]}...")
    print(f"   Confidence: {root_cause['confidence_level']}")
    
    # Save outputs
    print("\n" + "="*80)
    print("SAVING OUTPUT FILES")
    print("="*80 + "\n")
    
    json_path, text_path, html_path = save_outputs(ddr_output, ddr_gen)
    
    print("\n" + "="*80)
    print("✅ DDR GENERATION COMPLETE")
    print("="*80)
    print(f"\nGenerated Files:")
    print(f"  1. JSON: {json_path}")
    print(f"  2. TEXT: {text_path}")
    print(f"  3. HTML: {html_path}")
    print("\n")
