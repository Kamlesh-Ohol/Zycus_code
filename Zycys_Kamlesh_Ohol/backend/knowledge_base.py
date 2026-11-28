
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]

def load_articles():
    file_path = ROOT / "config" / "knowledge_base.json"

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)

def tokenize(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))

def retrieve_article(message: str):
    articles = load_articles()
    message_words = tokenize(message)

    best_article = None
    best_score = 0.0

    for article in articles:
        article_text = (
            article["title"] + " " +
            " ".join(article["keywords"]) + " " +
            article["safe_content"]
        )

        article_words = tokenize(article_text)

        if not article_words:
            continue

        matching_words = message_words.intersection(article_words)
        score = len(matching_words) / len(message_words) if message_words else 0

        if score > best_score:
            best_score = score
            best_article = article

    if best_article is not None:
        return best_article, best_score

    return None, 0.0
