"""
GitHub Connector - A resilient GitHub API client library.
"""

from .client import GitHubClient
from .custom_exceptions import (
    GitHubAPIError,
    ResourceNotFound,
    RateLimitExceeded,
    AuthenticationError,
    NetworkError
)

__version__ = "1.0.0"
__author__ = "CodePulse Engineering Team"

__all__ = [
    "GitHubClient",
    "GitHubAPIError",
    "ResourceNotFound",
    "RateLimitExceeded",
    "AuthenticationError",
    "NetworkError"
]