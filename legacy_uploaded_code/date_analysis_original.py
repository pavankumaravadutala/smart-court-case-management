
import re
from datetime import datetime


def extract_important_dates(text):

    # Match dates in DD/MM/YYYY, DD-MM-YYYY or DD.MM.YYYY format
    date_pattern = (
        r"\b(?:0?[1-9]|[12]\d|3[01])"
        r"[/.-](?:0?[1-9]|1[0-2])"
        r"[/.-]\d{4}\b"
    )

    results = []
    seen_dates = set()

    matches = re.finditer(date_pattern, text)

    for match in matches:

        date_string = match.group()

        # Standardize separators for parsing
        normalized_date = re.sub(r"[-.]", "/", date_string)

        try:
            parsed_date = datetime.strptime(
                normalized_date,
                "%d/%m/%Y"
            )

        except ValueError:
            continue

        # Avoid duplicate dates
        if parsed_date.date() in seen_dates:
            continue

        seen_dates.add(parsed_date.date())

        # Capture nearby text for context
        start = max(0, match.start() - 100)
        end = min(len(text), match.end() + 100)

        context = text[start:end].replace("\n", " ").strip()

        results.append({
            "date": parsed_date.strftime("%d/%m/%Y"),
            "context": context
        })

    # Sort dates chronologically
    results.sort(
        key=lambda item: datetime.strptime(
            item["date"], "%d/%m/%Y"
        )
    )

    return results

def estimate_hearing_duration(text):

    text = text.lower()

    complexity_rules = {
        "Contested claims": [
            "disputes",
            "denies",
            "competing claims"
        ],

        "Multiple legal issues": [
            "issues for consideration",
            "whether the plaintiff",
            "whether the defendant"
        ],

        "Documentary evidence": [
            "original documents",
            "registered sale deed",
            "evidence",
            "survey report"
        ],

        "Property verification": [
            "boundary",
            "site plan",
            "survey"
        ],

        "Requested relief": [
            "permanent injunction",
            "temporary injunction"
        ]
    }

    score = 0
    reasons = []

    for category, keywords in complexity_rules.items():

        if any(keyword in text for keyword in keywords):

            score += 1
            reasons.append(category)

    # Illustrative duration bands
    if score <= 1:
        duration = "1–2 hours"
        level = "Lower complexity"

    elif score <= 3:
        duration = "2–3 hours"
        level = "Moderate complexity"

    else:
        duration = "3–4 hours"
        level = "Higher complexity"

    return {
        "complexity_score": score,
        "complexity_level": level,
        "estimated_duration": duration,
        "reasons": reasons
    }
