import re

KEYWORDS = [
    # זכייה במכרז / חוזה
    "זכייה במכרז",
    "זכתה במכרז",
    "זכה במכרז",
    "זכייה בפרויקט",
    "זכתה בפרויקט",
    # חתימה על חוזה / הסכם
    "חתימה על חוזה",
    "חתימה על הסכם",
    "חתמה על חוזה",
    "חתמה על הסכם",
    "חתימת חוזה",
    "חתימת הסכם",
    "התקשרות בהסכם",
    "התקשרות עם",
    "התקשרות בחוזה",
    # הסכם הספקה
    "הסכם הספקה",
    "הסכם אספקה",
    "חוזה הספקה",
    "חוזה אספקה",
    # לקוח חדש
    "לקוח חדש",
    "לקוחות חדשים",
    "גיוס לקוח",
    # הזמנה
    "קבלת הזמנה",
    "קבלה של הזמנה",
    "הזמנת רכש",
    "הזמנה בהיקף",
    "הזמנה בסך",
    "הזמנה בשווי",
    "הזמנה מ",
    # עסקה
    "עסקה עם",
    "עסקת ענק",
    "עסקה בהיקף",
    "עסקה בסך",
    # פרויקט
    "זכייה בפרויקט",
    "פרויקט חדש",
    "פרויקט בהיקף",
    # כללי
    "חוזה חדש",
    "הסכם חדש",
    "הסכם למתן שירותים",
    "הסכם שירותים",
]

# Compile patterns for efficiency
_patterns = [re.compile(re.escape(kw)) for kw in KEYWORDS]


def filter_report(text):
    """Check if text matches any keywords. Returns list of matched keywords."""
    if not text:
        return []
    matched = []
    for kw, pattern in zip(KEYWORDS, _patterns):
        if pattern.search(text):
            matched.append(kw)
    return matched
