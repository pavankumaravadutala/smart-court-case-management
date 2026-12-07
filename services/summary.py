from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import networkx as nx
import re

def textrank_summary(sentences, ratio=0.28):
    if not sentences:
        return []
    unique, seen = [], set()
    for s in sentences:
        key = re.sub(r"\W+", "", s.lower())
        if key and key not in seen:
            unique.append(s); seen.add(key)
    if len(unique) <= 3:
        return unique
    try:
        matrix = TfidfVectorizer(stop_words="english", ngram_range=(1,2)).fit_transform(unique)
        sim = cosine_similarity(matrix)
        graph = nx.from_numpy_array(sim)
        scores = nx.pagerank(graph, weight="weight")
        n = max(3, min(len(unique), round(len(unique) * ratio)))
        selected = sorted(sorted(scores, key=scores.get, reverse=True)[:n])
        chosen = [unique[i] for i in selected]
    except ValueError:
        chosen = unique[:min(8, len(unique))]
    # Ensure both parties' stated positions are represented when explicitly present.
    lower = " ".join(unique).lower()
    if any(t in lower for t in ["accused denies", "defendant denies", "respondent denies", "denies the allegation"]):
        denial = next((s for s in unique if re.search(r"\b(denies|denied|disputes|disputed)\b", s, re.I)), None)
        if denial and denial not in chosen:
            chosen = chosen[:-1] + [denial] if len(chosen) >= 3 else chosen + [denial]
    # Deduplicate and restore original document order.
    chosen_set = set(chosen)
    return [s for s in unique if s in chosen_set]

def structured_summary(sentences):
    groups = {
        "Background and facts": [],
        "Applicant / complainant position": [],
        "Respondent / accused position": [],
        "Evidence and records": [],
        "Issues and relief": [],
        "Procedural history and status": [],
    }
    patterns = {
        "Applicant / complainant position": r"\b(alleges?|claims?|complainant|petitioner|plaintiff)\b",
        "Respondent / accused position": r"\b(denies?|defendant|respondent|accused states|disputes the allegation)\b",
        "Evidence and records": r"\b(evidence|document|record|report|cctv|witness|statement|register|inventory|deed)\b",
        "Issues and relief": r"\b(issue|whether|injunction|relief|compensation|bail|prayer)\b",
        "Procedural history and status": r"\b(hearing|adjourn|filed|filing|pending|next date|current status|order)\b",
    }
    for s in sentences:
        placed = False
        for group, pat in patterns.items():
            if re.search(pat, s, re.I):
                groups[group].append(s); placed = True; break
        if not placed:
            groups["Background and facts"].append(s)
    return {k:v[:4] for k,v in groups.items() if v}
