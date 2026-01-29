"""
GitHub PR Comment Poster
Formats and posts inline comments and summaries on PRs.
"""

from typing import List, Dict
from github import Github
from github.PullRequest import PullRequest

class PRCommentPoster:
    """
    Post review comments on GitHub PRs.
    """
    
    def __init__(self, github_client: Github):
        self.client = github_client
    
    def post_review_comments(
        self,
        repo_full_name: str,
        pr_number: int,
        results: List[Dict],
        commit_sha: str
    ):
        """
        Post all review comments on a PR.
        
        Args:
            repo_full_name: e.g., "octocat/Hello-World"
            pr_number: PR number
            results: List of review results per file
            commit_sha: SHA of the commit to comment on
        """
        repo = self.client.get_repo(repo_full_name)
        pr = repo.get_pull(pr_number)
        
        # Collect all inline comments
        inline_comments = []
        total_issues = 0
        
        for file_result in results:
            filename = file_result['filename']
            issues = file_result.get('deduplicated_issues', [])
            changed_lines = file_result.get('changed_lines', [])
            
            for issue in issues:
                total_issues += 1
                line = issue['line']
                
                # Only comment on changed lines
                if changed_lines and line not in changed_lines:
                    continue
                
                comment_body = self._format_inline_comment(issue)
                
                inline_comments.append({
                    'path': filename,
                    'line': line,
                    'body': comment_body
                })
        
        # Post inline comments via review
        if inline_comments:
            try:
                pr.create_review(
                    commit=repo.get_commit(commit_sha),
                    body=self._format_summary_comment(results, total_issues),
                    event='COMMENT',
                    comments=[
                        {
                            'path': c['path'],
                            'line': c['line'],
                            'body': c['body']
                        } for c in inline_comments[:10]  # Limit to 10 comments
                    ]
                )
            except Exception as e:
                print(f"Error posting review: {e}")
                # Fallback: post as issue comment
                self.post_summary_comment(repo_full_name, pr_number, results, total_issues)
        else:
            # No inline comments, just post summary
            self.post_summary_comment(repo_full_name, pr_number, results, total_issues)
    
    def post_summary_comment(
        self,
        repo_full_name: str,
        pr_number: int,
        results: List[Dict],
        total_issues: int
    ):
        """Post summary comment on PR"""
        repo = self.client.get_repo(repo_full_name)
        pr = repo.get_pull(pr_number)
        
        summary = self._format_summary_comment(results, total_issues)
        pr.create_issue_comment(summary)
    
    def _format_inline_comment(self, issue: Dict) -> str:
        """
        Format a single issue as inline comment.
        
        Returns:
            Markdown formatted comment
        """
        severity_emoji = {
            "Critical": "🔴",
            "High": "🟠",
            "Medium": "🟡",
            "Low": "🔵",
            "Info": "⚪"
        }.get(issue['severity'], "⚪")
        
        comment = f"""**{severity_emoji} {issue['severity']}: {issue['title']}**

{issue['explanation']}

**Suggestion**: {issue['suggestion']}
"""
        
        # Add source attribution
        if issue.get('merged_from'):
            sources = ', '.join(issue['merged_from'])
            comment += f"\n---\n📊 *Detected by: {sources}*"
        else:
            comment += f"\n---\n📊 *Source: {issue['source']}*"
        
        # Add confidence if available
        if issue.get('confidence'):
            comment += f" | *Confidence: {issue['confidence']:.0f}%*"
        
        return comment
    
    def _format_summary_comment(self, results: List[Dict], total_issues: int) -> str:
        """Format summary comment for PR"""
        
        # Count by severity
        severity_counts = {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
        
        for file_result in results:
            for issue in file_result.get('deduplicated_issues', []):
                severity = issue.get('severity', 'Low')
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Determine overall status
        if severity_counts["Critical"] > 0:
            status_emoji = "❌"
            status_text = "**Action Required**"
        elif severity_counts["High"] > 0:
            status_emoji = "⚠️"
            status_text = "**Review Recommended**"
        else:
            status_emoji = "✅"
            status_text = "**Looks Good**"
        
        summary = f"""## {status_emoji} CodeGuardian Pro Review

{status_text}

**Files Reviewed**: {len(results)}  
**Issues Found**: {total_issues}

"""
        
        # Add severity breakdown
        if total_issues > 0:
            summary += "### Issue Breakdown\n"
            if severity_counts["Critical"] > 0:
                summary += f"- 🔴 **Critical**: {severity_counts['Critical']}\n"
            if severity_counts["High"] > 0:
                summary += f"- 🟠 **High**: {severity_counts['High']}\n"
            if severity_counts["Medium"] > 0:
                summary += f"- 🟡 **Medium**: {severity_counts['Medium']}\n"
            if severity_counts["Low"] > 0:
                summary += f"- 🔵 **Low**: {severity_counts['Low']}\n"
            
            summary += "\n"
        
        # Add file-specific issues
        if total_issues > 0:
            summary += "### Files with Issues\n"
            for file_result in results:
                issues = file_result.get('deduplicated_issues', [])
                if issues:
                    critical_in_file = sum(1 for i in issues if i.get('severity') == 'Critical')
                    summary += f"- `{file_result['filename']}` ({len(issues)} issue{'s' if len(issues) > 1 else ''})"
                    if critical_in_file > 0:
                        summary += f" - **{critical_in_file} Critical** ⚠️"
                    summary += "\n"
        
        summary += "\n---\n"
        summary += "*Powered by [CodeGuardian Pro](https://github.com/yourusername/codeguardian) • "
        summary += "Multi-LLM Analysis • Event Graph Security*\n"
        
        return summary

if __name__ == "__main__":
    print("Comment Poster - Ready")
    print("Supports: Inline comments + Summary comments")
