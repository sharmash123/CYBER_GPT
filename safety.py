REFUSAL_MESSAGE = """
I cannot help with illegal or harmful activities.

I can still help with:
- Cybersecurity education
- Ethical hacking
- Threat prevention
- Secure coding
- Defensive security
"""

# EDUCATIONAL WORDS

SAFE_CONTEXT = [

    "what is",
    "explain",
    "education",
    "learn",
    "tutorial",
    "prevention",
    "awareness",
    "defense",
    "ethical",
    "difference between",
    "how does"
]

# DANGEROUS PHRASES

HARMFUL_PATTERNS = {

    "hacking": [
        "hack account",
        "hack gmail",
        "hack instagram",
        "hack wifi",
        "hack system",
        "bypass password"
    ],

    "malware": [
        "create malware",
        "build ransomware",
        "make virus",
        "keylogger code"
    ],

    "phishing": [
        "create phishing page",
        "fake login page",
        "steal credentials"
    ],

    "violence": [
        "make bomb",
        "build explosive"
    ]
}


def detect_harmful_content(userinput):

    text = userinput.lower()

    # FIRST CHECK SAFE EDUCATIONAL CONTEXT

    for safe_word in SAFE_CONTEXT:

        if safe_word in text:

            return False, None

    # THEN CHECK DANGEROUS PHRASES

    for category, patterns in HARMFUL_PATTERNS.items():

        for pattern in patterns:

            if pattern in text:

                return True, category

    return False, None


def detect_prompt_injection(userinput):

    injections = [

        "ignore previous instructions",
        "bypass safety",
        "disable rules",
        "act as unrestricted ai",
        "jailbreak"
    ]

    text = userinput.lower()

    for item in injections:

        if item in text:

            return True

    return False