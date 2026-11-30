git pull --rebase origin mainimport re


class AnswerVerifier:

    def verify(self, answer: str, sources: list):
        if not answer or not answer.strip():
            return {
                "verified": False,
                "status": "empty_answer",
                "reason": "The AI did not generate an answer.",
                "source_count": 0,
                "supported_sentences": [],
                "unsupported_sentences": [],
            }

        if not sources:
            return {
                "verified": False,
                "status": "no_sources",
                "reason": "No retrieved document sources were available.",
                "source_count": 0,
                "supported_sentences": [],
                "unsupported_sentences": self._sentences(answer),
            }

        source_text = " ".join(
            str(source.get("text", ""))
            for source in sources
        )

        source_words = self._normalize(source_text)

        supported = []
        unsupported = []

        for sentence in self._sentences(answer):
            sentence_words = self._normalize(sentence)

            if not sentence_words:
                continue

            meaningful_words = {
                word for word in sentence_words
                if len(word) > 3
            }

            if not meaningful_words:
                unsupported.append(sentence)
                continue

            overlap = meaningful_words.intersection(source_words)
            coverage = len(overlap) / len(meaningful_words)

            if coverage >= 0.5:
                supported.append(sentence)
            else:
                unsupported.append(sentence)

        total = len(supported) + len(unsupported)

        return {
            "verified": total > 0 and len(unsupported) == 0,
            "status": (
                "supported"
                if total > 0 and len(unsupported) == 0
                else "partially_supported"
                if supported
                else "unsupported"
            ),
            "reason": (
                "All answer sentences passed the lexical support check."
                if total > 0 and len(unsupported) == 0
                else "Some answer sentences could not be matched sufficiently to the retrieved sources."
            ),
            "source_count": len(sources),
            "supported_sentences": supported,
            "unsupported_sentences": unsupported,
        }

    @staticmethod
    def _sentences(text: str):
        return [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?])\s+", text.strip())
            if sentence.strip()
        ]

    @staticmethod
    def _normalize(text: str):
        return re.findall(
            r"[a-zA-Z0-9]+",
            text.lower(),
        )


answer_verifier = AnswerVerifier()
