from typing import Optional
from datetime import datetime
import json


def mock_lead_capture(name: str, email: str, platform: str) -> dict:
    """
    Mock API function to capture lead information
    
    Args:
        name: Customer name
        email: Customer email
        platform: Creator platform (YouTube, Instagram, TikTok, etc.)
        
    Returns:
        Dict with capture status and details
    """
    # Validate inputs
    if not all([name, email, platform]):
        return {
            "success": False,
            "error": "Missing required fields",
            "message": "Name, email, and platform are required"
        }
    
    if "@" not in email:
        return {
            "success": False,
            "error": "Invalid email",
            "message": f"Invalid email format: {email}"
        }
    
    # Mock successful capture
    lead_data = {
        "lead_id": f"LEAD_{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "name": name,
        "email": email,
        "platform": platform,
        "captured_at": datetime.now().isoformat(),
        "status": "new",
        "source": "autostream_agent"
    }
    
    # Log the lead capture
    print(f"\n{'='*60}")
    print(f"✓ Lead captured successfully!")
    print(f"{'='*60}")
    print(f"Lead ID: {lead_data['lead_id']}")
    print(f"Name: {name}")
    print(f"Email: {email}")
    print(f"Platform: {platform}")
    print(f"Captured At: {lead_data['captured_at']}")
    print(f"{'='*60}\n")
    
    # In a real scenario, this would call an API endpoint
    # response = requests.post("https://api.autostream.com/leads", json=lead_data)
    # return response.json()
    
    return {
        "success": True,
        "message": f"Lead captured successfully: {name}, {email}, {platform}",
        "data": lead_data
    }


def validate_email(email: str) -> bool:
    """Validate email format"""
    return "@" in email and "." in email.split("@")[1]


def validate_name(name: str) -> bool:
    """Validate name (not empty, reasonable length)"""
    return len(name.strip()) >= 2 and len(name) <= 100


def validate_platform(platform: str) -> bool:
    """Validate creator platform"""
    valid_platforms = [
        "youtube", "instagram", "tiktok", "twitch", "linkedin", 
        "twitter", "facebook", "snapchat", "pinterest", "threads"
    ]
    return platform.lower() in valid_platforms


class LeadValidator:
    """
    Validates lead information before capture
    """
    
    @staticmethod
    def validate_all(name: str, email: str, platform: str) -> tuple[bool, str]:
        """
        Validate all lead fields
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not validate_name(name):
            return False, "Invalid name. Please provide a valid name."
        
        if not validate_email(email):
            return False, "Invalid email format. Please provide a valid email."
        
        if not validate_platform(platform):
            valid = ", ".join(["YouTube", "Instagram", "TikTok", "Twitch", "LinkedIn", "Twitter"])
            return False, f"Invalid platform. Supported platforms: {valid}"
        
        return True, ""
    
    @staticmethod
    def get_valid_platforms() -> list[str]:
        """Get list of valid platforms"""
        return [
            "YouTube", "Instagram", "TikTok", "Twitch", "LinkedIn", 
            "Twitter", "Facebook", "Snapchat", "Pinterest", "Threads"
        ]
