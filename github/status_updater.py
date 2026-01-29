"""
GitHub Commit Status Updater
Updates commit check status based on review results.
"""

from typing import List, Dict
from github import Github

class StatusUpdater:
    """
    Update GitHub commit status checks.
    """
    
    def __init__(self, github_client: Github):
        self.client = github_client
    
    def update_commit_status(
        self,
        repo_full_name: str,
        commit_sha: str,
        results: List[Dict]
    ):
        """
        Update commit status based on review results.
        
        Args:
            repo_full_name: e.g., "octocat/Hello-World"
            commit_sha: Commit SHA to update
            results: Review results
        """
        repo = self.client.get_repo(repo_full_name)
        commit = repo.get_commit(commit_sha)
        
        # Count issues by severity
        critical_count = 0
        high_count = 0
        medium_count = 0
        total_issues = 0
        
        for file_result in results:
            for issue in file_result.get('deduplicated_issues', []):
                total_issues += 1
                severity = issue.get('severity', 'Low')
                if severity == 'Critical':
                    critical_count += 1
                elif severity == 'High':
                    high_count += 1
                elif severity == 'Medium':
                    medium_count += 1
        
        # Determine status
        if critical_count > 0:
            state = "failure"
            description = f"❌ {critical_count} critical issue(s) found"
        elif high_count > 0:
            state = "neutral"
            description = f"⚠️ {high_count} high severity issue(s)"
        elif medium_count > 0:
            state = "success"
            description = f"✅ {medium_count} medium issue(s), no critical"
        else:
            state = "success"
            description = "✅ No critical issues detected"
        
        # Add total count
        if total_issues > 0:
            description += f" ({total_issues} total)"
        
        # Create status
        try:
            commit.create_status(
                state=state,
                description=description[:140],  # Max 140 chars
                context="CodeGuardian Pro",
                target_url="https://github.com/yourusername/codeguardian"  # TODO: link to results
            )
        except Exception as e:
            print(f"Error updating status: {e}")

if __name__ == "__main__":
    print("Status Updater - Ready")
    print("States: success (✅) | neutral (⚠️) | failure (❌)")
