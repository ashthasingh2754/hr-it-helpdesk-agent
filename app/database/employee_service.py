
from sqlalchemy.orm import Session

from app.database.models import Employee, LeaveBalance


def get_employee_by_id(db: Session, employee_id: str):
    """Retrieve an active employee using their employee ID."""

    employee = (
        db.query(Employee)
        .filter(
            Employee.employee_id == employee_id,
            Employee.is_active.is_(True),
        )
        .first()
    )

    return employee


def get_employee_leave_balance(db: Session, employee_id: str):
    """Retrieve an employee's remaining leave balances."""

    employee = get_employee_by_id(db, employee_id)

    if employee is None:
        return None

    leave = (
        db.query(LeaveBalance)
        .filter(LeaveBalance.employee_id == employee_id)
        .first()
    )

    if leave is None:
        return None

    return {
        "employee_id": employee.employee_id,
        "full_name": employee.full_name,
        "department": employee.department,
        "annual_leave_remaining": (
            leave.annual_leave_total - leave.annual_leave_used
        ),
        "sick_leave_remaining": (
            leave.sick_leave_total - leave.sick_leave_used
        ),
        "casual_leave_remaining": (
            leave.casual_leave_total - leave.casual_leave_used
        ),
    }


def get_all_employees(db: Session):
    """Retrieve all active employees."""

    return (
        db.query(Employee)
        .filter(Employee.is_active.is_(True))
        .order_by(Employee.employee_id)
        .all()
    )
