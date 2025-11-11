"""Test case extraction and filtering logic."""

from typing import Any, Dict, List, Optional
from .testrail_client import TestRailClient


class TestCaseFilter:
    """Filter for test cases by section."""
    
    def __init__(self, section_id: Optional[int] = None):
        """Initialize test case filter.
        
        Args:
            section_id: Filter by section ID
        """
        self.section_id = section_id
    
    def matches(self, case: Dict[str, Any]) -> bool:
        """Check if a test case matches the filter criteria.
        
        Args:
            case: Test case dictionary
            
        Returns:
            True if case matches filter criteria
        """
        if self.section_id is not None:
            return case.get('section_id') == self.section_id
        return True
    
    def filter_cases(self, cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter a list of test cases.
        
        Args:
            cases: List of test case dictionaries
            
        Returns:
            Filtered list of test cases
        """
        return [case for case in cases if self.matches(case)]


class TestCaseExtractor:
    """Extracts test cases from TestRail with filtering options."""
    
    def __init__(self, client: TestRailClient):
        """Initialize extractor with TestRail client.
        
        Args:
            client: TestRailClient instance
        """
        self.client = client
    
    def extract_cases(
        self,
        project_id: int,
        filters: Optional[TestCaseFilter] = None,
        progress_callback: Optional[callable] = None
    ) -> List[Dict[str, Any]]:
        """Extract test cases from a project with optional filtering.
        
        Args:
            project_id: TestRail project ID
            filters: Optional TestCaseFilter for filtering cases
            progress_callback: Optional callback function(current, total, message)
            
        Returns:
            List of test case dictionaries
        """
        if progress_callback:
            progress_callback(0, None, "Fetching test cases...")
        
        # Use filter parameters for API call if available
        suite_id = filters.suite_id if filters else None
        section_id = filters.section_id if filters else None
        
        # Fetch all cases with pagination
        cases = self.client.get_all_cases(
            project_id=project_id,
            suite_id=suite_id,
            section_id=section_id,
            progress_callback=lambda count, total: (
                progress_callback(count, total, f"Retrieved {count} test cases...")
                if progress_callback else None
            )
        )
        
        if progress_callback:
            progress_callback(len(cases), len(cases), f"Retrieved {len(cases)} test cases")
        
        # Apply additional filters if needed
        if filters:
            if progress_callback:
                progress_callback(len(cases), len(cases), "Applying filters...")
            
            cases = filters.filter_cases(cases)
            
            if progress_callback:
                progress_callback(len(cases), len(cases), f"Filtered to {len(cases)} test cases")
        
        return cases
    
    def get_project_info(self, project_id: int) -> Dict[str, Any]:
        """Get project information.
        
        Args:
            project_id: TestRail project ID
            
        Returns:
            Project information dictionary
        """
        return self.client.get_project(project_id)
    
    def get_available_sections(
        self,
        project_id: int,
        suite_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Get all available sections in a project/suite.
        
        Args:
            project_id: TestRail project ID
            suite_id: Optional suite ID
            
        Returns:
            List of section dictionaries
        """
        return self.client.get_sections(project_id, suite_id)

