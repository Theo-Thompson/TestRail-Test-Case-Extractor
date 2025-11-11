"""TestRail API client wrapper."""

import requests
from typing import Any, Dict, List, Optional


class TestRailAPIError(Exception):
    """Custom exception for TestRail API errors."""
    pass


class TestRailClient:
    """Client for interacting with TestRail API v2."""
    
    def __init__(self, base_url: str, username: str, api_key: str):
        """Initialize TestRail API client.
        
        Args:
            base_url: TestRail instance URL (e.g., https://example.testrail.io)
            username: TestRail username/email
            api_key: TestRail API key
        """
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.api_key = api_key
        self.session = requests.Session()
        self.session.auth = (username, api_key)
        self.session.headers.update({
            'Content-Type': 'application/json'
        })
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Any:
        """Make an API request to TestRail.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (e.g., 'get_projects')
            **kwargs: Additional arguments to pass to requests
            
        Returns:
            JSON response data
            
        Raises:
            TestRailAPIError: If the API request fails
        """
        # Construct URL properly for TestRail API
        url = f"{self.base_url}/index.php?/api/v2/{endpoint}"
        
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            
            # Some endpoints return empty responses
            if response.content:
                return response.json()
            return None
            
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP {response.status_code}: {response.reason}"
            try:
                error_data = response.json()
                if 'error' in error_data:
                    error_msg = f"{error_msg} - {error_data['error']}"
            except:
                pass
            raise TestRailAPIError(error_msg) from e
        except requests.exceptions.RequestException as e:
            raise TestRailAPIError(f"Request failed: {str(e)}") from e
    
    def test_connection(self) -> bool:
        """Test the API connection and credentials.
        
        Returns:
            True if connection is successful
            
        Raises:
            TestRailAPIError: If connection fails
        """
        try:
            self.get_projects()
            return True
        except TestRailAPIError:
            raise
    
    def get_projects(self) -> List[Dict[str, Any]]:
        """Get all projects.
        
        Returns:
            List of project dictionaries
        """
        response = self._make_request('GET', 'get_projects')
        return response.get('projects', []) if isinstance(response, dict) else response
    
    def get_project(self, project_id: int) -> Dict[str, Any]:
        """Get a specific project.
        
        Args:
            project_id: Project ID
            
        Returns:
            Project dictionary
        """
        return self._make_request('GET', f'get_project/{project_id}')
    
    def get_sections(self, project_id: int, suite_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get all sections in a project/suite.
        
        Args:
            project_id: Project ID
            suite_id: Optional suite ID
            
        Returns:
            List of section dictionaries
        """
        endpoint = f'get_sections/{project_id}'
        if suite_id:
            endpoint += f'&suite_id={suite_id}'
        response = self._make_request('GET', endpoint)
        return response.get('sections', []) if isinstance(response, dict) else response
    
    def get_cases(
        self,
        project_id: int,
        suite_id: Optional[int] = None,
        section_id: Optional[int] = None,
        limit: int = 250,
        offset: int = 0
    ) -> Dict[str, Any]:
        """Get test cases with pagination.
        
        Args:
            project_id: Project ID
            suite_id: Optional suite ID filter
            section_id: Optional section ID filter
            limit: Number of cases per page (max 250)
            offset: Offset for pagination
            
        Returns:
            Dictionary with 'cases' list and pagination info
        """
        endpoint = f'get_cases/{project_id}'
        params = {'limit': min(limit, 250), 'offset': offset}
        
        if suite_id:
            params['suite_id'] = suite_id
        if section_id:
            params['section_id'] = section_id
        
        return self._make_request('GET', endpoint, params=params)
    
    def get_all_cases(
        self,
        project_id: int,
        suite_id: Optional[int] = None,
        section_id: Optional[int] = None,
        progress_callback: Optional[callable] = None
    ) -> List[Dict[str, Any]]:
        """Get all test cases with automatic pagination.
        
        Args:
            project_id: Project ID
            suite_id: Optional suite ID filter
            section_id: Optional section ID filter
            progress_callback: Optional callback function called with (current_count, total) 
            
        Returns:
            List of all test case dictionaries
        """
        all_cases = []
        offset = 0
        limit = 250
        
        while True:
            response = self.get_cases(
                project_id=project_id,
                suite_id=suite_id,
                section_id=section_id,
                limit=limit,
                offset=offset
            )
            
            cases = response.get('cases', [])
            if not cases:
                break
            
            all_cases.extend(cases)
            
            if progress_callback:
                # Get total from _links if available
                links = response.get('_links', {})
                next_link = links.get('next')
                progress_callback(len(all_cases), None)
            
            # Check if there are more pages
            if len(cases) < limit:
                break
            
            offset += limit
        
        return all_cases

