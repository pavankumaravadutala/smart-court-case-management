
import re


CASE_KEYWORDS = {
    "Civil - Property Dispute": [
        "property", "ownership", "sale deed",
        "land", "possession", "injunction",
        "boundary", "plot"
    ],

    "Criminal Case": [
        "theft", "murder", "robbery",
        "assault", "accused", "criminal",
        "prosecution", "offence"
    ],

    "Family Case": [
        "divorce", "marriage", "custody",
        "maintenance", "spouse", "matrimonial"
    ],

    "Labour Dispute": [
        "employee", "employer", "salary",
        "termination", "wages", "workplace"
    ],

    "Land / Revenue Dispute": [
        "land acquisition", "revenue",
        "survey number", "patta",
        "mutation", "government land"
    ]
}


def classify_case(text):

    text = text.lower()

    scores = {}

    for category, keywords in CASE_KEYWORDS.items():

        score = 0

        for keyword in keywords:

            pattern = r"\b" + re.escape(keyword) + r"\b"

            matches = re.findall(pattern, text)

            score += len(matches)

        scores[category] = score

    best_category = max(scores, key=scores.get)

    if scores[best_category] == 0:
        return {
            "category": "Unclassified",
            "confidence": 0,
            "scores": scores
        }

    total_matches = sum(scores.values())

    confidence = (
        scores[best_category] / total_matches
    ) * 100

    return {
        "category": best_category,
        "confidence": round(confidence, 2),
        "scores": scores
    }
