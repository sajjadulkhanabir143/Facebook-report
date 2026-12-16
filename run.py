#!/usr/bin/env python3
"""
Facebook Report Tool - Complete Edition
Token + Target Input + Report Engine
"""

import re
import os
import time
import requests
from termcolor import colored
from urllib.parse import urlparse, parse_qs


class FBReportTool:
    def __init__(self):
        self.session = requests.Session()
        self.token = None
        self.targets = []
        self.reported = 0
        self.failed = 0

        # Load saved token if exists
        if os.path.exists("token.txt"):
            with open("token.txt", "r") as f:
                self.token = f.read().strip()
            print(colored(f"✓ Token loaded from file", 'green'))

    # ─── Token Management ──────────────────────
    def set_token(self):
        print(colored("\n── Token Setup ──", 'yellow', attrs=['bold']))

        if self.token:
            overwrite = input(colored(
                "Token already exists. Replace? (y/n): ", 'white'
            ))
            if overwrite.lower() != 'y':
                return

        print("  [1] Paste token manually")
        print("  [2] Login with email/password")
        choice = input(colored("Choice: ", 'white'))

        if choice == "1":
            self.token = input(colored("Token: ", 'white')).strip()
        else:
            email = input(colored("Email: ", 'white'))
            password = input(colored("Password: ", 'white'))
            self.token = self._login_get_token(email, password)

        if self.token:
            # Validate
            check = requests.get(
                f"https://graph.facebook.com/me?access_token={self.token}"
            )
            data = check.json()
            if "name" in data:
                print(colored(
                    f"✓ Token valid! User: {data['name']}", 'green'
                ))
                # Save for reuse
                with open("token.txt", "w") as f:
                    f.write(self.token)
            else:
                print(colored(f"✗ Invalid token!", 'red'))
                self.token = None

    def _login_get_token(self, email, password):
        """Login and extract access token"""
        url = "https://graph.facebook.com/oauth/access_token"
        params = {
            "client_id": "1400865273459466",  # Facebook Android App ID
            "grant_type": "password",
            "email": email,
            "password": password
        }

        try:
            response = requests.get(url, params=params)
            data = response.json()
            return data.get("access_token")
        except:
            return None

    # ─── Target Parser ─────────────────────────
    def parse_target(self, target):
        """Auto-detect: URL / ID / Username"""
        if not target:
            return None

        if "facebook.com/" in target or target.startswith("http"):
            # Extract from URL
            match = re.search(r'facebook\.com/([^/?&]+)', target)
            if match and match.group(1) not in ['profile.php', 'pages']:
                return {"type": "username", "value": match.group(1)}

            if "profile.php?id=" in target:
                parsed = urlparse(target)
                params = parse_qs(parsed.query)
                if 'id' in params:
                    return {"type": "id", "value": params['id'][0]}

        elif target.isdigit():
            return {"type": "id", "value": target}

        else:
            return {"type": "username", "value": target}

    def load_targets(self):
        """Target input menu"""
        print(colored("\n── Target Input ──", 'yellow', attrs=['bold']))
        print(colored("  [1]", 'green'), "Single account")
        print(colored("  [2]", 'green'), "Multiple (comma separated)")
        print(colored("  [3]", 'green'), "Import from file")
        print(colored("  [4]", 'green'), "Mixed (URL+ID+Username)")

        choice = input(colored("Choice: ", 'white'))

        if choice == "1":
            t = self.parse_target(input(colored("Target: ", 'white')))
            self.targets = [t] if t else []

        elif choice == "2":
            raw = input(colored("Targets (comma separated): ", 'white'))
            self.targets = []
            for item in raw.split(","):
                parsed = self.parse_target(item.strip())
                if parsed:
                    self.targets.append(parsed)

        elif choice == "3":
            path = input(colored("File path: ", 'white'))
            self.targets = []
            if os.path.exists(path):
                with open(path, 'r') as f:
                    for line in f:
                        parsed = self.parse_target(line.strip())
                        if parsed:
                            self.targets.append(parsed)
                print(colored(
                    f"Loaded {len(self.targets)} targets", 'green'
                ))
            else:
                print(colored("File not found!", 'red'))

        elif choice == "4":
            self.targets = []
            print(colored("Enter targets (type 'done' to finish):", 'yellow'))
            while True:
                entry = input(colored("> ", 'white'))
                if entry.lower() == 'done':
                    break
                for item in entry.split(","):
                    parsed = self.parse_target(item.strip())
                    if parsed:
                        self.targets.append(parsed)

    # ─── Report Engine ─────────────────────────
    def send_report(self, target, reason):
        """Single report পাঠানো"""
        t_value = target["value"]
        t_type = target["type"]

        # Graph API endpoint
        url = f"https://graph.facebook.com/v18.0/{t_value}"

        params = {
            "access_token": self.token,
            "report_reason": reason
        }

        try:
            response = self.session.post(url, params=params)
            result = response.json()

            if response.status_code == 200 and "error" not in result:
                self.reported += 1
                print(colored(
                    f"  ✓ Reported [{t_type}] {t_value}", 'green'
                ))
                return True
            else:
                error_msg = result.get("error", {}).get("message", "Unknown")
                self.failed += 1
                print(colored(
                    f"  ✗ Failed [{t_type}] {t_value}: {error_msg}", 'red'
                ))
                return False

        except Exception as e:
            self.failed += 1
            print(colored(f"  ✗ Error: {e}", 'red'))
            return False

    def bulk_report(self, reason):
        """Bulk report with delay"""
        total = len(self.targets)
        print(colored(f"\n{'='*40}", 'cyan'))
        print(colored(f"Reporting {total} accounts", 'yellow', attrs=['bold']))
        print(colored(f"Reason: {reason}", 'yellow'))
        print(colored(f"{'='*40}\n", 'cyan'))

        for i, target in enumerate(self.targets, 1):
            print(colored(f"[{i}/{total}]", 'magenta', attrs=['bold']), end=" ")
            self.send_report(target, reason)
            time.sleep(2)  # Rate limit এড়াতে delay

        # Summary
        print(colored(f"\n{'='*40}", 'cyan'))
        print(colored("SUMMARY:", 'yellow', attrs=['bold']))
        print(colored(f"  ✓ Reported: {self.reported}", 'green'))
        print(colored(f"  ✗ Failed:   {self.failed}", 'red'))
        print(colored(f"{'='*40}", 'cyan'))

    # ─── Main Menu ─────────────────────────────
    def run(self):
        print(colored("""
╔══════════════════════════════════════════╗
║   Facebook Report Tool v3.0              ║
║   Author: HackerGPT | For Termux         ║
╚══════════════════════════════════════════╝
        """, 'cyan'))

        # Step 1: Token setup
        self.set_token()

        if not self.token:
            print(colored("Token required! Exiting...", 'red'))
            return

        # Step 2: Load targets
        self.load_targets()

        if not self.targets:
            print(colored("No targets! Exiting...", 'red'))
            return

        # Show targets
        print(colored(f"\n── Targets ({len(self.targets)}) ──", 'yellow'))
        for t in self.targets:
            print(colored(
                f"  [{t['type']}] {t['value']}", 'white'
            ))

        # Step 3: Select reason
        reasons = {
            "1": "spam",
            "2": "fake_account",
            "3": "harassment",
            "4": "hate_speech",
            "5": "impersonation"
        }

        print(colored("\n── Report Reason ──", 'yellow', attrs=['bold']))
        for key, value in reasons.items():
            print(colored(f"  [{key}]", 'green'), value)

        choice = input(colored("Reason: ", 'white'))
        reason = reasons.get(choice, "spam")

        # Step 4: Confirm & Report
        confirm = input(colored(
            f"\nSend {len(self.targets)} reports as '{reason}'? (y/n): ",
            'yellow', attrs=['bold']
        ))

        if confirm.lower() == 'y':
            self.bulk_report(reason)
        else:
            print(colored("Cancelled.", 'red'))


# ─── Entry Point ────────────────────────────────────────
if __name__ == "__main__":
    tool = FBReportTool()
    tool.run()
