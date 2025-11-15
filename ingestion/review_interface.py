"""
Review Interface: HTML form generator for human review of extracted data
"""

import json
import os
import webbrowser
import tempfile
from typing import Dict, Any, Optional
from pathlib import Path


def generate_html_form(form_data: Dict[str, Any], output_path: Optional[str] = None) -> str:
    """
    Generate an HTML form file from form data structure
    
    Args:
        form_data: Form data with fields array
        output_path: Optional path to save HTML file (default: temp file)
        
    Returns:
        Path to generated HTML file
    """
    fields = form_data.get("fields", [])
    
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Review Extracted Information</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 12px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 28px;
            margin-bottom: 10px;
        }
        
        .header p {
            opacity: 0.9;
            font-size: 14px;
        }
        
        .form-content {
            padding: 30px;
        }
        
        .section {
            margin-bottom: 30px;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            overflow: hidden;
        }
        
        .section-header {
            background: #f5f5f5;
            padding: 15px 20px;
            font-weight: 600;
            font-size: 18px;
            color: #333;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
            user-select: none;
        }
        
        .section-header:hover {
            background: #eeeeee;
        }
        
        .section-content {
            padding: 20px;
            display: none;
        }
        
        .section-content.active {
            display: block;
        }
        
        .field-group {
            margin-bottom: 20px;
        }
        
        .field-group label {
            display: block;
            margin-bottom: 8px;
            font-weight: 500;
            color: #333;
            font-size: 14px;
        }
        
        .field-group input[type="text"],
        .field-group input[type="email"],
        .field-group input[type="date"],
        .field-group select,
        .field-group textarea {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 6px;
            font-size: 14px;
            font-family: inherit;
            transition: border-color 0.3s;
        }
        
        .field-group input:focus,
        .field-group select:focus,
        .field-group textarea:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .field-group textarea {
            min-height: 80px;
            resize: vertical;
        }
        
        .field-group input[type="range"] {
            width: 100%;
            margin: 10px 0;
        }
        
        .range-value {
            display: inline-block;
            margin-left: 10px;
            font-weight: 600;
            color: #667eea;
        }
        
        .required {
            color: #e74c3c;
        }
        
        .actions {
            padding: 20px 30px;
            background: #f9f9f9;
            border-top: 1px solid #e0e0e0;
            display: flex;
            gap: 10px;
            justify-content: flex-end;
        }
        
        .btn {
            padding: 12px 24px;
            border: none;
            border-radius: 6px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        }
        
        .btn-secondary {
            background: #6c757d;
            color: white;
        }
        
        .btn-secondary:hover {
            background: #5a6268;
        }
        
        .empty-state {
            text-align: center;
            padding: 40px;
            color: #666;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Review Extracted Information</h1>
            <p>Please review and edit the extracted information below</p>
        </div>
        <div class="form-content">
"""
    
    # Group fields by section
    sections = {}
    standalone_fields = []
    
    for field in fields:
        if field.get("type") == "section":
            section_id = field.get("id")
            sections[section_id] = {
                "label": field.get("label", ""),
                "collapsible": field.get("collapsible", True),
                "fields": []
            }
        else:
            section = field.get("section")
            if section and section in sections:
                sections[section]["fields"].append(field)
            else:
                standalone_fields.append(field)
    
    # Generate HTML for sections
    for section_id, section_data in sections.items():
        if not section_data["fields"]:
            continue
            
        html_content += f"""
            <div class="section">
                <div class="section-header" onclick="toggleSection('{section_id}')">
                    <span>{section_data["label"]}</span>
                    <span id="{section_id}_arrow">▼</span>
                </div>
                <div class="section-content" id="{section_id}_content">
"""
        
        for field in section_data["fields"]:
            html_content += generate_field_html(field)
        
        html_content += """
                </div>
            </div>
"""
    
    # Generate HTML for standalone fields
    for field in standalone_fields:
        html_content += f'<div class="field-group">{generate_field_html(field)}</div>'
    
    if not fields:
        html_content += """
            <div class="empty-state">
                <p>No information was extracted from the image.</p>
            </div>
"""
    
    # Add JavaScript and closing tags
    html_content += """
        </div>
        <div class="actions">
            <button class="btn btn-secondary" onclick="window.close()">Cancel</button>
            <button class="btn btn-primary" onclick="saveFormData()">Save & Continue</button>
        </div>
    </div>
    
    <script>
        // Toggle section visibility
        function toggleSection(sectionId) {
            const content = document.getElementById(sectionId + '_content');
            const arrow = document.getElementById(sectionId + '_arrow');
            content.classList.toggle('active');
            arrow.textContent = content.classList.contains('active') ? '▼' : '▶';
        }
        
        // Initialize: open first section
        document.addEventListener('DOMContentLoaded', function() {
            const firstSection = document.querySelector('.section');
            if (firstSection) {
                const sectionId = firstSection.querySelector('.section-header').getAttribute('onclick').match(/'([^']+)'/)[1];
                toggleSection(sectionId);
            }
            
            // Update range value display
            document.querySelectorAll('input[type="range"]').forEach(range => {
                const valueDisplay = range.parentElement.querySelector('.range-value');
                if (valueDisplay) {
                    range.addEventListener('input', function() {
                        valueDisplay.textContent = this.value;
                    });
                    valueDisplay.textContent = range.value;
                }
            });
        });
        
        // Save form data
        function saveFormData() {
            const formData = {
                fields: []
            };
            
            // Collect all field values
            document.querySelectorAll('[data-field-id]').forEach(element => {
                const fieldId = element.getAttribute('data-field-id');
                const fieldType = element.getAttribute('data-field-type');
                let value = element.value;
                
                if (fieldType === 'range') {
                    value = parseFloat(value);
                }
                
                formData.fields.push({
                    id: fieldId,
                    type: fieldType,
                    value: value
                });
            });
            
            // Store in localStorage
            localStorage.setItem('formData', JSON.stringify(formData));
            
            // Create download link
            const dataStr = JSON.stringify(formData, null, 2);
            const dataBlob = new Blob([dataStr], {type: 'application/json'});
            const url = URL.createObjectURL(dataBlob);
            const link = document.createElement('a');
            link.href = url;
            link.download = 'reviewed_data.json';
            link.click();
            
            // Show success message
            const message = document.createElement('div');
            message.style.cssText = 'position: fixed; top: 20px; right: 20px; background: #28a745; color: white; padding: 15px 20px; border-radius: 6px; box-shadow: 0 4px 12px rgba(0,0,0,0.3); z-index: 10000;';
            message.textContent = '✅ Form data saved! File downloaded. You can close this window.';
            document.body.appendChild(message);
            
            setTimeout(() => {
                message.remove();
            }, 5000);
        }
    </script>
</body>
</html>
"""
    
    # Save to file
    if output_path is None:
        temp_dir = tempfile.gettempdir()
        output_path = os.path.join(temp_dir, f"review_form_{form_data.get('form_id', 'default')}.html")
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    return output_path


def generate_field_html(field: Dict[str, Any]) -> str:
    """Generate HTML for a single form field"""
    field_id = field.get("id", "")
    field_type = field.get("type", "text")
    label = field.get("label", "")
    value = field.get("value", "")
    required = field.get("required", False)
    editable = field.get("editable", True)
    
    html = f'<div class="field-group">'
    html += f'<label for="{field_id}">{label}'
    if required:
        html += ' <span class="required">*</span>'
    html += '</label>'
    
    if field_type == "text" or field_type == "email":
        html += f'<input type="{field_type}" id="{field_id}" data-field-id="{field_id}" data-field-type="{field_type}" value="{escape_html(str(value))}" {"readonly" if not editable else ""}>'
    elif field_type == "textarea":
        html += f'<textarea id="{field_id}" data-field-id="{field_id}" data-field-type="{field_type}" {"readonly" if not editable else ""}>{escape_html(str(value))}</textarea>'
    elif field_type == "date":
        html += f'<input type="date" id="{field_id}" data-field-id="{field_id}" data-field-type="{field_type}" value="{escape_html(str(value))}" {"readonly" if not editable else ""}>'
    elif field_type == "select":
        options = field.get("options", [])
        html += f'<select id="{field_id}" data-field-id="{field_id}" data-field-type="{field_type}" {"disabled" if not editable else ""}>'
        for option in options:
            selected = "selected" if option == value else ""
            html += f'<option value="{escape_html(str(option))}" {selected}>{escape_html(str(option))}</option>'
        html += '</select>'
    elif field_type == "range":
        min_val = field.get("min", 0)
        max_val = field.get("max", 100)
        step = field.get("step", 1)
        html += f'<input type="range" id="{field_id}" data-field-id="{field_id}" data-field-type="{field_type}" min="{min_val}" max="{max_val}" step="{step}" value="{value}">'
        html += f'<span class="range-value">{value}</span>'
    
    html += '</div>'
    return html


def escape_html(text: str) -> str:
    """Escape HTML special characters"""
    return (text
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&#x27;"))


def open_review_form(form_data: Dict[str, Any]) -> str:
    """
    Generate and open HTML form in browser
    
    Args:
        form_data: Form data structure
        
    Returns:
        Path to HTML file
    """
    html_path = generate_html_form(form_data)
    
    # Open in browser
    try:
        webbrowser.open(f"file://{os.path.abspath(html_path)}")
    except Exception as e:
        print(f"Could not open browser automatically: {e}")
        print(f"Please open this file manually: {html_path}")
    
    return html_path


def load_reviewed_data(json_path: str) -> Optional[Dict[str, Any]]:
    """
    Load reviewed form data from JSON file
    
    Args:
        json_path: Path to JSON file with reviewed data
        
    Returns:
        Form data dict or None if file doesn't exist
    """
    if not os.path.exists(json_path):
        return None
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading reviewed data: {e}")
        return None

