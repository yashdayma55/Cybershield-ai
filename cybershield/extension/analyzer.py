"""Activity and URL risk analyzer for the browser extension.

Uses rule-based checks and optional LLM for live threat detection.
"""

import re
from urllib.parse import urlparse

# Suspicious URL patterns (phishing, typosquatting)
SUSPICIOUS_PATTERNS = [
    r"login[\-\.]?secure",
    r"account[\-\.]?verify",
    r"update[\-\.]?password",
    r"confirm[\-\.]?identity",
    r"secure[\-\.]?login",
    r"auth[\-\.]?verify",
    r"g00gle|goog1e|gogle",
    r"faceb00k|faceb0ok|facbook",
    r"amaz0n|amaz0n",
    r"paypa1|paypaI",
    r"micros0ft|microsft",
    r"app1e|appIe",
    r"netf1ix|netflix",
    r"bank[\-\.]?of[\-\.]?america",
    r"chase[\-\.]?secure",
    r"wells[\-\.]?fargo[\-\.]?login",
    r"\.tk$|\.ml$|\.ga$|\.cf$|\.gq$",  # Free TLDs often abused
]

# High-risk activity types
HIGH_RISK_ACTIVITIES = ["password_submit", "payment_form", "download_exe", "credential_entry"]


def analyze_url(url: str, activity_type: str = "navigation", page_title: str | None = None) -> dict:
    """
    Analyze a URL and activity for security risks.

    Returns:
        dict with: safe (bool), risk_level (str), message (str), alert (bool)
    """
    try:
        parsed = urlparse(url)
        host = (parsed.netloc or "").lower()
        full_url = url.lower()
    except Exception:
        return {
            "safe": False,
            "risk_level": "high",
            "message": "Invalid or malformed URL.",
            "alert": True,
        }

    risks = []

    # 1. HTTP on non-localhost (credentials can be sniffed)
    if parsed.scheme == "http" and host and "localhost" not in host and "127.0.0.1" not in host:
        risks.append(("medium", "This site uses HTTP (not HTTPS). Your data may be exposed."))

    # 2. IP address instead of domain (common in phishing)
    ip_pattern = r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}(:\d+)?$"
    if re.match(ip_pattern, host.split(":")[0]):
        risks.append(("high", "This site uses an IP address instead of a domain name. Phishing sites often do this."))

    # 3. Suspicious URL patterns
    for pattern in SUSPICIOUS_PATTERNS:
        if re.search(pattern, full_url, re.IGNORECASE):
            risks.append(("high", "This URL looks suspicious and may be a phishing attempt."))
            break

    # 4. Very long URL or many subdomains (phishing tactic)
    if len(url) > 200:
        risks.append(("medium", "Unusually long URL. Verify the site before entering credentials."))
    subdomain_count = host.count(".")
    if subdomain_count >= 4:
        risks.append(("medium", "Too many subdomains. This could be a spoofed site."))

    # 5. Activity-specific risks
    if activity_type in HIGH_RISK_ACTIVITIES:
        if not risks:
            risks.append(("low", "You're about to submit sensitive data. Ensure this site is trusted."))
        else:
            # Elevate medium to high for sensitive activities
            risks = [("high", r[1]) if r[0] == "medium" else r for r in risks]

    # 6. Mismatch: page title vs domain (e.g. title says "Google" but domain is different)
    if page_title and host and activity_type in ["password_submit", "credential_entry"]:
        # Simple heuristic: if title contains big brand but domain doesn't
        big_brands = ["google", "facebook", "amazon", "microsoft", "apple", "paypal", "bank", "chase"]
        title_lower = page_title.lower()
        host_clean = host.replace("www.", "").split(".")[0]
        for brand in big_brands:
            if brand in title_lower and brand not in host_clean:
                risks.append(("high", f"Page title mentions '{brand}' but the URL doesn't. Possible impersonation."))
                break

    if not risks:
        return {
            "safe": True,
            "risk_level": "low",
            "message": "No obvious risks detected.",
            "alert": False,
        }

    # Pick highest risk
    level_order = {"low": 1, "medium": 2, "high": 3}
    top = max(risks, key=lambda r: level_order.get(r[0], 0))
    risk_level = top[0]
    message = top[1]

    return {
        "safe": risk_level == "low",
        "risk_level": risk_level,
        "message": message,
        "alert": risk_level in ("high", "medium"),
    }
