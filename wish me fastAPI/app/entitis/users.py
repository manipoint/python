
from sqlalchemy import Column, String, Date, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

from ..database.core import Base

class Users(Base):
    __tablename__ = "users"

    user_id    = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name       = Column(String(120), nullable=False)              # full_name
    email      = Column(String, nullable=False, unique=True, index=True)
    password   = Column(String, nullable=False)                   # hashed password
    phone      = Column(String, nullable=False, unique=True)      # must be provided + unique
    dob        = Column(Date, nullable=False)                     # must be provided
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(),
                        onupdate=func.now(), nullable=False)

    def __repr__(self):
        return (
            f"Users(name={self.name}, email={self.email}, password=<hidden>, "
            f"phone={self.phone}, dob={self.dob}, created_at={self.created_at}, "
            f"updated_at={self.updated_at})"
        )
