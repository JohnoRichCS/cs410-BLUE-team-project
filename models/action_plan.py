
from datetime import datetime

from models import db


class ActionPlanItem(db.Model):
    __tablename__ = "action_plan_item"

    id = db.Column(db.Integer, primary_key=True)

    submission_id = db.Column(
        db.Integer,
        db.ForeignKey("submission.id"),
        nullable=False,
        index=True
    )

    step_key = db.Column(db.String(80), nullable=False)

    description = db.Column(db.Text, nullable=False)

    completed = db.Column(
        db.Boolean,
        nullable=False,
        default=False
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
            "action_plan_items",
            lazy=True,
            order_by="ActionPlanItem.id"
        )
    )

    __table_args__ = (
        db.UniqueConstraint(
            "submission_id",
            "step_key",
            name="uq_action_plan_submission_step"
        ),
    )
