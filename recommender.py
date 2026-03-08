import pandas as pd
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

# --- Preprocessing sederhana Bahasa Indonesia ---
factory = StemmerFactory()
stemmer = factory.create_stemmer()

STOPWORDS_ID = set([
    "yang","dan","di","ke","dari","untuk","pada","dengan","atau","itu","ini","dalam",
    "sebagai","adalah","karena","oleh","saat","jadi","lebih","agar","juga"
])
def _parse_genres(genres_value):
    if genres_value is None:
        return set()

    s = str(genres_value).strip().lower()

    # tangani NaN yang terbaca sebagai 'nan'
    if s in {"", "nan", "none", "null"}:
        return set()

    parts = re.split(r"[|,;/]", s)
    return set([p.strip() for p in parts if p.strip()])
def preprocess_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r"[^a-zA-Z\s]", " ", text)  # hapus simbol/angka
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOPWORDS_ID and len(t) > 2]
    # stemming
    tokens = [stemmer.stem(t) for t in tokens]
    return " ".join(tokens)

class MovieRecommender:
    def __init__(self, csv_path: str):
        self.df = pd.read_csv(csv_path)
# gunakan kolom TMDb
        self.df["synopsis"] = self.df["overview"]
        self.df["genre"] = self.df["genres"].fillna("").astype(str)
        self.df["year"] = self.df["release_year"].fillna("").astype(str)

        # pastikan kolom wajib ada
        if "title" not in self.df.columns or "synopsis" not in self.df.columns:
            raise ValueError("CSV wajib punya kolom: title dan synopsis")

        self.df["synopsis_clean"] = self.df["overview_clean"].fillna("")

        # TF-IDF
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.tfidf_matrix = self.vectorizer.fit_transform(self.df["synopsis_clean"])

        # Cosine similarity matrix
        self.sim_matrix = cosine_similarity(self.tfidf_matrix)

        # mapping judul -> index
        self.title_to_index = {t: i for i, t in enumerate(self.df["title"])}
        
    def precision_at_k(self, query_title: str, k: int = 5) -> float:
        """Precision@K berbasis overlap genres."""
        if query_title not in self.title_to_index:
            return 0.0

        idx = self.title_to_index[query_title]
        query_genres = _parse_genres(self.df.iloc[idx].get("genres", ""))

        recs = self.recommend(query_title, top_n=k)
        if not recs:
            return 0.0

        relevant = 0
        for r in recs:
            rec_genres = _parse_genres(r.get("genres", ""))
            if len(query_genres.intersection(rec_genres)) > 0:
                relevant += 1

        return relevant / k

    def recommend(self, title: str, top_n: int = 10):
        if title not in self.title_to_index:
            return []

        idx = self.title_to_index[title]
        scores = list(enumerate(self.sim_matrix[idx]))
        # urutkan dari similarity tertinggi, skip diri sendiri
        scores = sorted(scores, key=lambda x: x[1], reverse=True)
        scores = [s for s in scores if s[0] != idx][:top_n]

        results = []
        for i, score in scores:
            row = self.df.iloc[i]
            results.append({
                "title": row.get("title", ""),
                "genre": row.get("genre", ""),
                "year": row.get("year", ""),
                "score": float(score)
            })
        return results

    def get_titles(self):
        return sorted(self.df["title"].dropna().unique().tolist())