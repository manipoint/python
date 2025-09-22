
import enum
from app.database.core import Base

class Privacy(str,enum.Enum):
    __tablename__ = "privacy"
    PUBLIC = "PUBLIC"
    PRIVATE = "PRIVATE"
    CLOSE_FRIENDS = "CLOSE_FRIENDS"
    CUSTOM = "CUSTOM"

class Provider(str, enum.Enum):
    ZOOM = "ZOOM"

class CallStatus(str, enum.Enum):
    SCHEDULED = "SCHEDULED"
    STARTED = "STARTED"
    ENDED = "ENDED"
    CANCELED = "CANCELED"    
    
class InviteStatus(str, enum.Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"
    REVOKED = "REVOKED"    