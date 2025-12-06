#!/usr/bin/env python3
"""
Demo script showing how to use the GitHub Connector library.
"""

import os
import sys
from dotenv import load_dotenv
from github_connector import GitHubClient, ResourceNotFound

# Load environment variables from .env file
load_dotenv()


def demo_github_connector():
    """Demonstrates the functionality of the GitHub Connector."""
    
    print("🚀 GitHub Connector Demo")
    print("=" * 50)
    
    # Initialize client
    # Token will be loaded from GITHUB_TOKEN environment variable
    # or .env file if using python-dotenv
    try:
        client = GitHubClient()
        print("✅ GitHub client initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize client: {e}")
        return
    
    # Test repositories
    test_repos = [
        ("octocat", "Hello-World"),
        ("microsoft", "vscode"),
        ("torvalds", "linux")
    ]
    
    for owner, repo in test_repos:
        print(f"\n📦 Fetching details for {owner}/{repo}")
        print("-" * 40)
        
        try:
            # Get repository details
            repo_details = client.get_repo_details(owner, repo)
            print(f"✅ Repository: {repo_details.get('full_name')}")
            print(f"   Description: {repo_details.get('description', 'No description')}")
            print(f"   ⭐ Stars: {repo_details.get('stargazers_count', 0):,}")
            print(f"   🍴 Forks: {repo_details.get('forks_count', 0):,}")
            print(f"   🌐 Language: {repo_details.get('language', 'Not specified')}")
            
            # Get latest release
            latest_release = client.get_latest_release(owner, repo)
            if latest_release:
                print(f"   📦 Latest Release: {latest_release.get('tag_name')}")
                print(f"      Name: {latest_release.get('name', 'Unnamed')}")
                print(f"      Published: {latest_release.get('published_at', 'Unknown')}")
            else:
                print("   📦 No releases found")
                
        except ResourceNotFound:
            print(f"❌ Repository {owner}/{repo} not found")
        except Exception as e:
            print(f"⚠️  Error fetching {owner}/{repo}: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Demo completed successfully!")
    
    # Additional example: Error handling demonstration
    print("\n🧪 Testing error handling with non-existent repository:")
    try:
        client.get_repo_details("thisowner", "doesnotexist12345")
    except ResourceNotFound as e:
        print(f"✅ Correctly raised ResourceNotFound: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")


if __name__ == "__main__":
    # Check if running in demo mode
    if len(sys.argv) > 1 and sys.argv[1] == "--demo":
        demo_github_connector()
    else:
        print("Usage: python main.py --demo")
        print("\nFor production use:")
        print("""
from github_connector import GitHubClient

# Initialize with token from environment
client = GitHubClient()

# Or with explicit token
# client = GitHubClient(token="your_github_token_here")

# Get repository details
repo = client.get_repo_details("octocat", "Hello-World")
print(f"Stars: {repo['stargazers_count']}")

# Get latest release
release = client.get_latest_release("octocat", "Hello-World")
if release:
    print(f"Latest version: {release['tag_name']}")
        """)