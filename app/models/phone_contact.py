"""Internal phone directory contacts."""
from app.extensions import db
from app.models.base import BaseModel


class PhoneContact(BaseModel):
    """A searchable internal contact linked to an existing department."""
    __tablename__ = "phone_contacts"

    name = db.Column(db.String(150), nullable=False, index=True)
    designation = db.Column(db.String(120), nullable=False)
    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id", name="fk_phone_contacts_department"),
        nullable=False, index=True,
    )
    extension = db.Column(db.String(20), nullable=False, index=True)
    department = db.relationship("Department", lazy="joined")

    def __repr__(self):
        return f"<PhoneContact {self.name} ({self.extension})>"
