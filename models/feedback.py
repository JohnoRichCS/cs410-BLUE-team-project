
from datetime import datetime

from models import db


class VerificationFeedback(db.Model):
    __tablename__ = "verification_feedback"

    id = db.Column(db.Integer, primary_key=True)

    submission_id = db.Column(
        db.Integer,
        db.ForeignKey("submission.id"),
        nullable=False,
        unique=True,
        index=True
    )

    response = db.Column(
        db.String(3),
        nullable=False
    )

    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    submission = db.relationship(
        "Submission",
        backref=db.backref(
            "verification_feedback",
            uselist=False
        )
    )
