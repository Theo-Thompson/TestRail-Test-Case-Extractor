"""Export functions for test case data."""

import json
import csv
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


def ensure_output_directory(output_path: str) -> Path:
    """Ensure output directory exists.
    
    Args:
        output_path: Path to output directory
        
    Returns:
        Path object for the directory
    """
    path = Path(output_path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def generate_filename(
    base_name: str,
    extension: str,
    timestamp: bool = True,
    output_dir: Optional[str] = None
) -> str:
    """Generate a filename with optional timestamp.
    
    Args:
        base_name: Base name for the file (e.g., 'test_cases')
        extension: File extension without dot (e.g., 'json', 'csv')
        timestamp: Whether to add timestamp to filename
        output_dir: Optional output directory path
        
    Returns:
        Full file path as string
    """
    if timestamp:
        timestamp_str = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{base_name}_{timestamp_str}.{extension}"
    else:
        filename = f"{base_name}.{extension}"
    
    if output_dir:
        output_path = ensure_output_directory(output_dir)
        return str(output_path / filename)
    
    return filename


def export_to_json(
    cases: List[Dict[str, Any]],
    output_file: str,
    pretty: bool = True
) -> str:
    """Export test cases to JSON format.
    
    Args:
        cases: List of test case dictionaries
        output_file: Output file path
        pretty: Whether to pretty-print JSON
        
    Returns:
        Path to the created file
    """
    # Ensure output directory exists
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Prepare data with metadata
    export_data = {
        'export_timestamp': datetime.now().isoformat(),
        'total_cases': len(cases),
        'cases': cases
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        if pretty:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        else:
            json.dump(export_data, f, ensure_ascii=False)
    
    return output_file


def flatten_test_case(case: Dict[str, Any]) -> Dict[str, Any]:
    """Flatten a test case dictionary for CSV export.
    
    Args:
        case: Test case dictionary
        
    Returns:
        Flattened dictionary with key fields
    """
    flattened = {
        'id': case.get('id', ''),
        'title': case.get('title', ''),
        'section_id': case.get('section_id', ''),
        'template_id': case.get('template_id', ''),
        'type_id': case.get('type_id', ''),
        'priority_id': case.get('priority_id', ''),
        'milestone_id': case.get('milestone_id', ''),
        'refs': case.get('refs', ''),
        'created_by': case.get('created_by', ''),
        'created_on': case.get('created_on', ''),
        'updated_by': case.get('updated_by', ''),
        'updated_on': case.get('updated_on', ''),
        'estimate': case.get('estimate', ''),
        'estimate_forecast': case.get('estimate_forecast', ''),
        'suite_id': case.get('suite_id', ''),
    }
    
    # Handle custom fields (fields starting with 'custom_')
    custom_fields = {k: v for k, v in case.items() if k.startswith('custom_')}
    
    # Add common custom fields
    for key, value in custom_fields.items():
        # Convert complex values to strings
        if isinstance(value, (list, dict)):
            flattened[key] = json.dumps(value)
        else:
            flattened[key] = value
    
    # Add common fields that might be custom
    for field in ['preconds', 'steps', 'expected', 'steps_separated']:
        if field in case:
            value = case[field]
            if isinstance(value, (list, dict)):
                flattened[field] = json.dumps(value)
            else:
                flattened[field] = value
    
    return flattened


def export_to_csv(
    cases: List[Dict[str, Any]],
    output_file: str
) -> str:
    """Export test cases to CSV format.
    
    Args:
        cases: List of test case dictionaries
        output_file: Output file path
        
    Returns:
        Path to the created file
    """
    if not cases:
        # Create empty file with headers
        with open(output_file, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'title', 'section_id', 'type_id', 'priority_id'])
        return output_file
    
    # Ensure output directory exists
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Flatten all cases and collect all unique field names
    flattened_cases = [flatten_test_case(case) for case in cases]
    
    # Get all unique field names across all cases
    all_fields = set()
    for case in flattened_cases:
        all_fields.update(case.keys())
    
    # Define preferred field order
    preferred_fields = [
        'id', 'title', 'section_id', 'suite_id', 'template_id', 
        'type_id', 'priority_id', 'milestone_id', 'refs',
        'estimate', 'estimate_forecast',
        'created_by', 'created_on', 'updated_by', 'updated_on',
        'preconds', 'steps', 'expected', 'steps_separated'
    ]
    
    # Order fields: preferred first, then custom fields, then remaining
    ordered_fields = []
    for field in preferred_fields:
        if field in all_fields:
            ordered_fields.append(field)
            all_fields.remove(field)
    
    # Add custom fields
    custom_fields = sorted([f for f in all_fields if f.startswith('custom_')])
    ordered_fields.extend(custom_fields)
    
    # Add any remaining fields
    remaining_fields = sorted(all_fields - set(custom_fields))
    ordered_fields.extend(remaining_fields)
    
    # Write CSV
    with open(output_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=ordered_fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(flattened_cases)
    
    return output_file


def export_cases(
    cases: List[Dict[str, Any]],
    base_filename: str = "test_cases",
    output_dir: str = "./output",
    formats: List[str] = None,
    timestamp: bool = True
) -> Dict[str, str]:
    """Export test cases in multiple formats.
    
    Args:
        cases: List of test case dictionaries
        base_filename: Base name for output files
        output_dir: Output directory path
        formats: List of formats to export ('json', 'csv'). Defaults to both.
        timestamp: Whether to add timestamp to filenames
        
    Returns:
        Dictionary mapping format to output file path
    """
    if formats is None:
        formats = ['json', 'csv']
    
    output_files = {}
    
    if 'json' in formats:
        json_file = generate_filename(base_filename, 'json', timestamp, output_dir)
        output_files['json'] = export_to_json(cases, json_file)
    
    if 'csv' in formats:
        csv_file = generate_filename(base_filename, 'csv', timestamp, output_dir)
        output_files['csv'] = export_to_csv(cases, csv_file)
    
    return output_files

