
import math
from collections import Counter


# STEP 1: Calculate IDF
def calculate_idf(term, documents):

    total_documents = len(documents)

    document_frequency = sum(
        1 for doc in documents.values()
        if term in set(doc)
    )

    # Smoothed IDF
    return math.log(
        (total_documents + 1) /
        (document_frequency + 1)
    ) + 1


# STEP 2: Calculate TF-IDF vector
def calculate_tfidf_vector(words, documents):

    word_counts = Counter(words)
    total_words = len(words)

    if total_words == 0:
        return {}

    vector = {}

    for term, count in word_counts.items():

        tf = count / total_words
        idf = calculate_idf(term, documents)

        vector[term] = tf * idf

    return vector


# STEP 3: Calculate Cosine Similarity
def cosine_similarity(vector_a, vector_b):

    dot_product = sum(
        value * vector_b.get(term, 0)
        for term, value in vector_a.items()
    )

    magnitude_a = math.sqrt(
        sum(value ** 2 for value in vector_a.values())
    )

    magnitude_b = math.sqrt(
        sum(value ** 2 for value in vector_b.values())
    )

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    return dot_product / (magnitude_a * magnitude_b)


# STEP 4: Rank documents
def rank_documents(documents, query):

    query_vector = calculate_tfidf_vector(
        query, documents
    )

    scores = {}

    for doc_id, document in documents.items():

        document_vector = calculate_tfidf_vector(
            document, documents
        )

        score = cosine_similarity(
            query_vector, document_vector
        )

        scores[doc_id] = score

    # Sort from highest to lowest similarity
    ranked_results = sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    return ranked_results