
from models import db
from models.submission import Submission
from models.feedback import VerificationFeedback


def test_negative_feedback_flags_submission(
    app,
    client
):
    with app.app_context():
        submission = Submission(
            claim="This is a sufficiently long example claim.",
            topic="Science",
            verdict="Supported",
            confidence=75,
            summary="Example summary.",
            explanation="Example explanation."
        )

        db.session.add(submission)
        db.session.commit()

        submission_id = submission.id

    feedback_url = (
        f"/api/submissions/{submission_id}/feedback"
    )

    response = client.post(
        feedback_url,
        json={"response": "no"}
    )

    assert response.status_code == 200
    assert response.json["needs_review"] is True

    saved = client.get(feedback_url)

    assert saved.json["response"] == "no"
    assert saved.json["needs_review"] is True

    review_page = client.get("/feedback-review")

    assert review_page.status_code == 200
    assert b"Needs Manual Review" in review_page.data
    assert b"sufficiently long" in review_page.data

    response = client.post(
        feedback_url,
        json={"response": "yes"}
    )

    assert response.status_code == 200
    assert response.json["needs_review"] is False

    with app.app_context():
        feedback = VerificationFeedback.query.filter_by(
            submission_id=submission_id
        ).one()

        assert feedback.response == "yes"

    review_page = client.get("/feedback-review")

    assert b"Needs Manual Review" not in review_page.data
