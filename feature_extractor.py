import re
from urllib.parse import urlparse

def extract_features(url):

    features = []

    # 1. URL Length
    features.append(len(url))

    # 2. Number of dots
    features.append(url.count('.'))

    # 3. Number of hyphens
    features.append(url.count('-'))

    # 4. Number of slashes
    features.append(url.count('/'))

    # 5. HTTPS
    if url.startswith("https"):
        features.append(1)
    else:
        features.append(0)

    # 6. IP Address
    ip_pattern = r'(\d{1,3}\.){3}\d{1,3}'

    if re.search(ip_pattern, url):
        features.append(1)
    else:
        features.append(0)

    # 7. @ Symbol
    if '@' in url:
        features.append(1)
    else:
        features.append(0)

    # 8. Digits
    digits = sum(c.isdigit() for c in url)
    features.append(digits)

    # 9. Suspicious Words
    suspicious = [
        "login",
        "verify",
        "bank",
        "secure",
        "account",
        "update",
        "paypal",
        "signin",
        "free",
        "bonus"
    ]

    score = 0

    for word in suspicious:
        if word in url.lower():
            score += 1

    features.append(score)

    return features