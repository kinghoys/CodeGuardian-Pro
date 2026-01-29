"""
Semgrep-based security and bug pattern analyzer.
Uses community rulesets for OWASP Top 10 and common bug patterns.
"""

import subprocess
import json
import tempfile
import os
from typing import List, Dict
from pathlib import Path

class SemgrepAnalyzer:
    def __init__(self):
        self.rulesets = [
            "p/owasp-top-ten",  # Security vulnerabilities
            "p/security-audit",  # Security best practices
            "p/python",          # Python-specific rules
            "p/javascript",      # JavaScript rules
        ]
    
    def analyze(self, code: str, language: str, file_path: str = "temp.py") -> List[Dict]:
        """
        Run Semgrep analysis on code.
        
        Args:
            code: Source code to analyze
            language: Programming language
            file_path: Virtual file path (for Semgrep context)
            
        Returns:
            List of findings with severity, line, message
        """
        # Create temporary file
        suffix = self._get_file_extension(language)
        with tempfile.NamedTemporaryFile(mode='w', suffix=suffix, delete=False, encoding='utf-8') as tmp:
            tmp.write(code)
            tmp_path = tmp.name
        
        try:
            findings = []
            
            # Run Semgrep with appropriate rulesets
            ruleset = self._select_ruleset(language)
            
            cmd = [
                "semgrep",
                "--config", ruleset,
                "--json",
                "--quiet",
                tmp_path
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=False
            )
            
            if result.stdout:
                try:
                    data = json.loads(result.stdout)
                    findings = self._parse_semgrep_output(data)
                except json.JSONDecodeError:
                    pass
            
            return findings
            
        finally:
            # Cleanup
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
    
    def _select_ruleset(self, language: str) -> str:
        """Select appropriate Semgrep ruleset for language"""
        language_rulesets = {
            'python': 'p/python',
            'javascript': 'p/javascript',
            'typescript': 'p/typescript',
            'java': 'p/java',
            'go': 'p/golang',
        }
        
        # Return language-specific + security rulesets
        base_rules = language_rulesets.get(language.lower(), 'p/security-audit')
        return f"{base_rules},p/owasp-top-ten"
    
    def _get_file_extension(self, language: str) -> str:
        """Get file extension for language"""
        extensions = {
            'python': '.py',
            'javascript': '.js',
            'typescript': '.ts',
            'java': '.java',
            'go': '.go',
            'ruby': '.rb',
            'php': '.php',
        }
        return extensions.get(language.lower(), '.txt')
    
    def _parse_semgrep_output(self, data: Dict) -> List[Dict]:
        """Parse Semgrep JSON output to standard format"""
        findings = []
        
        for result in data.get("results", []):
            findings.append({
                "tool": "Semgrep",
                "type": self._map_severity(result.get("extra", {}).get("severity", "WARNING")),
                "line": result.get("start", {}).get("line", 0),
                "message": result.get("extra", {}).get("message", "Security issue detected"),
                "code": result.get("check_id", ""),
                "severity": result.get("extra", {}).get("severity", "WARNING")
            })
        
        return findings
    
    def _map_severity(self, semgrep_severity: str) -> str:
        """Map Semgrep severity to our standard types"""
        mapping = {
            "ERROR": "error",
            "WARNING": "security",
            "INFO": "style"
        }
        return mapping.get(semgrep_severity.upper(), "warning")

if __name__ == "__main__":
    # Test
    analyzer = SemgrepAnalyzer()
    test_code = '''
import os
password = "hardcoded_password_123"
os.system("rm -rf " + user_input)
'''
    findings = analyzer.analyze(test_code, "python")
    print(json.dumps(findings, indent=2))
