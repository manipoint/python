from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, UniqueConstraint,Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid
from ..database.core import Base
from app.entitis.wish_me_enums import InviteStatus

class Invitation(Base):
    __tablename__ = "invitations"
    invitation_id   = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id        = Column(UUID(as_uuid=True), ForeignKey("events.event_id", ondelete="CASCADE"), nullable=False)
    invitee_user_id = Column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    status          = Column(Enum(InviteStatus, name="invite_status_enum"), nullable=False, default=InviteStatus.PENDING)
    responded_at    = Column(DateTime(timezone=True))
    created_at      = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    __table_args__  = (UniqueConstraint("event_id", "invitee_user_id", name="uq_event_invitee"),)
