from __future__ import annotations

import re
from typing import Sequence

DEFAULT_IGNORE_WORDS: list[str] = [
    "yeah",
    "yes",
    "ok",
    "okay",
    "hmm",
    "mhm",
    "uh-huh",
    "uh huh",
    "right",
    "aha",
    "ah",
    "yep",
    "yea",
    "alright",
    "sure",
    "got it",
    "i see",
    "mm",
    "mmm",
]

DEFAULT_INTERRUPT_WORDS: list[str] = [
    "stop",
    "wait",
    "no",
    "cancel",
    "hold on",
    "pause",
    "halt",
    "enough",
    "quiet",
    "shut up",
    "be quiet",
    "hold",
    "actually",
    "but",
]


class BackchannelFilter:

    def __init__(
        self,
        ignore_words: Sequence[str] | None = None,
        interrupt_words: Sequence[str] | None = None,
    ) -> None:

        self._ignore_words = set(
            w.lower().strip() for w in (ignore_words or DEFAULT_IGNORE_WORDS)
        )
        self._interrupt_words = set(
            w.lower().strip() for w in (interrupt_words or DEFAULT_INTERRUPT_WORDS)
        )

    def _normalize_text(self, text: str) -> str:

        text = text.lower().strip()
        text = re.sub(r"[.,!?;:\"'()]+", "", text)
        return text

    def _extract_words(self, text: str) -> list[str]:
        return [w.strip() for w in text.split() if w.strip()]

    def _contains_interrupt_word(self, normalized_text: str) -> bool:
        for phrase in self._interrupt_words:
            if " " in phrase and phrase in normalized_text:
                return True

        words = set(self._extract_words(normalized_text))
        return bool(words & self._interrupt_words)

    def _is_only_filler(self, normalized_text: str) -> bool:
        if not normalized_text:
            return True

        text_to_check = normalized_text
        for phrase in self._ignore_words:
            if " " in phrase:
                text_to_check = text_to_check.replace(phrase, "")

        remaining_words = set(self._extract_words(text_to_check))

        if not remaining_words:
            return True

        single_word_fillers = {w for w in self._ignore_words if " " not in w}
        return remaining_words.issubset(single_word_fillers)

    def should_interrupt(self, transcript: str, agent_is_speaking: bool) -> bool:
        if not agent_is_speaking:
            return True
        normalized = self._normalize_text(transcript)

        if not normalized:
            return False

        if self._contains_interrupt_word(normalized):
            return True

        if self._is_only_filler(normalized):
            return False

        return True
