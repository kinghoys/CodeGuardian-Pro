"""
FastAPI Application - GitHub Webhook Integration
Main API server for CodeGuardian Pro with GitHub App support.
"""

import os
import sys
from fastapi import FastAPI, Request, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from github.webhook_handler import GitHubWebhookHandler
from github.auth import GitHubAppAuth
from github.pr_reviewer import PRReviewer
from github.comment_poster import PRCommentPoster
from github.status_updater import StatusUpdater
from orchestrator import ReviewOrchestrator

load_dotenv()

app = FastAPI(
    title="CodeGuardian Pro API",
    description="AI-Powered Code Review System with GitHub Integration",
    version="2.0.0"
)

# Initialize GitHub components
webhook_handler = GitHubWebhookHandler(
    webhook_secret=os.getenv("GITHUB_WEBHOOK_SECRET", "dev-secret")
)

github_auth = GitHubAppAuth(
    app_id=os.getenv("GITHUB_APP_ID", ""),
    private_key_path=os.getenv("GITHUB_PRIVATE_KEY_PATH", "")
) if os.getenv("GITHUB_APP_ID") else None

orchestrator = ReviewOrchestrator()


# Background task function
def review_pr_task(pr_info: dict):
    """Background task to review PR and post comments"""
    try:
        if not github_auth:
            print("GitHub App not configured")
            return
        
        # Get authenticated client
        client = github_auth.get_installation_client(pr_info['installation_id'])
        
        # Fetch PR files
        pr_reviewer = PRReviewer(client)
        files = pr_reviewer.get_pr_files(
            pr_info['repo_full_name'],
            pr_info['pr_number']
        )
        
        print(f"Reviewing {len(files)} files in PR #{pr_info['pr_number']}")
        
        # Review each file
        results = []
        for file in files:
            print(f"  - Reviewing {file['filename']}")
            result = orchestrator.review_code(file['content'], file['filename'])
            
            # Get changed lines from patch
            changed_lines = pr_reviewer.get_changed_lines(file.get('patch', ''))
            
            results.append({
                'filename': file['filename'],
                'deduplicated_issues': result.get('deduplicated_issues', []),
                'changed_lines': changed_lines,
                'total_issues': result.get('total_issues', 0)
            })
        
        # Post comments
        comment_poster = PRCommentPoster(client)
        comment_poster.post_review_comments(
            pr_info['repo_full_name'],
            pr_info['pr_number'],
            results,
            pr_info['head_sha']
        )
        
        # Update commit status
        status_updater = StatusUpdater(client)
        status_updater.update_commit_status(
            pr_info['repo_full_name'],
            pr_info['head_sha'],
            results
        )
        
        print(f"✅ Review complete for PR #{pr_info['pr_number']}")
        
    except Exception as e:
        print(f"Error reviewing PR: {e}")
        import traceback
        traceback.print_exc()


@app.get("/")
def root():
    """Health check endpoint"""
    return {
        "service": "CodeGuardian Pro",
        "version": "2.0.0",
        "status": "healthy",
        "github_app_configured": github_auth is not None
    }


@app.post("/github/webhook")
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    """
    Receive GitHub webhook events.
    Returns 202 Accepted immediately and processes in background.
    """
    try:
        # Parse webhook
        webhook_data = await webhook_handler.handle_webhook(request)
        event_type = webhook_data['event_type']
        payload = webhook_data['payload']
        
        # Only process pull_request events
        if event_type != 'pull_request':
            return {"message": f"Event {event_type} ignored"}
        
        # Check if we should process this action
        if not webhook_handler.should_process_pr_event(payload):
            return {"message": f"Action {payload.get('action')} ignored"}
        
        # Extract PR info
        pr_info = webhook_handler.extract_pr_info(payload)
        
        # Queue background task
        background_tasks.add_task(review_pr_task, pr_info)
        
        return JSONResponse(
            status_code=202,
            content={
                "message": "Review queued",
                "pr_number": pr_info['pr_number'],
                "repo": pr_info['repo_full_name']
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Internal error: {str(e)}")


@app.post("/api/review")
async def manual_review(request: Request):
    """
    Manual review endpoint (for testing).
    
    Body:
    {
        "code": "...",
        "filename": "example.py"
    }
    """
    data = await request.json()
    code = data.get('code')
    filename = data.get('filename', 'code.py')
    
    if not code:
        raise HTTPException(400, "Missing 'code' field")
    
    result = orchestrator.review_code(code, filename)
    return result


@app.get("/health")
def health():
    """Detailed health check"""
    return {
        "api": "healthy",
        "github_app": "configured" if github_auth else "not configured",
        "orchestrator": "ready",
        "version": "2.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("API_PORT", "8000"))
    
    print("=" * 60)
    print("CodeGuardian Pro API Server")
    print("=" * 60)
    print(f"Version: 2.0.0")
    print(f"GitHub App: {'Configured' if github_auth else 'Not configured'}")
    print(f"Port: {port}")
    print("=" * 60)
    
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )
