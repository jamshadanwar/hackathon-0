"""
Security Module - Gold Tier

Security utilities for:
- Credential scanning
- Secret detection
- Permission auditing
- Security scanning

Usage:
    python src/utils/security.py --scan
"""

import os
import re
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()


class SecurityScanner:
    """Scan for security issues and credential leaks."""

    # Patterns for sensitive data
    PATTERNS = {
        "api_key": re.compile(r'(?:api[_-]?key|apikey)\s*[=:]\s*["\']?([A-Za-z0-9_\-]{20,})["\']?', re.IGNORECASE),
        "password": re.compile(r'(?:password|passwd|pwd)\s*[=:]\s*["\']?([^\s"\']{8,})["\']?', re.IGNORECASE),
        "secret": re.compile(r'(?:secret|private[_-]?key)\s*[=:]\s*["\']?([A-Za-z0-9_\-]{20,})["\']?', re.IGNORECASE),
        "token": re.compile(r'(?:token|auth[_-]?token|access[_-]?token)\s*[=:]\s*["\']?([A-Za-z0-9_\-\.]{20,})["\']?', re.IGNORECASE),
        "aws_key": re.compile(r'(?:AKIA|ABIA|ACCA|ASIA)[0-9A-Z]{16}', re.IGNORECASE),
        "aws_secret": re.compile(r'[A-Za-z0-9/+=]{40}', re.IGNORECASE),
        "github_token": re.compile(r'gh[pousr]_[A-Za-z0-9_]{36,}', re.IGNORECASE),
        "google_api": re.compile(r'AIza[0-9A-Za-z\-_]{35}', re.IGNORECASE),
        "slack_token": re.compile(r'xox[baprs]-[0-9]{10,13}-[0-9]{10,13}-[a-zA-Z0-9]{24}', re.IGNORECASE),
        "private_key": re.compile(r'-----BEGIN (?:RSA |EC |DSA )?PRIVATE KEY-----', re.IGNORECASE),
    }

    def __init__(self, vault_path: Optional[str] = None):
        """
        Initialize security scanner.
        
        Args:
            vault_path: Path to vault to scan
        """
        self.vault_path = Path(vault_path) if vault_path else Path(__file__).parent.parent / "vault"
        self.logs_path = self.vault_path / "Logs"
        self.logs_path.mkdir(parents=True, exist_ok=True)

    def scan_file(self, file_path: Path) -> List[Dict[str, Any]]:
        """
        Scan a single file for sensitive data.
        
        Args:
            file_path: Path to file to scan
        
        Returns:
            List of findings
        """
        findings = []
        
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            return [{
                "file": str(file_path),
                "severity": "error",
                "issue": f"Could not read file: {e}",
            }]
        
        # Skip .env files (expected to have credentials)
        if file_path.name == ".env":
            return []
        
        # Check for each pattern
        for pattern_name, pattern in self.PATTERNS.items():
            matches = pattern.findall(content)
            if matches:
                findings.append({
                    "file": str(file_path),
                    "line": content[:content.find(matches[0])].count("\n") + 1,
                    "severity": self._get_severity(pattern_name),
                    "type": pattern_name,
                    "issue": f"Potential {pattern_name.replace('_', ' ')} detected",
                    "remediation": self._get_remediation(pattern_name),
                })
        
        return findings

    def _get_severity(self, pattern_name: str) -> str:
        """Get severity level for pattern."""
        high_severity = ["private_key", "aws_key", "aws_secret", "password"]
        medium_severity = ["api_key", "secret", "token", "github_token", "google_api"]
        
        if pattern_name in high_severity:
            return "high"
        elif pattern_name in medium_severity:
            return "medium"
        return "low"

    def _get_remediation(self, pattern_name: str) -> str:
        """Get remediation advice for pattern."""
        remediations = {
            "api_key": "Move to environment variable or secure credential manager",
            "password": "Never store passwords in code. Use environment variables.",
            "secret": "Move to environment variable or secure credential manager",
            "token": "Use secure token storage, rotate if exposed",
            "aws_key": "IMMEDIATE: Rotate AWS keys, use IAM roles instead",
            "aws_secret": "IMMEDIATE: Rotate AWS secrets, use IAM roles instead",
            "github_token": "Rotate GitHub token, use GitHub Actions secrets",
            "google_api": "Rotate API key, restrict usage in Google Cloud Console",
            "slack_token": "Rotate Slack token, use Slack app credentials",
            "private_key": "IMMEDIATE: Rotate key, store in secure key management system",
        }
        return remediations.get(pattern_name, "Review and secure if sensitive")

    def scan_directory(self, directory: Optional[Path] = None) -> List[Dict[str, Any]]:
        """
        Scan directory for security issues.
        
        Args:
            directory: Directory to scan (default: vault)
        
        Returns:
            List of all findings
        """
        if directory is None:
            directory = self.vault_path
        
        all_findings = []
        
        # File extensions to scan
        extensions = {".md", ".txt", ".py", ".js", ".ts", ".json", ".yaml", ".yml", ".env", ".bat", ".sh"}
        
        # Files to skip
        skip_files = {".gitignore", "package-lock.json", "yarn.lock", "requirements.txt"}
        
        for file_path in directory.rglob("*"):
            if file_path.is_file():
                # Check extension
                if file_path.suffix.lower() not in extensions:
                    continue
                
                # Skip certain files
                if file_path.name in skip_files:
                    continue
                
                # Skip hidden directories
                if ".git" in str(file_path) or "__pycache__" in str(file_path):
                    continue
                
                # Scan file
                findings = self.scan_file(file_path)
                all_findings.extend(findings)
        
        return all_findings

    def generate_report(self, findings: List[Dict[str, Any]]) -> str:
        """
        Generate security scan report.
        
        Args:
            findings: List of security findings
        
        Returns:
            Markdown report
        """
        report = f"""# Security Scan Report

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}  
**Scanned:** {self.vault_path}

---

## Summary

| Severity | Count |
|----------|-------|
| High | {sum(1 for f in findings if f.get('severity') == 'high')} |
| Medium | {sum(1 for f in findings if f.get('severity') == 'medium')} |
| Low | {sum(1 for f in findings if f.get('severity') == 'low')} |
| **Total** | **{len(findings)}** |

---

## Findings

"""
        if not findings:
            report += "✅ **No security issues found!**\n"
        else:
            # Group by severity
            for severity in ["high", "medium", "low"]:
                severity_findings = [f for f in findings if f.get("severity") == severity]
                
                if severity_findings:
                    report += f"\n### {severity.upper()} Severity\n\n"
                    
                    for finding in severity_findings:
                        report += f"- **{finding['type']}** in `{finding['file']}`\n"
                        report += f"  - Issue: {finding['issue']}\n"
                        report += f"  - Remediation: {finding['remediation']}\n\n"
        
        report += f"""
---

## Recommendations

1. **Never commit .env files** - Add to .gitignore
2. **Use environment variables** for all credentials
3. **Rotate exposed credentials** immediately
4. **Use secret management** tools (e.g., Azure Key Vault, AWS Secrets Manager)
5. **Enable credential scanning** in CI/CD pipeline

---

*Generated by AI Employee Security Scanner - Gold Tier*
"""
        
        return report

    def save_report(self, report: str, findings: List[Dict[str, Any]]) -> Path:
        """Save security report."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = self.logs_path / f"security_scan_{timestamp}.md"
        
        # Save markdown report
        report_path.write_text(report, encoding="utf-8")
        
        # Save JSON findings
        json_path = self.logs_path / f"security_scan_{timestamp}.json"
        json_path.write_text(json.dumps(findings, indent=2), encoding="utf-8")
        
        print(f"✓ Report saved: {report_path}")
        print(f"✓ Findings saved: {json_path}")
        
        return report_path

    def run(self, save: bool = True) -> Dict[str, Any]:
        """
        Run full security scan.
        
        Args:
            save: Whether to save report
        
        Returns:
            Scan results
        """
        print(f"\n{'='*60}")
        print(" SECURITY SCAN - Gold Tier")
        print('='*60)
        print(f"\n🔍 Scanning: {self.vault_path}")
        
        findings = self.scan_directory()
        
        print(f"📊 Findings: {len(findings)} issues found")
        
        if findings:
            high_count = sum(1 for f in findings if f.get("severity") == "high")
            if high_count > 0:
                print(f"⚠️  HIGH SEVERITY: {high_count} issues require immediate attention!")
        
        report = self.generate_report(findings)
        
        if save:
            self.save_report(report, findings)
        
        print("\n" + "="*60)
        print(" SCAN COMPLETE")
        print("="*60)
        
        return {
            "success": True,
            "findings_count": len(findings),
            "high_severity": sum(1 for f in findings if f.get("severity") == "high"),
            "medium_severity": sum(1 for f in findings if f.get("severity") == "medium"),
            "low_severity": sum(1 for f in findings if f.get("severity") == "low"),
            "findings": findings,
        }


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Security Scanner")
    parser.add_argument("--scan", action="store_true", help="Run security scan")
    parser.add_argument("--file", type=str, help="Scan specific file")
    parser.add_argument("--vault", type=str, help="Path to vault")
    parser.add_argument("--no-save", action="store_true", help="Don't save report")
    
    args = parser.parse_args()
    
    scanner = SecurityScanner(vault_path=args.vault)
    
    if args.file:
        # Scan single file
        file_path = Path(args.file)
        findings = scanner.scan_file(file_path)
        print(f"\nScan results for {file_path}:")
        for finding in findings:
            print(f"  [{finding['severity'].upper()}] {finding['issue']}")
        print(f"\nTotal: {len(findings)} issues")
    elif args.scan:
        # Full scan
        scanner.run(save=not args.no_save)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
