import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from database import Base
import enum


class WithdrawStatus(str, enum.Enum):
    pending = "pending"
    completed = "completed"
    rejected = "rejected"


class Withdraw(Base):
    __tablename__ = "withdrawals"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    amount = Column(Float, nullable=False)         # gross amount (total_revenue)
    fee = Column(Float, nullable=False)              # 20% market fee
    net_amount = Column(Float, nullable=False)       # 80% developer receives
    status = Column(SAEnum(WithdrawStatus), default=WithdrawStatus.pending)
    notes = Column(String(500), nullable=True)       # admin notes
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)

    developer_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    developer = relationship("User", back_populates="withdrawals")
