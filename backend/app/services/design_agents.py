from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass, field
from typing import Dict, List, Protocol

from app.services.safety import review_sequence, review_text
from app.services.scoring import AMINO_ACIDS, composition, estimate_structure, score_candidate


class AgentLogger(Protocol):
    def log(self, agent_name: str, content: str) -> None:
        ...


@dataclass
class DesignSpec:
    length_min: int
    length_max: int
    num_candidates: int
    target_function: str
    constraints: Dict
    seed: int
    objective_weights: Dict[str, float] = field(default_factory=dict)
    context_tags: List[str] = field(default_factory=list)


@dataclass
class CandidateArtifact:
    sequence: str
    structure: Dict
    metrics: Dict
    safety: Dict
    rationale: str
    metadata: Dict


class GenomeContextAgent:
    name = "Genome Context Agent"

    def analyze(self, genome_context: str, logger: AgentLogger) -> Dict:
        text = genome_context.strip().upper()
        dna_chars = set("ATGCU")
        is_nucleotide_like = bool(text) and sum(ch in dna_chars for ch in text) / len(text) > 0.75
        gc_fraction = None
        tags: List[str] = []

        if is_nucleotide_like:
            gc_fraction = (text.count("G") + text.count("C")) / max(1, len(text))
            if gc_fraction > 0.58:
                tags.append("gc_rich")
            elif gc_fraction < 0.42:
                tags.append("at_rich")
            else:
                tags.append("balanced_gc")
            tags.append("nucleotide_context")
        else:
            comp = composition("".join(ch for ch in text if ch in AMINO_ACIDS))
            if comp["hydrophobic_fraction"] > 0.45:
                tags.append("hydrophobic_context")
            if comp["charged_fraction"] > 0.25:
                tags.append("charged_context")
            tags.append("protein_like_context")

        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
        result = {
            "input_length": len(text),
            "is_nucleotide_like": is_nucleotide_like,
            "gc_fraction": gc_fraction,
            "context_hash": digest,
            "tags": tags,
        }
        logger.log(self.name, f"Extracted safe context features: {json.dumps(result, sort_keys=True)}")
        return result


class RequirementPlannerAgent:
    name = "Requirement Planner Agent"

    def plan(self, target_function: str, context: Dict, length_min: int, length_max: int, num_candidates: int, constraints: Dict, logger: AgentLogger) -> DesignSpec:
        safety = review_text([target_function, json.dumps(constraints)])
        if not safety.safe:
            raise ValueError("Safety gate rejected request: " + "; ".join(safety.reasons))

        bounded_min = max(30, min(length_min, 300))
        bounded_max = max(bounded_min, min(length_max, 300))
        bounded_candidates = max(1, min(num_candidates, 32))
        seed_text = f"{target_function}|{context.get('context_hash')}|{bounded_min}|{bounded_max}|{bounded_candidates}"
        seed = int(hashlib.sha256(seed_text.encode("utf-8")).hexdigest()[:8], 16)
        objective_weights = {
            "stability": 0.42,
            "novelty": 0.25,
            "solubility": 0.23,
            "constraint_fit": 0.10,
        }
        planned_constraints = {"soluble": True, "avoid_cysteine": True, **constraints}
        spec = DesignSpec(
            length_min=bounded_min,
            length_max=bounded_max,
            num_candidates=bounded_candidates,
            target_function=target_function,
            constraints=planned_constraints,
            seed=seed,
            objective_weights=objective_weights,
            context_tags=context.get("tags", []),
        )
        logger.log(
            self.name,
            "Planned bounded design spec: "
            + json.dumps(
                {
                    "length_min": spec.length_min,
                    "length_max": spec.length_max,
                    "num_candidates": spec.num_candidates,
                    "constraints": spec.constraints,
                    "seed": spec.seed,
                    "objective_weights": spec.objective_weights,
                    "context_tags": spec.context_tags,
                },
                sort_keys=True,
            ),
        )
        return spec


class BackboneGeneratorAgent:
    name = "Backbone Generator Agent"

    def generate(self, spec: DesignSpec, logger: AgentLogger) -> List[str]:
        rng = random.Random(spec.seed)
        alphabet = AMINO_ACIDS.replace("C", "") if spec.constraints.get("avoid_cysteine", True) else AMINO_ACIDS
        motif_pool = ["EAK", "QNL", "DLA", "KTE", "VSA", "NQG", "LDE", "TKA"]
        if "gc_rich" in spec.context_tags:
            motif_pool.extend(["GAA", "AAG"])
        if "charged_context" in spec.context_tags:
            motif_pool.extend(["EKE", "DRK"])

        sequences: List[str] = []
        for idx in range(spec.num_candidates * 2):
            length = rng.randint(spec.length_min, spec.length_max)
            chunks: List[str] = []
            while len("".join(chunks)) < length:
                if rng.random() < 0.18:
                    chunks.append(rng.choice(motif_pool))
                else:
                    # Weighted toward soluble, mixed-composition residues.
                    weighted = "AAAEEKKLLQQNNTTSSVVGGDDRRMMFYWIPPHH"
                    residue = rng.choice(weighted)
                    if residue not in alphabet:
                        residue = rng.choice(alphabet)
                    chunks.append(residue)
            seq = "".join(chunks)[:length]
            if seq not in sequences:
                sequences.append(seq)
            if len(sequences) >= spec.num_candidates:
                break

        logger.log(self.name, f"Generated {len(sequences)} hypothetical candidate backbones with deterministic seed {spec.seed}.")
        return sequences


class FoldingSurrogateAgent:
    name = "Folding Surrogate Agent"

    def predict(self, sequences: List[str], logger: AgentLogger) -> Dict[str, Dict]:
        predictions = {seq: estimate_structure(seq) for seq in sequences}
        avg_conf = sum(p["confidence"] for p in predictions.values()) / max(1, len(predictions))
        logger.log(self.name, f"Predicted toy secondary-structure summaries for {len(sequences)} candidates; average confidence={avg_conf:.2f}.")
        return predictions


class FitnessRankingAgent:
    name = "Fitness Ranking Agent"

    def score(self, sequences: List[str], structures: Dict[str, Dict], spec: DesignSpec, logger: AgentLogger) -> List[CandidateArtifact]:
        artifacts: List[CandidateArtifact] = []
        for seq in sequences:
            metrics = score_candidate(seq, spec.constraints)
            safety = review_sequence(seq)
            if not safety.safe:
                metrics["total"] = round(metrics["total"] * 0.35, 4)
            comp = composition(seq)
            rationale = (
                f"Composite score {metrics['total']:.2f}; stability={metrics['stability']:.2f}, "
                f"novelty={metrics['novelty']:.2f}, solubility={metrics['solubility']:.2f}. "
                f"Hydrophobic fraction={comp['hydrophobic_fraction']:.2f}; diversity={comp['diversity']:.2f}."
            )
            artifacts.append(
                CandidateArtifact(
                    sequence=seq,
                    structure=structures[seq],
                    metrics=metrics,
                    safety={"safe": safety.safe, "score": safety.score, "reasons": safety.reasons},
                    rationale=rationale,
                    metadata={"composition": comp, "constraints": spec.constraints},
                )
            )
        artifacts.sort(key=lambda item: item.metrics["total"], reverse=True)
        logger.log(self.name, f"Ranked {len(artifacts)} candidates by transparent surrogate metrics.")
        return artifacts


class SafetyReviewAgent:
    name = "Safety Review Agent"

    def review(self, artifacts: List[CandidateArtifact], logger: AgentLogger) -> List[CandidateArtifact]:
        safe_artifacts = [artifact for artifact in artifacts if artifact.safety["safe"]]
        rejected = len(artifacts) - len(safe_artifacts)
        logger.log(self.name, f"Safety review completed: accepted={len(safe_artifacts)}, rejected={rejected}.")
        return safe_artifacts


class ReportAgent:
    name = "Report Agent"

    def summarize(self, artifacts: List[CandidateArtifact], spec: DesignSpec, logger: AgentLogger) -> str:
        if not artifacts:
            report = "No candidates passed the safety screen. Adjust constraints and retry."
        else:
            top = artifacts[0]
            report = (
                "Design run completed with safe in-silico demo candidates. "
                f"Top candidate length={len(top.sequence)}, score={top.metrics['total']:.2f}. "
                "Scores are toy surrogates, not validated biological predictions. "
                "Use this project as software infrastructure for agent orchestration and auditability."
            )
        logger.log(self.name, report)
        return report
