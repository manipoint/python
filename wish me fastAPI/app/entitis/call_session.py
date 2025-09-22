# app/models/calls.py
from sqlalchemy import Column, String, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import enum, uuid
from app.database.core import Base
from app.entitis.wish_me_enums import CallStatus, Provider


class CallSession(Base):
    __tablename__ = "call_sessions"
    call_id        = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id       = Column(UUID(as_uuid=True), ForeignKey("events.event_id", ondelete="CASCADE"), nullable=False, unique=True)
    provider       = Column(Enum(Provider, name="provider_enum"), nullable=False, default=Provider.ZOOM)
    meeting_id     = Column(String, nullable=True)
    join_url       = Column(String, nullable=True)        
    host_start_url = Column(String, nullable=True)         
    status         = Column(Enum(CallStatus, name="call_status_enum"), nullable=False, default=CallStatus.SCHEDULED)
    created_at     = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
