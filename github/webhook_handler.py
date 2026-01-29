"""
GitHub Webhook Handler
Receives and validates webhook events from GitHub.
"""

import hmac
import hashlib
from typing import Dict, Optional
from fastapi import Request, HTTPException

class GitHubWebhookHandler:
    """
    Handle GitHub webhook events with signature verification.
    """
    
    def __init__(self, webhook_secret: str):
        self.webhook_secret = webhook_secret.encode('utf-8')
    
    async def handle_webhook(self, request: Request) -> Dict:
        """
        Process incoming webhook from GitHub.
        
        Returns:
            Parsed payload with event metadata
        """
        # Get headers
        signature = request.headers.get('X-Hub-Signature-256')
        event_type = request.headers.get('X-GitHub-Event')
        delivery_id = request.headers.get('X-GitHub-Delivery')
        
        if not signature or not event_type:
            raise HTTPException(400, "Missing required headers")
        
        # Get payload
        body = await request.body()
        
        # Verify signature
        if not self._verify_signature(body, signature):
            raise HTTPException(403, "Invalid signature")
        
        # Parse JSON
        payload = await request.json()
        
        return {
            'event_type': event_type,
            'delivery_id': delivery_id,
            'payload': payload
        }
    
    def _verify_signature(self, payload: bytes, signature: str) -> bool:
        """
        Verify HMAC signature from GitHub.
        
        Args:
            payload: Request body bytes
            signature: X-Hub-Signature-256 header value
            
        Returns:
            True if signature is valid
        """
        if not signature.startswith('sha256='):
            return False
        
        # Calculate expected signature
        expected = 'sha256=' + hmac.new(
            self.webhook_secret,
            payload,
            hashlib.sha256
        ).hexdigest()
        
        # Constant-time comparison
        return hmac.compare_digest(expected, signature)
    
    def should_process_pr_event(self, payload: Dict) -> bool:
        """
        Check if PR event should trigger a review.
        
        Args:
            payload: Webhook payload
            
        Returns:
            True if should process
        """
        action = payload.get('action')
        
        # Process on: opened, synchronize (new commits), reopened
        if action in ['opened', 'synchronize', 'reopened']:
            return True
        
        # Ignore: closed, labeled, assigned, etc.
        return False
    
    def extract_pr_info(self, payload: Dict) -> Dict:
        """
        Extract relevant PR information from payload.
        
        Returns:
            {
                'repo_full_name': str,
                'pr_number': int,
                'installation_id': int,
                'head_sha': str,
                'base_sha': str,
                'changed_files': int
            }
        """
        pr = payload['pull_request']
        repo = payload['repository']
        
        return {
            'repo_full_name': repo['full_name'],
            'repo_owner': repo['owner']['login'],
            'repo_name': repo['name'],
            'pr_number': pr['number'],
            'pr_title': pr['title'],
            'installation_id': payload['installation']['id'],
            'head_sha': pr['head']['sha'],
            'base_sha': pr['base']['sha'],
            'head_ref': pr['head']['ref'],
            'base_ref': pr['base']['ref'],
            'changed_files': pr.get('changed_files', 0),
            'additions': pr.get('additions', 0),
            'deletions': pr.get('deletions', 0),
            'author': pr['user']['login']
        }

if __name__ == "__main__":
    # Test
    handler = GitHubWebhookHandler("test-secret")
    print("Webhook Handler - Ready")
    print("Supports events: pull_request (opened, synchronize, reopened)")
