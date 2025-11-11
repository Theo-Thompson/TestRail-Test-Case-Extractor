"""Command-line interface for TestRail extractor."""

import argparse
import os
import sys
from dotenv import load_dotenv
from typing import Optional, List
import questionary

from .testrail_client import TestRailClient, TestRailAPIError
from .extractor import TestCaseExtractor, TestCaseFilter
from .exporters import export_cases
from .config import Config


def progress_indicator(current: int, total: Optional[int], message: str = "") -> None:
    """Print progress information.
    
    Args:
        current: Current progress count
        total: Total count (if known)
        message: Progress message
    """
    if total:
        print(f"\r{message} [{current}/{total}]", end='', flush=True)
    else:
        print(f"\r{message} [{current}]", end='', flush=True)


def interactive_select_project(extractor: TestCaseExtractor) -> Optional[int]:
    """Interactively select a project using arrow keys.
    
    Args:
        extractor: TestCaseExtractor instance
        
    Returns:
        Selected project ID or None if cancelled
    """
    print("\nFetching available projects...")
    try:
        projects = extractor.client.get_projects()
    except Exception as e:
        print(f"Error fetching projects: {e}", file=sys.stderr)
        return None
    
    if not projects:
        print("No projects found.")
        return None
    
    # Create choices list with formatted names
    choices = []
    for project in projects:
        status = "✓" if project.get('is_completed') == False else "✗"
        label = f"{status} [ID: {project['id']:4d}] {project['name']}"
        choices.append(questionary.Choice(title=label, value=project['id']))
    
    try:
        project_id = questionary.select(
            "Select a project (use arrow keys, press Enter to select):",
            choices=choices,
            use_indicator=True,
            use_shortcuts=False
        ).ask()
        
        if project_id is None:  # User pressed Ctrl+C
            print("\nCancelled.")
            return None
        
        selected_project = next(p for p in projects if p['id'] == project_id)
        print(f"\n✓ Selected: {selected_project['name']} (ID: {project_id})")
        return project_id
        
    except KeyboardInterrupt:
        print("\n\nCancelled.")
        return None


def interactive_select_sections(extractor: TestCaseExtractor, project_id: int) -> Optional[List[int]]:
    """Interactively select sections to extract using arrow keys.
    
    Args:
        extractor: TestCaseExtractor instance
        project_id: Project ID
        
    Returns:
        List of selected section IDs, empty list for all sections, or None if cancelled
    """
    print(f"\nFetching sections for project {project_id}...")
    try:
        sections = extractor.get_available_sections(project_id, None)
    except Exception as e:
        print(f"Error fetching sections: {e}", file=sys.stderr)
        return None
    
    if not sections:
        print("No sections found in this project.")
        return []
    
    # Create choices list with formatted names
    choices = []
    
    # Add "All sections" option at the beginning
    choices.append(questionary.Choice(
        title=f"[All Sections] - Extract all {len(sections)} sections",
        value='ALL',
        checked=False
    ))
    
    for section in sections:
        suite_info = f"[Suite {section.get('suite_id')}] " if section.get('suite_id') else ""
        depth = section.get('depth', 0)
        indent = "  " * depth
        label = f"[ID: {section['id']:4d}] {suite_info}{indent}{section['name']}"
        choices.append(questionary.Choice(title=label, value=section['id'], checked=False))
    
    try:
        selected = questionary.checkbox(
            "Select sections (use arrow keys, SPACE to select, ENTER to confirm):",
            choices=choices
        ).ask()
        
        if selected is None:  # User pressed Ctrl+C
            print("\nCancelled.")
            return None
        
        # Check if "All" was selected
        if 'ALL' in selected:
            print(f"\n✓ Selected: ALL sections ({len(sections)} total)")
            return []
        
        # If nothing selected, default to all
        if not selected:
            print(f"\n✓ No specific selection - extracting ALL sections ({len(sections)} total)")
            return []
        
        # Get section details for display
        selected_sections = [s for s in sections if s['id'] in selected]
        print(f"\n✓ Selected {len(selected_sections)} section(s):")
        for section in selected_sections:
            print(f"  - {section['name']}")
        
        return selected
        
    except KeyboardInterrupt:
        print("\n\nCancelled.")
        return None


def parse_arguments():
    """Parse command-line arguments.
    
    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description='Extract test case details from TestRail',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode (recommended)
  python -m testrail_extractor.cli

  # Extract all test cases from a project
  python -m testrail_extractor.cli --project-id 1

  # Extract from specific section
  python -m testrail_extractor.cli --project-id 1 --section-id 10

  # List available projects
  python -m testrail_extractor.cli --list-projects

  # Configure default output path
  python -m testrail_extractor.cli --set-output-path ./exports
        """
    )
    
    # Configuration commands
    config_group = parser.add_argument_group('configuration')
    config_group.add_argument(
        '--set-output-path',
        metavar='PATH',
        help='Set the default output path in configuration'
    )
    config_group.add_argument(
        '--show-config',
        action='store_true',
        help='Show current configuration'
    )
    
    # TestRail connection
    connection_group = parser.add_argument_group('TestRail connection')
    connection_group.add_argument(
        '--url',
        help='TestRail instance URL (or set TESTRAIL_URL env variable)'
    )
    connection_group.add_argument(
        '--user',
        help='TestRail username/email (or set TESTRAIL_USER env variable)'
    )
    connection_group.add_argument(
        '--api-key',
        help='TestRail API key (or set TESTRAIL_API_KEY env variable)'
    )
    
    # Project and filtering
    extraction_group = parser.add_argument_group('extraction')
    extraction_group.add_argument(
        '--project-id',
        type=int,
        help='TestRail project ID (required for extraction)'
    )
    extraction_group.add_argument(
        '--section-id',
        type=int,
        help='Extract only test cases from a specific section ID'
    )
    extraction_group.add_argument(
        '--list-projects',
        action='store_true',
        help='List all available projects and exit'
    )
    extraction_group.add_argument(
        '--list-sections',
        action='store_true',
        help='List all sections in the project and exit'
    )
    
    # Output options
    output_group = parser.add_argument_group('output')
    output_group.add_argument(
        '--output',
        '-o',
        metavar='PATH',
        help='Output directory path (uses config default if not specified)'
    )
    output_group.add_argument(
        '--json',
        action='store_true',
        help='Export to JSON format only'
    )
    output_group.add_argument(
        '--csv',
        action='store_true',
        help='Export to CSV format only'
    )
    output_group.add_argument(
        '--no-timestamp',
        action='store_true',
        help='Do not add timestamp to output filenames'
    )
    output_group.add_argument(
        '--filename',
        default='test_cases',
        help='Base filename for output files (default: test_cases)'
    )
    
    return parser.parse_args()


def handle_config_commands(args, config: Config) -> bool:
    """Handle configuration-related commands.
    
    Args:
        args: Parsed arguments
        config: Config instance
        
    Returns:
        True if a config command was handled (program should exit)
    """
    if args.set_output_path:
        config.output_path = args.set_output_path
        print(f"✓ Output path set to: {args.set_output_path}")
        return True
    
    if args.show_config:
        print("Current Configuration:")
        print(f"  Output path: {config.output_path}")
        print(f"  Default formats: {', '.join(config.default_formats)}")
        print(f"  Timestamp filenames: {config.timestamp_filenames}")
        return True
    
    return False


def get_credentials(args) -> tuple:
    """Get TestRail credentials from args or environment.
    
    Args:
        args: Parsed arguments
        
    Returns:
        Tuple of (url, username, api_key)
        
    Raises:
        SystemExit: If credentials are not provided
    """
    url = args.url or os.getenv('TESTRAIL_URL')
    user = args.user or os.getenv('TESTRAIL_USER')
    api_key = args.api_key or os.getenv('TESTRAIL_API_KEY')
    
    if not all([url, user, api_key]):
        print("Error: TestRail credentials not provided.", file=sys.stderr)
        print("", file=sys.stderr)
        print("Please provide credentials via command-line arguments:", file=sys.stderr)
        print("  --url, --user, --api-key", file=sys.stderr)
        print("", file=sys.stderr)
        print("Or set environment variables:", file=sys.stderr)
        print("  TESTRAIL_URL, TESTRAIL_USER, TESTRAIL_API_KEY", file=sys.stderr)
        print("", file=sys.stderr)
        print("You can create a .env file with these variables.", file=sys.stderr)
        sys.exit(1)
    
    return url, user, api_key


def handle_list_commands(args, extractor: TestCaseExtractor) -> bool:
    """Handle list commands (projects, suites, sections).
    
    Args:
        args: Parsed arguments
        extractor: TestCaseExtractor instance
        
    Returns:
        True if a list command was handled (program should exit)
    """
    if args.list_projects:
        print("Fetching available projects...")
        try:
            projects = extractor.client.get_projects()
            print(f"\nAvailable Projects ({len(projects)}):")
            print("-" * 80)
            for project in projects:
                status = "✓ Active" if project.get('is_completed') == False else "✗ Completed"
                announcement = f" [{project.get('announcement', '')}]" if project.get('announcement') else ""
                print(f"  ID: {project['id']:4d} | {status} | {project['name']}{announcement}")
                if project.get('url'):
                    print(f"       URL: {project['url']}")
            print("\nUse the numeric ID with --project-id to extract test cases.")
            return True
        except Exception as e:
            print(f"Error listing projects: {e}", file=sys.stderr)
            return True
    
    if not args.project_id:
        return False
    
    if args.list_sections:
        print(f"Fetching sections for project {args.project_id}...")
        sections = extractor.get_available_sections(args.project_id, None)
        print(f"\nAvailable Sections ({len(sections)}):")
        print("-" * 80)
        for section in sections:
            suite_info = f"[Suite {section.get('suite_id')}] " if section.get('suite_id') else ""
            depth = section.get('depth', 0)
            indent = "  " * depth
            print(f"  ID: {section['id']:4d} | {suite_info}{indent}{section['name']}")
        print("\nUse the section ID with --section-id to extract only that section's test cases.")
        return True
    
    return False


def determine_output_formats(args, config: Config) -> list:
    """Determine which output formats to use.
    
    Args:
        args: Parsed arguments
        config: Config instance
        
    Returns:
        List of format strings
    """
    if args.json and not args.csv:
        return ['json']
    elif args.csv and not args.json:
        return ['csv']
    else:
        # Use both if neither specified or both specified
        return config.default_formats


def main():
    """Main entry point for CLI."""
    # Load environment variables from .env file if present
    load_dotenv()
    
    # Parse arguments
    args = parse_arguments()
    
    # Load configuration
    config = Config()
    
    # Handle configuration commands
    if handle_config_commands(args, config):
        return 0
    
    # Check if we should run in interactive mode
    interactive_mode = not args.project_id and not args.list_projects and not args.list_sections
    
    # If non-interactive mode but no project ID, show error
    if not interactive_mode and not args.project_id and not args.list_projects:
        print("Error: --project-id is required for extraction", file=sys.stderr)
        print("Use --list-projects to see available projects", file=sys.stderr)
        print("Use --help for usage information", file=sys.stderr)
        print("\nTip: Run without arguments for interactive mode", file=sys.stderr)
        return 1
    
    # Get credentials
    try:
        url, user, api_key = get_credentials(args)
    except SystemExit as e:
        return e.code
    
    # Create client
    print("Connecting to TestRail...")
    client = TestRailClient(url, user, api_key)
    
    # Test connection
    try:
        client.test_connection()
        print("✓ Connected successfully")
    except TestRailAPIError as e:
        print(f"✗ Connection failed: {e}", file=sys.stderr)
        return 1
    
    # Create extractor
    extractor = TestCaseExtractor(client)
    
    # Handle list commands (non-interactive)
    if handle_list_commands(args, extractor):
        return 0
    
    # Interactive mode
    if interactive_mode:
        print("\n" + "="*80)
        print("TESTRAIL TEST CASE EXTRACTOR - Interactive Mode")
        print("="*80)
        
        # Select project
        project_id = interactive_select_project(extractor)
        if project_id is None:
            print("\nExtraction cancelled.")
            return 0
        
        # Select sections
        section_ids = interactive_select_sections(extractor, project_id)
        if section_ids is None:
            print("\nExtraction cancelled.")
            return 0
        
        # Create filter based on selections
        test_filter = None
        if section_ids:  # If specific sections selected
            # We need to extract only from these sections
            # Since TestCaseFilter only supports one section_id at a time,
            # we'll extract from each section and combine
            pass
        
        # Set args for extraction
        args.project_id = project_id
        section_filter_ids = section_ids if section_ids else None
    else:
        # Non-interactive mode - use command line args
        section_filter_ids = [args.section_id] if args.section_id else None
    
    # Create filter if section specified
    test_filter = None
    if section_filter_ids and len(section_filter_ids) == 1:
        test_filter = TestCaseFilter(section_id=section_filter_ids[0])
    
    # Extract test cases
    print(f"\nExtracting test cases from project {args.project_id}...")
    try:
        # Handle multiple sections if needed
        if section_filter_ids and len(section_filter_ids) > 1:
            all_cases = []
            for section_id in section_filter_ids:
                section_filter = TestCaseFilter(section_id=section_id)
                section_cases = extractor.extract_cases(
                    project_id=args.project_id,
                    filters=section_filter,
                    progress_callback=progress_indicator
                )
                all_cases.extend(section_cases)
            cases = all_cases
            print()  # New line after progress
            print(f"✓ Extracted {len(cases)} test cases from {len(section_filter_ids)} sections")
        else:
            cases = extractor.extract_cases(
                project_id=args.project_id,
                filters=test_filter,
                progress_callback=progress_indicator
            )
            print()  # New line after progress
            print(f"✓ Extracted {len(cases)} test cases")
    except TestRailAPIError as e:
        print(f"\n✗ Extraction failed: {e}", file=sys.stderr)
        return 1
    
    if not cases:
        print("No test cases found matching the criteria.")
        return 0
    
    # Determine output settings
    output_dir = args.output or config.output_path
    formats = determine_output_formats(args, config)
    timestamp = not args.no_timestamp
    
    # Export cases
    print(f"\nExporting to {output_dir}...")
    try:
        output_files = export_cases(
            cases=cases,
            base_filename=args.filename,
            output_dir=output_dir,
            formats=formats,
            timestamp=timestamp
        )
        
        print("✓ Export completed:")
        for fmt, filepath in output_files.items():
            print(f"  {fmt.upper()}: {filepath}")
        
        return 0
    except Exception as e:
        print(f"✗ Export failed: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())

