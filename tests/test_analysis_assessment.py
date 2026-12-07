
import pytest

from services.ai_service import assess_structured_output


def source(
    url="https://example.edu/policy",
    full_text=False
):
    return {
        "title": "Example Policy",
        "url": url,
        "publisher": "University",
        "snippet": "The policy describes this condition.",
        "relevance_score": 0.5,
        "full_text_verified": full_text
    }


def finding(
    source_id="E1",
    stance="supports",
    directness="direct"
):
    return {
        "source_id": source_id,
        "stance": stance,
        "directness": directness,
        "explanation": "The source addresses the claim."
    }


def assessment(
    verdict="Supported",
    findings=None,
    **changes
):
    result = {
        "claim_meaning": "The claim describes a policy.",
        "qualifiers": ["all"],
        "findings": (
            findings
            if findings is not None
            else [finding()]
        ),
        "verdict": verdict,
        "summary": "Policy claim evaluated.",
        "explanation": (
            "The supplied evidence addresses the claim."
        ),
        "missing_context": [],
        "limitations": [],
        "material_conflict": False
    }

    result.update(changes)

    return result


def test_direct_snippet_evidence_is_moderate():
    result = assess_structured_output(
        assessment(),
        [source()]
    )

    assert result["verdict"] == "Supported"
    assert result["confidence_level"] == "Moderate"
    assert result["confidence"] == 0


def test_indirect_evidence_cannot_prove_claim():
    result = assess_structured_output(
        assessment(
            findings=[
                finding(directness="indirect")
            ]
        ),
        [source()]
    )

    assert result["verdict"] == "Unable to verify"
    assert result["confidence_level"] == "Low"


def test_invented_source_id_is_rejected():
    with pytest.raises(ValueError):
        assess_structured_output(
            assessment(
                findings=[
                    finding(source_id="E999")
                ]
            ),
            [source()]
        )


def test_conflicting_evidence_downgrades_verdict():
    result = assess_structured_output(
        assessment(
            findings=[
                finding("E1", "supports"),
                finding("E2", "contradicts")
            ]
        ),
        [
            source("https://example.edu/policy"),
            source("https://example.gov/policy")
        ]
    )

    assert result["verdict"] == "Unable to verify"
    assert result["confidence_level"] == "Low"


def test_high_requires_multiple_verified_sources():
    result = assess_structured_output(
        assessment(
            findings=[
                finding("E1"),
                finding("E2")
            ]
        ),
        [
            source(
                "https://example.gov/policy",
                full_text=True
            ),
            source(
                "https://example.edu/policy",
                full_text=True
            )
        ]
    )

    assert result["confidence_level"] == "High"


def test_missing_context_limits_confidence():
    result = assess_structured_output(
        assessment(
            missing_context=["Award type is unknown."]
        ),
        [source()]
    )

    assert result["confidence_level"] == "Moderate"
