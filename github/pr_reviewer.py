"""
PR Reviewer
Fetches PR files and coordinates review process.
"""

from typing import List, Dict
from github import Github
from github.PullRequest import PullRequest

class PRReviewer:
    """
    Handles PR file fetching and review coordination.
    """
    
    # File extensions we can review
    SUPPORTED_EXTENSIONS = {
        '.py', '.js', '.ts', '.tsx', '.jsx',
        '.java', '.go', '.rb', '.php', '.cs',
        '.cpp', '.hpp', '.c', '.h'
    }
    
    # Skip these files
    SKIP_PATTERNS = {
        'package-lock.json',
        'yarn.lock',
        'requirements.txt',
        '.min.js',
        '.bundle.js'
    }
    
    def __init__(self, github_client: Github):
        self.client = github_client
    
    def get_pr_files(self, repo_full_name: str, pr_number: int) -> List[Dict]:
        """
        Fetch files changed in PR.
        
        Returns:
            List of file dicts with content and metadata
        """
        repo = self.client.get_repo(repo_full_name)
        pr = repo.get_pull(pr_number)
        
        files = []
        for file in pr.get_files():
            # Skip if not reviewable
            if not self._should_review_file(file.filename):
                continue
            
            # Skip deleted files
            if file.status == 'removed':
                continue
            
            # Skip large files (>100KB)
            if file.changes > 1000:
                continue
            
            # Get file content
            try:
                content = repo.get_contents(file.filename, ref=pr.head.sha)
                file_content = content.decoded_content.decode('utf-8')
            except Exception as e:
                print(f"Error fetching {file.filename}: {e}")
                continue
            
            files.append({
                'filename': file.filename,
                'content': file_content,
                'status': file.status,
                'additions': file.additions,
                'deletions': file.deletions,
                'changes': file.changes,
                'patch': file.patch if hasattr(file, 'patch') else None
            })
        
        return files
    
    def _should_review_file(self, filename: str) -> bool:
        """Check if file should be reviewed"""
        # Check skip patterns
        for pattern in self.SKIP_PATTERNS:
            if pattern in filename:
                return False
        
        # Check supported extensions
        for ext in self.SUPPORTED_EXTENSIONS:
            if filename.endswith(ext):
                return True
        
        return False
    
    def get_changed_lines(self, patch: str) -> List[int]:
        """
        Extract line numbers that changed in the patch.
        
        Args:
            patch: Git diff patch string
            
        Returns:
            List of line numbers (in new file)
        """
        if not patch:
            return []
        
        changed_lines = []
        current_line = 0
        
        for line in patch.split('\n'):
            if line.startswith('@@'):
                # Parse @@ -old +new @@ format
                parts = line.split('+')[1].split('@@')[0].strip()
                start = int(parts.split(',')[0])
                current_line = start
            elif line.startswith('+') and not line.startswith('+++'):
                # Addition line
                changed_lines.append(current_line)
                current_line += 1
            elif not line.startswith('-'):
                # Context line
                current_line += 1
        
        return changed_lines

if __name__ == "__main__":
    print("PR Reviewer - Ready")
    print(f"Supports: {len(PRReviewer.SUPPORTED_EXTENSIONS)} file types")
