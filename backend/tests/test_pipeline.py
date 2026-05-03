import json

from app.services.design_agents import (
    BackboneGeneratorAgent,
    FoldingSurrogateAgent,
    FitnessRankingAgent,
    GenomeContextAgent,
    RequirementPlannerAgent,
    SafetyReviewAgent,
)


class MemoryLogger:
    def __init__(self):
        self.messages = []

    def log(self, agent_name: str, content: str) -> None:
        self.messages.append((agent_name, content))


def test_agent_pipeline_generates_safe_candidates():
    logger = MemoryLogger()
    context = GenomeContextAgent().analyze("ATGGCCGCTGAACTGCTGAAACCGGCTGCTGCTTAA", logger)
    spec = RequirementPlannerAgent().plan(
        "stable soluble enzyme-like scaffold for educational demo",
        context,
        64,
        80,
        4,
        {"soluble": True, "avoid_cysteine": True},
        logger,
    )
    sequences = BackboneGeneratorAgent().generate(spec, logger)
    structures = FoldingSurrogateAgent().predict(sequences, logger)
    artifacts = FitnessRankingAgent().score(sequences, structures, spec, logger)
    safe = SafetyReviewAgent().review(artifacts, logger)

    assert len(sequences) == 4
    assert len(safe) >= 1
    assert all("C" not in artifact.sequence for artifact in safe)
    assert logger.messages


def test_safety_rejects_disallowed_goal():
    logger = MemoryLogger()
    context = {"context_hash": "abc", "tags": []}
    try:
        RequirementPlannerAgent().plan("increase pathogen virulence", context, 30, 40, 1, {}, logger)
        assert False, "expected rejection"
    except ValueError as exc:
        assert "Safety gate" in str(exc)
