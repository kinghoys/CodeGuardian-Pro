"""
GitHub App Authentication
Handles JWT-based authentication for GitHub App installations.
"""

import os
import time
import jwt
from typing import Optional
from github import Github, GithubIntegration

class GitHubAppAuth:
    """
    Authenticate as GitHub App and get installation tokens.
    """
    
    def __init__(self, app_id: str, private_key_path: str):
        self.app_id = app_id
        self.private_key = self._load_private_key(private_key_path)
        self.integration = None
    
    def _load_private_key(self, path: str) -> str:
        """Load GitHub App private key from file"""
        if not os.path.exists(path):
            raise FileNotFoundError(f"Private key not found: {path}")
        
        with open(path, 'r') as f:
            return f.read()
    
    def get_installation_client(self, installation_id: int) -> Github:
        """
        Get authenticated GitHub client for specific installation.
        
        Args:
            installation_id: Installation ID from webhook payload
            
        Returns:
            Authenticated PyGithub client
        """
        if not self.integration:
            self.integration = GithubIntegration(self.app_id, self.private_key)
        
        # Get installation access token
        token = self.integration.get_access_token(installation_id).token
        
        return Github(token)
    
    def generate_jwt(self) -> str:
        """Generate JWT for GitHub App authentication"""
        now = int(time.time())
        payload = {
            'iat': now,
            'exp': now + (10 * 60),  # 10 minutes
            'iss': self.app_id
        }
        
        return jwt.encode(payload, self.private_key, algorithm='RS256')

if __name__ == "__main__":
    # Test
    print("GitHub App Auth - Ready for integration")
    print("Requires: GITHUB_APP_ID, GITHUB_PRIVATE_KEY_PATH in .env")
