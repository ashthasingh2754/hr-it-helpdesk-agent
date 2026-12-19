
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import relationship

from app.database.connection import Base


class Employee(Base):
    """Employee information stored in PostgreSQL."""

    __tablename__ = "employees"

    employee_id = Column(String(20), primary_key=True)
    full_name = Column(String(100), nullable=False)
    department = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    is_active = Column(Boolean, default=True)

    leave_balance = relationship(
        "LeaveBalance",
        back_populates="employee",
        uselist=False,
    )


class LeaveBalance(Base):
    """Employee leave balance information."""

    __tablename__ = "leave_balances"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(
        String(20),
        ForeignKey("employees.employee_id"),
        nullable=False,
        unique=True,
    )

    annual_leave_total = Column(Integer, default=18)
    annual_leave_used = Column(Integer, default=0)

    sick_leave_total = Column(Integer, default=10)
    sick_leave_used = Column(Integer, default=0)

    casual_leave_total = Column(Integer, default=6)
    casual_leave_used = Column(Integer, default=0)

    updated_at = Column(
        DateTime,
        server_default=func.current_timestamp(),
    )

    __table_args__ = (
        CheckConstraint(
            "annual_leave_used >= 0 AND annual_leave_used <= annual_leave_total",
            name="check_annual_leave",
        ),
        CheckConstraint(
            "sick_leave_used >= 0 AND sick_leave_used <= sick_leave_total",
            name="check_sick_leave",
        ),
        CheckConstraint(
            "casual_leave_used >= 0 AND casual_leave_used <= casual_leave_total",
            name="check_casual_leave",
        ),
    )

    employee = relationship(
        "Employee",
        back_populates="leave_balance",
    )
