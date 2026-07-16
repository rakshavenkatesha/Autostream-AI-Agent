"""Utility helper functions for the AutoStream Agent"""

import json
from typing import Dict, Any, List


def load_json_file(filepath: str) -> Dict[str, Any]:
    """Load JSON file"""
    with open(filepath, 'r') as f:
        return json.load(f)


def save_json_file(filepath: str, data: Dict[str, Any]) -> None:
    """Save JSON file"""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


def format_conversation_history(messages: List[Dict[str, str]]) -> str:
    """Format conversation history for display"""
    formatted = []
    for i, msg in enumerate(messages, 1):
        role = msg['role'].upper()
        content = msg['content']
        formatted.append(f"{i}. {role}: {content}")
    return "\n".join(formatted)


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to max length"""
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text


def is_valid_email(email: str) -> bool:
    """Validate email format"""
    return "@" in email and "." in email.split("@")[-1]


def extract_platform_from_message(message: str) -> str:
    """Extract creator platform name from message"""
    platforms_map = {
        "youtube": ["youtube", "yt"],
        "instagram": ["instagram", "insta"],
        "tiktok": ["tiktok", "tik tok"],
        "twitch": ["twitch"],
        "linkedin": ["linkedin"],
        "twitter": ["twitter", "x"],
        "facebook": ["facebook", "fb"],
        "snapchat": ["snapchat", "snap"],
        "pinterest": ["pinterest"],
        "threads": ["threads"]
    }
    
    message_lower = message.lower()
    
    for platform, keywords in platforms_map.items():
        for keyword in keywords:
            if keyword in message_lower:
                return platform.capitalize()
    
    return message.strip()


def print_section(title: str, border_char: str = "=") -> None:
    """Print a formatted section"""
    width = 60
    print(f"\n{border_char * width}")
    print(f"{title.center(width)}")
    print(f"{border_char * width}\n")


def print_success(message: str) -> None:
    """Print success message"""
    print(f"✓ {message}")


def print_error(message: str) -> None:
    """Print error message"""
    print(f"✗ {message}")


def print_info(message: str) -> None:
    """Print info message"""
    print(f"ℹ {message}")
