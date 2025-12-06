# GitHub Connector

Lightweight, resilient GitHub API client with built-in rate-limit retries and simple repo/release lookup.

A production-ready, resilient Python library for interacting with the GitHub API with built-in retry logic, exponential backoff, and comprehensive error handling.

## Features

- ✅ **Resilient by Design**: Automatic retries with exponential backoff for rate limits and network errors
- ✅ **Production Ready**: Comprehensive error handling and logging
- ✅ **Secure**: Token-based authentication via environment variables
- ✅ **Type Hinted**: Full type annotations for better IDE support
- ✅ **Tested**: Complete test suite with mocked API responses
- ✅ **Observable**: Detailed logging at appropriate levels
- ✅ **Easy to Use**: Simple, intuitive API

## Installation

### Using Poetry (Recommended)

```bash
# Clone the repository
git clone https://github.com/codepulse/github-connector.git
cd github-connector

# Install dependencies
poetry install

# Activate virtual environment
poetry shell