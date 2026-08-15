"""
负责读取文档、按标题切分，并使用 TF-IDF 检索最相关的业务规则。
"""

from pathlib import Path
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DOCUMENT_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "business_rules.md"
)


def split_markdown(text: str) -> list[str]:
    """按照 Markdown 二级标题切分文档。"""
    sections = re.split(r"(?=^##\s+)", text, flags=re.MULTILINE)

    return [
        section.strip()
        for section in sections
        if section.strip()
    ]


class BusinessRetriever:
    def __init__(self, document_path: Path = DOCUMENT_PATH):
        text = document_path.read_text(encoding="utf-8")
        self.chunks = split_markdown(text)

        if not self.chunks:
            raise ValueError("业务文档中没有可检索的内容")

        # 使用字符级 TF-IDF，适合不分词的中文文本。
        self.vectorizer = TfidfVectorizer(
            analyzer="char",
            ngram_range=(2, 4),
        )
        self.document_vectors = self.vectorizer.fit_transform(
            self.chunks
        )

    def search(
        self,
        query: str,
        top_k: int = 3,
    ) -> list[dict]:
        query_vector = self.vectorizer.transform([query])

        scores = cosine_similarity(
            query_vector,
            self.document_vectors,
        )[0]

        ranked_indexes = scores.argsort()[::-1][:top_k]

        return [
            {
                "content": self.chunks[index],
                "score": float(scores[index]),
            }
            for index in ranked_indexes
            if scores[index] > 0
        ]


if __name__ == "__main__":
    retriever = BusinessRetriever()

    question = input("请输入知识问题：")
    results = retriever.search(question)

    for position, result in enumerate(results, start=1):
        print(
            f"\n结果 {position}，"
            f"相关度：{result['score']:.4f}"
        )
        print(result["content"])