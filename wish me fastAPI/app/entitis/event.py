from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey,UniqueConstraint,Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid, enum
from app.entitis.wish_me_enums import Privacy
from ..database.core import Base

class Event(Base):
    __tablename__ = "events"
    event_id = Column(UUID(as_uuid=True),primary_key = True, default=uuid.uuid4)
    host_user_id = Column(UUID(as_uuid=True),ForeignKey("users.user_id",ondelete="CASCADE"),nullable=False)
    title = Column(String,nullable=False)
    description = Column(String,nullable=False)
    start_at = Column(DateTime(timezone=True),nullable=False)
    privacy = Column(Enum(Privacy , name="privacy_enum"),nullable=False)
    is_birthday = Column(Boolean,nullable=False,default=False)
    created_at  = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)