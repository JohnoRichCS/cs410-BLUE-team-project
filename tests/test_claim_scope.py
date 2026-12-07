
from services.ai_service import (
    assess_structured_output,
    full_withdrawal_scope_mismatch,
)


def sample_assessment():
    return {
        "claim_meaning": (
            "One class will cancel all financial aid."
        ),
        "qualifiers": [
            "one class",
            "all",
            "will"
        ],
        "findings": [{
            "source_id": "E1",
            "stance": "supports",
            "directness": "direct",
            "explanation": (
                "The source discusses withdrawal."
            ),
        }],
        "verdict": "Supported",
        "summary": "The claim is supported.",
        "explanation": "This source supports the claim.",
        "missing_context": [],
        "limitations": [],
        "material_conflict": False,
    }


def sample_source(snippet):
    return [{
        "title": "Withdrawal policy",
        "url": "https://example.edu/financial-aid",
        "publisher": "Example University",
        "snippet": snippet,
        "relevance_score": 0.8,
    }]


def test_whole_term_is_different_from_one_class():
    assert full_withdrawal_scope_mismatch(
        "Withdrawing from one class cancels all aid",
        "Withdrawing from an entire term may cancel financial aid.",
    )


def test_single_class_source_not_auto_downgraded():
    assert not full_withdrawal_scope_mismatch(
        "Withdrawing from one class cancels all aid",
        "Dropping just one course may affect the award.",
    )


def test_unrelated_claim_does_not_trigger_rule():
    assert not full_withdrawal_scope_mismatch(
        "Every student gets free textbooks",
        "Withdrawing from an entire term may cancel aid.",
    )


def test_scope_mismatch_downgrades_direct_support():
    result = assess_structured_output(
        sample_assessment(),
        sample_source(
            "Withdrawing from all your classes "
            "cancels financial aid."
        ),
        claim=(
            "Withdrawing from one class automatically "
            "cancels all my aid."
        ),
    )

    assert result["verdict"] == "Unable to verify"
    assert result["confidence_level"] == "Low"

    finding = result["analysis_details"]["findings"][0]

    assert finding["stance"] == "partial"
    assert finding["directness"] == "indirect"
