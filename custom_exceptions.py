""" Custome exceptions for the Github connector library """

class GitHubAPIError(Exception): 
    """ Base exceptions for the Github Connector Library. """
    pass

class ResourceNotFound(GitHubAPIError):
    """ It would raise it when a resource or repository is not found """
    pass

class RateLimitExceeded(GitHubAPIError):
    """ Raised when authentication fails """
    pass

class AuthenticationError(GitHubAPIError):
    """ Raised when Authentication Fails """
    pass

class NetworkError(GitHubAPIError):
    """ Raised when network related issues occur """
    pass


