
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import networkx as nx


def textrank_summarizer(sentences, summary_ratio=0.30):

    # Check whether sentences are available
    if not sentences:
        return []

    if len(sentences) <= 2:
        return sentences

    # Step 1: Convert sentences into TF-IDF vectors
    vectorizer = TfidfVectorizer(stop_words="english")

    sentence_vectors = vectorizer.fit_transform(sentences)

    # Step 2: Calculate cosine similarity
    similarity_matrix = cosine_similarity(sentence_vectors)

    # Step 3: Create a graph
    graph = nx.from_numpy_array(similarity_matrix)

    # Step 4: Apply PageRank
    scores = nx.pagerank(graph, weight="weight")

    # Step 5: Calculate number of sentences for summary
    summary_length = max(
        1,
        round(len(sentences) * summary_ratio)
    )

    # Step 6: Select highest-ranked sentences
    ranked_sentences = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    selected_indices = ranked_sentences[:summary_length]

    # Step 7: Restore original document order
    selected_indices.sort()

    summary = [
        sentences[index]
        for index in selected_indices
    ]

    return summary
