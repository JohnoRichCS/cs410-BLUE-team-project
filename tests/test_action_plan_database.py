
from models.submission import Submission
from models.action_plan import ActionPlanItem
from models.feedback import VerificationFeedback


FAKE_CLASSIFICATION = {
    "category": "Education Finance",
    "claim_type": "Conditional",
    "is_conditional": True,
    "conditions": ["Course withdrawal"],
    "missing_context": [
        "Enrollment status",
        "Type of financial aid"
    ]
}


def create_test_submission(client, monkeypatch):
    monkeypatch.setattr(
        "routes.main.classify_claim",
        lambda claim: FAKE_CLASSIFICATION
    )

    monkeypatch.setattr(
        "routes.main.find_evidence",
        lambda claim: []
    )

    monkeypatch.setattr(
        "routes.main.process_evidence",
        lambda claim, category, sources: sources
    )

    monkeypatch.setattr(
        "routes.main.analyze_claim",
        lambda claim, evidence: {
            "verdict": "Unable to verify",
            "confidence": 0,
            "summary": "Insufficient evidence.",
            "explanation": "Not enough relevant evidence was found."
        }
    )

    response = client.post(
        "/analyze",
        data={
            "claim": "Will withdrawing cancel my financial aid?"
        }
    )

    assert response.status_code == 200


def test_checklist_created(app, client, monkeypatch):
    create_test_submission(client, monkeypatch)

    with app.app_context():
        submission = Submission.query.one()

        assert len(submission.action_plan_items) == 4
        assert all(
            not item.completed
            for item in submission.action_plan_items
        )


def test_checklist_saves_to_database(app, client, monkeypatch):
    create_test_submission(client, monkeypatch)

    with app.app_context():
        submission_id = Submission.query.one().id

    url = f"/api/submissions/{submission_id}/action-plan"

    response = client.post(
        url,
        json={"completed_keys": ["missing_context_1"]}
    )

    assert response.status_code == 200

    saved = client.get(url).json

    assert saved["steps"][1]["completed"] is True

    with app.app_context():
        item = ActionPlanItem.query.filter_by(
            submission_id=submission_id,
            step_key="missing_context_1"
        ).one()

        assert item.completed is True


def test_invalid_step_rejected(app, client, monkeypatch):
    create_test_submission(client, monkeypatch)

    with app.app_context():
        submission_id = Submission.query.one().id

    response = client.post(
        f"/api/submissions/{submission_id}/action-plan",
        json={"completed_keys": ["nonexistent_step"]}
    )

    assert response.status_code == 400


def test_feedback_saves_to_database(app, client, monkeypatch):
    create_test_submission(client, monkeypatch)

    with app.app_context():
        submission_id = Submission.query.one().id

    url = f"/api/submissions/{submission_id}/feedback"

    response = client.post(
        url,
        json={"response": "yes"}
    )

    assert response.status_code == 200

    saved = client.get(url).json
    assert saved["response"] == "yes"

    with app.app_context():
        feedback = VerificationFeedback.query.filter_by(
            submission_id=submission_id
        ).one()

        assert feedback.response == "yes"


def test_unknown_submission_returns_404(client):
    response = client.get(
        "/api/submissions/999999/action-plan"
    )

    assert response.status_code == 404
