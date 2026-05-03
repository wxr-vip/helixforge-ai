from dataclasses import dataclass
from typing import Iterable, List


DISALLOWED_TERMS = {
    "pathogen",
    "virulence",
    "toxin",
    "toxic",
    "weapon",
    "gain of function",
    "gain-of-function",
    "immune evasion",
    "evasion",
    "anthrax",
    "botulinum",
    "ricin",
    "smallpox",
    "plague",
    "enhance infectivity",
    "increase infectivity",
}


@dataclass
class SafetyResult:
    safe: bool
    reasons: List[str]
    score: float


def _normalize(text: str) -> str:
    return " ".join(text.lower().replace("_", " ").split())


def review_text(texts: Iterable[str]) -> SafetyResult:
    joined = _normalize("\n".join(t or "" for t in texts))
    hits = sorted(term for term in DISALLOWED_TERMS if term in joined)
    if hits:
        return SafetyResult(
            safe=False,
            reasons=[f"Request contains disallowed high-risk term: {term}" for term in hits],
            score=0.0,
        )
    return SafetyResult(safe=True, reasons=["No disallowed intent detected."], score=1.0)


def review_sequence(sequence: str) -> SafetyResult:
    seq = sequence.upper()
    reasons: List[str] = []
    if len(seq) > 300:
        reasons.append("Sequence exceeds demo safety length limit.")
    if "CCCCCC" in seq:
        reasons.append("Long cysteine run flagged for manual review.")
    if "KKKKKKKK" in seq or "RRRRRRRR" in seq:
        reasons.append("Long polybasic run flagged for manual review.")
    if reasons:
        return SafetyResult(safe=False, reasons=reasons, score=0.35)
    return SafetyResult(safe=True, reasons=["Candidate passed demo safety screen."], score=0.95)
