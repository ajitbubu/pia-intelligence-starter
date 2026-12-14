"""CPU-only statistical NLP retrieval; not a calibrated answer-confidence model."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def rank(question, documents):
    if not documents:
        return []
    # Inputs are scoped by repository before this function is called.
    corpus=[question]+[d.text for d in documents]
    try:
        matrix=TfidfVectorizer(ngram_range=(1,2),max_features=5000,sublinear_tf=True).fit_transform(corpus)
    except ValueError: # no vocabulary
        return []
    scores=cosine_similarity(matrix[:1],matrix[1:])[0]
    return sorted(zip(documents,map(float,scores)),key=lambda x:(-x[1],x[0].id))
