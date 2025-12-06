"""GitHub API Client Library

Custom implementation (author: repository owner).
Provides a small, resilient wrapper around the GitHub REST API with
retry handling for rate limits and basic error mapping to custom
exceptions defined in `custom_exceptions.py`.
"""
import os
import logging
import time
from typing import Dict, Any, Optional, Union
import requests
from requests.exceptions import RequestException, Timeout, ConnectionError

from .custom_exceptions import (
    GitHubAPIError,
    ResourceNotFound, 
    RateLimitExceeded, 
    AuthenticationError, 
    NetworkError
)

class GitHubClient:
    """A resilient client for interacting with the GitHub API."""

    base_url = "https://api.github.com"

    def __init__(self, token: Optional[str] = None, timeout: int = 10) -> None:
        """Initialize the GitHub client.

        Args:
            token: GitHub Personal Access Token. If not provided, the client will
                try to read `GITHUB_TOKEN` from the environment.
            timeout: Request timeout in seconds.
        """

        self.timeout = timeout
        self.setup_logging()
        self.logger = logging.getLogger(__name__)

        # Load token from environment if it's not provided
        self.token = token or os.getenv("GITHUB_TOKEN") or os.getenv("github_token")

        if not self.token:
            self.logger.warning(
                "No GitHub token provided — proceeding unauthenticated. "
                "Rate limits will be lower."
            )

        self.session = requests.Session()
        self.session.headers.update(self._get_headers())

    def setup_logging(self) -> None:
        """Configure basic logging for the client."""
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        )

    def _get_headers(self) -> Dict[str, str]: 
            """ It constructs the headers for API requests
             
            Returns: A dictionary containing request headers. 
            """
            headers = {
                "Accept": "application/vnd.github.v3+json", 
                "User-Agent": "GitHubConnector/1.0.0"
            }

            if self.token:
                headers["Authorization"] = f"Bearer {self.token}"
            
            return headers
    
    def _handle_error_response(self, response: requests.Response) -> None:
        """Handle HTTP error responses from the GitHub API and raise mapped
        custom exceptions.

        Raises one of: ResourceNotFound, AuthenticationError, RateLimitExceeded,
        GitHubAPIError depending on the response status code.
        """

        status_code = response.status_code

        if status_code == 404:
            raise ResourceNotFound(f"Resource not found: {response.url}")
        if status_code == 401:
            raise AuthenticationError("Invalid or missing authentication token")
        if status_code in (403, 429):
            # rate limit handling
            reset_time = response.headers.get("X-RateLimit-Reset")
            remaining = response.headers.get("X-RateLimit-Remaining", "0")

            if reset_time:
                reset_time_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(int(reset_time)))
                error_msg = f"Rate limit exceeded. Remaining: {remaining}. Reset at: {reset_time_str}"
            else:
                error_msg = "Rate limit exceeded. Please try again later."

            raise RateLimitExceeded(error_msg)

        if 400 <= status_code < 500:
            raise GitHubAPIError(f"Client error {status_code}: {response.text}")

        # Server or unexpected errors
        raise GitHubAPIError(f"Unexpected error {status_code}: {response.text}")
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        Makes an API request with automatic retries for rate limits and network errors.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (e.g., '/repos/owner/repo')
            **kwargs: Additional arguments to pass to requests.Session.request
        
        Returns:
            Parsed JSON response as dictionary.
        
        Raises:
            NetworkError: For network-related issues.
            GitHubAPIError: For GitHub API errors.
        """
        url = f"{self.base_url}{endpoint}"
        max_retries = 3
        retry_delay = 1  # Start with 1 second
        
        self.logger.info(f"Making {method} request to: {url}")
        
        for attempt in range(max_retries + 1):
            try:
                response = self.session.request(
                    method=method,
                    url=url,
                    timeout=self.timeout,
                    **kwargs
                )
                
                self.logger.debug(f"Response status: {response.status_code}")
                
                if 200 <= response.status_code < 300:
                    # Successful response
                    try:
                        return response.json()
                    except ValueError:
                        return {}
                elif response.status_code in (403, 429) and attempt < max_retries:
                    # Rate limit exceeded, retry with exponential backoff
                    self.logger.warning(
                        f"Rate limit hit. Retrying in {retry_delay}s "
                        f"(attempt {attempt + 1}/{max_retries})"
                    )
                    time.sleep(retry_delay)
                    retry_delay *= 2  # Exponential backoff
                    continue
                else:
                    self._handle_error_response(response)
                    
            except (Timeout, ConnectionError) as e:
                if attempt < max_retries:
                    self.logger.warning(
                        f"Network error: {str(e)}. "
                        f"Retrying in {retry_delay}s "
                        f"(attempt {attempt + 1}/{max_retries})"
                    )
                    time.sleep(retry_delay)
                    retry_delay *= 2
                else:
                    self.logger.error(f"Max retries exceeded. Network error: {str(e)}")
                    raise NetworkError(f"Network error after {max_retries} retries: {str(e)}")
            
            except RequestException as e:
                self.logger.error(f"Request failed: {str(e)}")
                raise NetworkError(f"Request failed: {str(e)}")
        
        # This should never be reached due to exceptions being raised
        raise GitHubAPIError("Request failed after all retries")

    def get_repo_details(self, owner: str, repo: str) -> Dict[str, Any]:
        """
        Fetches general information about a repository.
        
        Args:
            owner: Repository owner/organization name.
            repo: Repository name.
        
        Returns:
            Dictionary containing repository details.
        
        Example:
            >>> client.get_repo_details("octocat", "Oluwadotun-Ilesanmi")
            {
                "name": "Oluwadotun-Ilesanmi",
                "full_name": "Cyber/Oluwadotun-Ilesanmi",
                "description": "My first repository on GitHub!",
                "stargazers_count": 100,
                "forks_count": 50,
                ...
            }
        """
        endpoint = f"/repos/{owner}/{repo}"
        return self._make_request("GET", endpoint)

    def get_latest_release(self, owner: str, repo: str) -> Dict[str, Any]:
        """
        Fetches details about the latest release of a repository.
        
        Args:
            owner: Repository owner/organization name.
            repo: Repository name.
        
        Returns:
            Dictionary containing latest release details.
            Returns empty dict if no releases exist.
        
        Example:
            >>> client.get_latest_release("octocat", "Oluwadotun0-Ilesanmi")
            {
                "tag_name": "v1.0.0",
                "name": "First Release",
                "published_at": "2023-01-01T00:00:00Z",
                ...
            }
        """
        endpoint = f"/repos/{owner}/{repo}/releases/latest"
        
        try:
            return self._make_request("GET", endpoint)
        except ResourceNotFound:
            # If no releases exist, GitHub returns 404
            self.logger.info(f"No releases found for {owner}/{repo}")
            return {}