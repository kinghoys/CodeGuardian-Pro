"""
Issue Deduplicator
Removes overlapping issues from Semgrep and LLM to reduce noise.
"""

from typing import List, Dict, Set
import re

class IssueDeduplicator:
    """
    Deduplicate and merge issues from multiple sources.
    Reduces noise by combining similar findings.
    """
    
    def __init__(self):
        self.similarity_threshold = 0.7
    
    def deduplicate(
        self, 
        semgrep_findings: List[Dict],
        llm_issues: List[Dict],
        event_graph_vulns: List[Dict]
    ) -> Dict:
        """
        Deduplicate issues from all sources.
        
        Returns:
            {
                "unique_issues": [],
                "duplicates_removed": int,
                "merged_count": int
            }
        """
        # Convert all to common format
        all_issues = []
        
        # Semgrep findings
        for finding in semgrep_findings:
            if 'error' not in finding:
                all_issues.append({
                    "source": "semgrep",
                    "severity": self._normalize_severity(finding.get('severity', 'INFO')),
                    "line": finding.get('line', 0),
                    "type": "static-analysis",
                    "title": finding.get('message', ''),
                    "explanation": finding.get('message', ''),
                    "suggestion": "Review Semgrep documentation",
                    "fingerprint": self._create_fingerprint(
                        finding.get('line', 0),
                        finding.get('message', '')
                    )
                })
        
        # LLM issues
        for issue in llm_issues:
            all_issues.append({
                "source": "llm",
                "severity": issue.get('severity', 'Medium'),
                "line": issue.get('line', 0),
                "type": issue.get('type', 'code-quality'),
                "title": issue.get('title', ''),
                "explanation": issue.get('explanation', ''),
                "suggestion": issue.get('suggestion', ''),
                "fingerprint": self._create_fingerprint(
                    issue.get('line', 0),
                    issue.get('title', '')
                )
            })
        
        # Event graph vulnerabilities
        for vuln in event_graph_vulns:
            all_issues.append({
                "source": "event-graph",
                "severity": vuln.get('severity', 'High'),
                "line": vuln.get('source_line', 0),
                "type": "data-flow",
                "title": vuln.get('type', 'Taint Flow'),
                "explanation": vuln.get('message', ''),
                "suggestion": f"Sanitize data between line {vuln.get('source_line')} and {vuln.get('sink_line')}",
                "fingerprint": self._create_fingerprint(
                    vuln.get('source_line', 0),
                    vuln.get('message', '')
                )
            })
        
        # Remove duplicates
        unique_issues = []
        seen_fingerprints = set()
        duplicate_count = 0
        
        for issue in all_issues:
            fingerprint = issue['fingerprint']
            
            # Check if similar issue already added
            is_duplicate = False
            for seen_fp in seen_fingerprints:
                if self._are_similar(fingerprint, seen_fp):
                    is_duplicate = True
                    duplicate_count += 1
                    
                    # Merge if from different sources
                    self._merge_into_existing(unique_issues, issue, seen_fp)
                    break
            
            if not is_duplicate:
                seen_fingerprints.add(fingerprint)
                unique_issues.append(issue)
        
        # Sort by severity and line
        severity_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3, "Info": 4}
        unique_issues.sort(key=lambda x: (
            severity_order.get(x['severity'], 5),
            x['line']
        ))
        
        return {
            "unique_issues": unique_issues,
            "duplicates_removed": duplicate_count,
            "merged_count": len([i for i in unique_issues if i.get('merged_from')])
        }
    
    def _normalize_severity(self, severity: str) -> str:
        """Normalize severity levels"""
        severity_upper = severity.upper()
        mapping = {
            "ERROR": "High",
            "WARNING": "Medium",
            "INFO": "Low",
            "CRITICAL": "Critical"
        }
        return mapping.get(severity_upper, severity.title())
    
    def _create_fingerprint(self, line: int, message: str) -> str:
        """Create unique fingerprint for an issue"""
        # Normalize message (remove variable names, line numbers)
        normalized = re.sub(r'\d+', 'N', message.lower())
        normalized = re.sub(r'\b[a-z_][a-z0-9_]*\b', 'VAR', normalized)
        return f"{line}:{normalized[:50]}"
    
    def _are_similar(self, fp1: str, fp2: str) -> bool:
        """Check if two fingerprints are similar"""
        # Extract line numbers
        line1 = int(fp1.split(':')[0])
        line2 = int(fp2.split(':')[0])
        
        # Same line or adjacent lines
        if abs(line1 - line2) <= 1:
            # Check message similarity
            msg1 = fp1.split(':', 1)[1]
            msg2 = fp2.split(':', 1)[1]
            
            # Simple word overlap
            words1 = set(msg1.split())
            words2 = set(msg2.split())
            
            if not words1 or not words2:
                return False
            
            overlap = len(words1 & words2) / max(len(words1), len(words2))
            return overlap >= self.similarity_threshold
        
        return False
    
    def _merge_into_existing(self, unique_issues: List[Dict], new_issue: Dict, seen_fp: str):
        """Merge new issue into existing one"""
        for existing in unique_issues:
            if existing['fingerprint'] == seen_fp:
                # Add source info
                if 'merged_from' not in existing:
                    existing['merged_from'] = [existing['source']]
                
                if new_issue['source'] not in existing['merged_from']:
                    existing['merged_from'].append(new_issue['source'])
                
                # Enhance explanation if from LLM
                if new_issue['source'] == 'llm' and len(new_issue['explanation']) > len(existing['explanation']):
                    existing['explanation'] = new_issue['explanation']
                    existing['suggestion'] = new_issue['suggestion']
                
                # Upgrade severity if higher
                severity_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3, "Info": 4}
                if severity_order.get(new_issue['severity'], 5) < severity_order.get(existing['severity'], 5):
                    existing['severity'] = new_issue['severity']
                
                break

if __name__ == "__main__":
    # Test
    dedup = IssueDeduplicator()
    
    semgrep = [
        {"severity": "ERROR", "line": 2, "message": "SQL injection vulnerability"}
    ]
    
    llm = [
        {"severity": "Critical", "line": 2, "type": "security", "title": "SQL Injection Vulnerability",
         "explanation": "User input is not sanitized before SQL query", "suggestion": "Use parameterized queries"}
    ]
    
    event_graph = [
        {"severity": "High", "source_line": 1, "sink_line": 3, "type": "Taint Flow",
         "message": "Unsanitized input flows to SQL execution"}
    ]
    
    result = dedup.deduplicate(semgrep, llm, event_graph)
    
    print("=" * 60)
    print("Deduplicator Test")
    print("=" * 60)
    print(f"Total input issues: {len(semgrep) + len(llm) + len(event_graph)}")
    print(f"Unique issues: {len(result['unique_issues'])}")
    print(f"Duplicates removed: {result['duplicates_removed']}")
    print(f"Merged issues: {result['merged_count']}")
    print("\nUnique Issues:")
    for issue in result['unique_issues']:
        print(f"  [{issue['severity']}] Line {issue['line']}: {issue['title']}")
        if issue.get('merged_from'):
            print(f"    └─ Sources: {', '.join(issue['merged_from'])}")
