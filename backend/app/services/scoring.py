from collections import Counter
from math import log2
from typing import Dict

AMINO_ACIDS = "ACDEFGHIKLMNPQRSTVWY"
HYDROPHOBIC = set("AILMFWVY")
CHARGED = set("DEKRH")
HELIX_PREF = set("AELMQRK")
SHEET_PREF = set("VIFYWT")
TURN_PREF = set("GNPDS")


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def shannon_diversity(sequence: str) -> float:
    counts = Counter(sequence)
    total = len(sequence) or 1
    entropy = -sum((count / total) * log2(count / total) for count in counts.values())
    max_entropy = log2(len(AMINO_ACIDS))
    return clamp(entropy / max_entropy)


def composition(sequence: str) -> Dict[str, float]:
    total = len(sequence) or 1
    return {
        "hydrophobic_fraction": sum(1 for aa in sequence if aa in HYDROPHOBIC) / total,
        "charged_fraction": sum(1 for aa in sequence if aa in CHARGED) / total,
        "glycine_fraction": sequence.count("G") / total,
        "proline_fraction": sequence.count("P") / total,
        "cysteine_fraction": sequence.count("C") / total,
        "diversity": shannon_diversity(sequence),
    }


def estimate_structure(sequence: str) -> Dict[str, float | str]:
    total = len(sequence) or 1
    helix = sum(1 for aa in sequence if aa in HELIX_PREF) / total
    sheet = sum(1 for aa in sequence if aa in SHEET_PREF) / total
    turn = sum(1 for aa in sequence if aa in TURN_PREF) / total
    coil = clamp(1.0 - (helix + sheet + turn) * 0.82)
    confidence = clamp(0.42 + 0.38 * shannon_diversity(sequence) + 0.12 * helix - 0.10 * sequence.count("C") / total)
    summary = (
        f"helix={helix:.2f}, sheet={sheet:.2f}, turn={turn:.2f}, "
        f"coil={coil:.2f}, surrogate_confidence={confidence:.2f}"
    )
    return {
        "helix": helix,
        "sheet": sheet,
        "turn": turn,
        "coil": coil,
        "confidence": confidence,
        "summary": summary,
    }


def score_candidate(sequence: str, constraints: Dict) -> Dict[str, float]:
    comp = composition(sequence)
    structure = estimate_structure(sequence)

    hydrophobic_target = 0.38 if constraints.get("soluble", True) else 0.45
    hydrophobic_penalty = abs(comp["hydrophobic_fraction"] - hydrophobic_target)
    cysteine_penalty = comp["cysteine_fraction"] * (1.5 if constraints.get("avoid_cysteine", False) else 0.4)
    proline_penalty = max(0.0, comp["proline_fraction"] - 0.10)

    stability = clamp(0.72 - hydrophobic_penalty - cysteine_penalty - proline_penalty + 0.18 * structure["confidence"])
    novelty = clamp(0.30 + 0.70 * comp["diversity"])
    solubility = clamp(1.0 - abs(comp["hydrophobic_fraction"] - 0.35) * 1.7)
    constraint_fit = clamp((stability + novelty + solubility) / 3.0)
    total = clamp(0.42 * stability + 0.25 * novelty + 0.23 * solubility + 0.10 * constraint_fit)

    return {
        "stability": round(stability, 4),
        "novelty": round(novelty, 4),
        "solubility": round(solubility, 4),
        "constraint_fit": round(constraint_fit, 4),
        "total": round(total, 4),
    }
