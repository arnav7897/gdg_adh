from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class SentimentSignal:
    is_frustrated: bool
    score: int


class SentimentService:
    KEYWORDS = {
        "frustrated",
        "angry",
        "upset",
        "urgent",
        "emergency",
        "again",
        "third",
        "failed",
        "worst",
    }

    PHRASES = (
        "third time",
        "again and again",
        "still not working",
        "this is ridiculous",
    )

    def detect(self, text: str) -> SentimentSignal:
        normalized = text.lower().strip()
        tokens = set(re.findall(r"[a-zA-Z]+", normalized))

        score = 0
        score += len(self.KEYWORDS.intersection(tokens))
        score += 2 * len([phrase for phrase in self.PHRASES if phrase in normalized])

        if normalized.count("!") >= 2:
            score += 1

        return SentimentSignal(is_frustrated=score >= 2, score=score)
