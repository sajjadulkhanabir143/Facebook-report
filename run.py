#!/usr/bin/env python3
"""
Facebook Account Report Tool
Options: Username | URL | User ID | File Import
"""

import re
import os
import time
import argparse
from urllib.parse import urlparse, parse_qs
from termcolor import colored

# ─── Banner ─────────────────────────────────────────────
BANNER = """
╔══════════════════════════════════════╗
║   Facebook Account Report Tool v2.0  ║
║   Made for Termux & Linux            ║
╚══════════════════════════════════════╝
"""

# ─── Input Options Menu ─────────────────────────────────
def show_menu():
    print(colored(BANNER, 'cyan'))
    print(colored("Select Input Option:", 'yellow', attrs=['bold']))
    print(colored("  [1]", 'green'), "Single Account")
    print(colored("  [2]", 'green'), "Multiple Accounts (comma separated)")
    print(colored("  [3]", 'green'), "Import from File (.txt)")
    print(colored("  [4]", 'green'), "Profile URL List")
    print(colored("  [5]", 'green'), "Mixed Input (URL + ID + Username)")
    print()

# ─── Extractor Functions ────────────────────────────────
def extract_from_url(url):
    """Extract username or ID from Facebook URL"""
    if "facebook.com/" in url:
        match = re.search(r'facebook\.com/([^/?&]+)', url)
        if match and match.group(1) not in ['profile.php', 'pages', 'groups']:
            return colored(f"Username: {match.group(1)}", 'green')

    if "profile.php?id=" in url:
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        if 'id' in params:
            return colored(f"User ID: {params['id'][0]}", 'green')

    return None

def is_url(text):
    return text.startswith("http") or "facebook.com" in text

def is_numeric(text):
    return text.isdigit()

# ─── Input Handlers ─────────────────────────────────────
def get_single_account():
    print(colored("\n[Single Account Mode]", 'blue', attrs=['bold']))
    target = input(colored("Enter Username/ID/URL: ", 'white'))
    return parse_target(target)

def get_multiple_accounts():
    print(colored("\n[Multiple Accounts Mode]", 'blue', attrs=['bold']))
    print(colored("Separate with commas (,)", 'yellow'))
    raw = input(colored("Enter accounts: ", 'white'))
    targets = [t.strip() for t in raw.split(",")]
    return [parse_target(t) for t in targets if parse_target(t)]

def get_from_file():
    print(colored("\n[File Import Mode]", 'blue', attrs=['bold']))
    filepath = input(colored("Enter file path: ", 'white'))

    if not os.path.exists(filepath):
        print(colored(f"File not found: {filepath}", 'red'))
        return []

    with open(filepath, 'r') as f:
        lines = [line.strip() for line in f if line.strip()]

    print(colored(f"Loaded {len(lines)} entries from file", 'green'))
    results = []
    for line in lines:
        parsed = parse_target(line)
        if parsed:
            results.append(parsed)

    return results

def get_url_list():
    print(colored("\n[URL List Mode]", 'blue', attrs=['bold']))
    print(colored("Enter Facebook profile URLs", 'yellow'))
    print(colored("One URL per line (type 'done' to finish)", 'yellow'))

    urls = []
    while True:
        url = input(colored("URL: ", 'white'))
        if url.lower() == 'done':
            break
        parsed = extract_from_url(url)
        if parsed:
            print(parsed)
            urls.append(url)
        else:
            print(colored(f"Invalid URL: {url}", 'red'))

    return urls

def get_mixed_input():
    print(colored("\n[Mixed Input Mode]", 'blue', attrs=['bold']))
    print(colored("Accepts: Username, ID, or URL", 'yellow'))
    print(colored("Separate with commas or enter one per line", 'yellow'))
    print(colored("Type 'done' to finish\n", 'yellow'))

    targets = []
    while True:
        entry = input(colored("Input: ", 'white'))
        if entry.lower() == 'done':
            break
        # Support comma separated too
        for item in entry.split(","):
            item = item.strip()
            if item:
                parsed = parse_target(item)
                if parsed:
                    targets.append(parsed)

    return targets

# ─── Target Parser ──────────────────────────────────────
def parse_target(target):
    """Auto-detect input type and return parsed target"""
    if not target:
        return None

    if is_url(target):
        result = extract_from_url(target)
        if result:
            print(colored(f"  ✓ URL detected → {result}", 'green'))
            return {"type": "url", "value": target}
        else:
            print(colored(f"  ✗ Could not parse URL: {target}", 'red'))
            return None

    elif is_numeric(target):
        print(colored(f"  ✓ User ID detected → {target}", 'green'))
        return {"type": "id", "value": target}

    else:
        print(colored(f"  ✓ Username detected → {target}", 'green'))
        return {"type": "username", "value": target}

# ─── Report Reasons ─────────────────────────────────────
def select_reason():
    reasons = {
        "1": "Spam",
        "2": "Fake Account",
        "3": "Harassment",
        "4": "Hate Speech",
        "5": "Impersonation",
        "6": "Other"
    }

    print(colored("\nSelect Report Reason:", 'yellow', attrs=['bold']))
    for key, value in reasons.items():
        print(colored(f"  [{key}]", 'green'), value)

    choice = input(colored("Reason: ", 'white'))
    return reasons.get(choice, "Other")

# ─── Report Engine ──────────────────────────────────────
class ReportEngine:
    def __init__(self):
        self.reported = 0
        self.failed = 0

    def report(self, target, reason):
        """Send report for a single target"""
        t_type = target["type"]
        t_value = target["value"]

        print(colored(
            f"  Reporting [{t_type}] {t_value} → Reason: {reason}",
            'cyan'
        ))

        # Placeholder — replace with actual API call
        success = True  # Simulate success

        if success:
            self.reported += 1
            print(colored(f"  ✓ Reported successfully", 'green'))
        else:
            self.failed += 1
            print(colored(f"  ✗ Failed to report", 'red'))

    def bulk_report(self, targets, reason):
        """Report multiple accounts with delay"""
        total = len(targets)
        print(colored(f"\nStarting bulk report: {total} accounts", 'yellow', attrs=['bold']))
        print(colored(f"Reason: {reason}", 'yellow'))
        print(colored("-" * 40, 'cyan'))

        for i, target in enumerate(targets, 1):
            print(colored(f"\n[{i}/{total}]", 'magenta', attrs=['bold']))
            self.report(target, reason)
            time.sleep(2)  # Delay between reports

        self.summary()

    def summary(self):
        print(colored("\n" + "=" * 40, 'cyan'))
        print(colored("Report Summary:", 'yellow', attrs=['bold']))
        print(colored(f"  ✓ Reported: {self.reported}", 'green'))
        print(colored(f"  ✗ Failed:   {self.failed}", 'red'))
        print(colored("=" * 40, 'cyan'))

# ─── Main Function ──────────────────────────────────────
def main():
    show_menu()
    choice = input(colored("Choose option [1-5]: ", 'white', attrs=['bold']))

    # Get targets based on option
    if choice == "1":
        target = get_single_account()
        targets = [target] if target else []
    elif choice == "2":
        targets = get_multiple_accounts()
    elif choice == "3":
        targets = get_from_file()
    elif choice == "4":
        targets = [{"type": "url", "value": u} for u in get_url_list()]
    elif choice == "5":
        targets = get_mixed_input()
    else:
        print(colored("Invalid option!", 'red'))
        return

    if not targets:
        print(colored("No valid targets found!", 'red'))
        return

    # Show collected targets
    print(colored(f"\nCollected {len(targets)} targets:", 'yellow', attrs=['bold']))
    for t in targets:
        print(colored(f"  → [{t['type']}] {t['value']}", 'white'))

    # Get report reason
    reason = select_reason()

    # Confirm before reporting
    confirm = input(colored(
        f"\nReport {len(targets)} accounts as '{reason}'? (y/n): ",
        'yellow', attrs=['bold']
    ))

    if confirm.lower() == 'y':
        engine = ReportEngine()
        engine.bulk_report(targets, reason)
    else:
        print(colored("Cancelled.", 'red'))

# ─── Entry Point ────────────────────────────────────────
if __name__ == "__main__":
    main()
