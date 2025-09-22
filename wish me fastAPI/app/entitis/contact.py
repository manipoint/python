from sqlalchemy import Column, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.database.core import Base

class Contact(Base):
    __tablename__ = "contacts"
    owner_user_id = Column(UUID(as_uuid=True),ForeignKey("users.user_id",ondelete="CASCADE"),primary_key=True)
    phone_number =Column(String,primary_key=True)
    matched_user_id = Column(UUID(as_uuid=True),ForeignKey("users.user_id"),nullable=True)
    last_seen = Column(DateTime(timezone=True),server_default=func.now(),nullable=False)
    __table_args__ = (UniqueConstraint("owner_user_id", "phone_number", name="uq_owner_phone"),)
