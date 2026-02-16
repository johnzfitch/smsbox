#!/usr/bin/env python3
"""
smsbox - Receive SMS verification codes via Twilio

Usage:
    smsbox watch              # Watch for incoming SMS in real-time
    smsbox list               # List recent messages
    smsbox list --minutes 60  # List messages from last 60 minutes
    smsbox numbers            # List your Twilio phone numbers

Setup:
    1. Copy .env.example to .env
    2. Add your Twilio credentials from console.twilio.com
    3. Run: smsbox watch
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv
from twilio.rest import Client


def load_config() -> dict:
    """Load configuration from .env file or environment."""
    # Look for .env in script directory, then current directory
    script_dir = Path(__file__).parent
    for env_path in [script_dir / ".env", Path.cwd() / ".env"]:
        if env_path.exists():
            load_dotenv(env_path)
            break

    config = {
        "account_sid": os.environ.get("TWILIO_ACCOUNT_SID"),
        "auth_token": os.environ.get("TWILIO_AUTH_TOKEN"),
        "api_key": os.environ.get("TWILIO_API_KEY"),
        "api_secret": os.environ.get("TWILIO_API_KEY_SECRET"),
        "phone_number": os.environ.get("TWILIO_PHONE_NUMBER"),
    }

    return config


def get_client(config: dict) -> Client:
    """Create Twilio client from config."""
    if config["api_key"] and config["api_secret"] and config["account_sid"]:
        return Client(config["api_key"], config["api_secret"], config["account_sid"])

    if config["account_sid"] and config["auth_token"]:
        return Client(config["account_sid"], config["auth_token"])

    print("Error: Missing Twilio credentials", file=sys.stderr)
    print("Set TWILIO_ACCOUNT_SID + TWILIO_AUTH_TOKEN in .env", file=sys.stderr)
    print("Or TWILIO_ACCOUNT_SID + TWILIO_API_KEY + TWILIO_API_KEY_SECRET", file=sys.stderr)
    sys.exit(1)


def format_phone(number: str) -> str:
    """Format phone number for display."""
    if number.startswith("+1") and len(number) == 12:
        return f"({number[2:5]}) {number[5:8]}-{number[8:]}"
    return number


def cmd_watch(args: argparse.Namespace, config: dict) -> int:
    """Watch for incoming SMS in real-time."""
    client = get_client(config)
    phone = args.phone or config.get("phone_number")

    if not phone:
        print("Error: No phone number specified", file=sys.stderr)
        print("Set TWILIO_PHONE_NUMBER in .env or use --phone", file=sys.stderr)
        return 1

    since = datetime.now(timezone.utc) - timedelta(minutes=args.minutes)
    seen: set[str] = set()
    interval = args.interval

    print(f"Watching for SMS to {format_phone(phone)}...")
    print("Press Ctrl+C to stop\n")
    print("=" * 60)

    try:
        while True:
            messages = client.messages.list(to=phone, date_sent_after=since)

            for msg in reversed(messages):
                if msg.sid not in seen:
                    seen.add(msg.sid)
                    ts = msg.date_sent.strftime("%H:%M:%S") if msg.date_sent else "now"
                    print(f"\n[{ts}] From: {format_phone(msg.from_)}")
                    print(f"  {msg.body}")
                    print("-" * 60)

            time.sleep(interval)

    except KeyboardInterrupt:
        print("\nStopped.")
        return 0


def cmd_list(args: argparse.Namespace, config: dict) -> int:
    """List recent messages."""
    client = get_client(config)
    phone = args.phone or config.get("phone_number")

    since = datetime.now(timezone.utc) - timedelta(minutes=args.minutes)

    if phone:
        print(f"Messages to {format_phone(phone)} (last {args.minutes} min):\n")
        messages = client.messages.list(to=phone, date_sent_after=since, limit=args.limit)
    else:
        print(f"All incoming messages (last {args.minutes} min):\n")
        messages = client.messages.list(date_sent_after=since, limit=args.limit)
        messages = [m for m in messages if m.direction == "inbound"]

    if not messages:
        print("No messages found.")
        return 0

    print("=" * 60)
    for msg in reversed(messages):
        ts = msg.date_sent.strftime("%Y-%m-%d %H:%M:%S") if msg.date_sent else "pending"
        print(f"[{ts}]")
        print(f"  From: {format_phone(msg.from_)}")
        print(f"  To:   {format_phone(msg.to)}")
        print(f"  Body: {msg.body}")
        print("-" * 60)

    print(f"\nTotal: {len(messages)} message(s)")
    return 0


def cmd_numbers(args: argparse.Namespace, config: dict) -> int:
    """List Twilio phone numbers."""
    client = get_client(config)

    numbers = client.incoming_phone_numbers.list()

    if not numbers:
        print("No phone numbers found in this account.")
        return 0

    print("Your Twilio Phone Numbers:\n")
    print(f"{'Number':<20} {'Friendly Name':<30} {'SMS Capable'}")
    print("=" * 60)

    for num in numbers:
        sms = "Yes" if num.capabilities.get("sms") else "No"
        print(f"{num.phone_number:<20} {num.friendly_name or '-':<30} {sms}")

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Receive SMS verification codes via Twilio",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # watch command
    watch_parser = subparsers.add_parser("watch", help="Watch for incoming SMS")
    watch_parser.add_argument("-p", "--phone", help="Phone number to watch (overrides .env)")
    watch_parser.add_argument("-m", "--minutes", type=int, default=10, help="Look back N minutes (default: 10)")
    watch_parser.add_argument("-i", "--interval", type=int, default=5, help="Poll interval seconds (default: 5)")

    # list command
    list_parser = subparsers.add_parser("list", help="List recent messages")
    list_parser.add_argument("-p", "--phone", help="Filter by destination phone number")
    list_parser.add_argument("-m", "--minutes", type=int, default=60, help="Look back N minutes (default: 60)")
    list_parser.add_argument("-l", "--limit", type=int, default=50, help="Max messages to show (default: 50)")

    # numbers command
    subparsers.add_parser("numbers", help="List your Twilio phone numbers")

    args = parser.parse_args()
    config = load_config()

    if args.command == "watch":
        return cmd_watch(args, config)
    elif args.command == "list":
        return cmd_list(args, config)
    elif args.command == "numbers":
        return cmd_numbers(args, config)

    return 0


if __name__ == "__main__":
    sys.exit(main())
