
import os

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from app.database.connection import SessionLocal
from app.database.employee_service import (
    get_employee_by_id,
    get_employee_leave_balance,
)

# Load trusted server-side configuration
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

# Demo authenticated identity
AUTHENTICATED_EMPLOYEE_ID = os.getenv("DEMO_EMPLOYEE_ID")

if not AUTHENTICATED_EMPLOYEE_ID:
    raise ValueError(
        "DEMO_EMPLOYEE_ID is missing from the project root .env file."
    )

# Initialize MCP server
mcp = FastMCP("HR-IT-Helpdesk")


@mcp.tool()
def get_my_leave_balance() -> dict:
    """Retrieve leave balances for the authenticated employee."""

    db = SessionLocal()

    try:
        result = get_employee_leave_balance(
            db,
            AUTHENTICATED_EMPLOYEE_ID,
        )

        if result is None:
            return {
                "success": False,
                "message": "Employee record not found or inactive.",
            }

        return {
            "success": True,
            "data": result,
        }

    except Exception:
        return {
            "success": False,
            "message": "Unable to retrieve leave information.",
        }

    finally:
        db.close()


@mcp.tool()
def get_my_employee_information() -> dict:
    """Retrieve basic information for the authenticated employee."""

    db = SessionLocal()

    try:
        employee = get_employee_by_id(
            db,
            AUTHENTICATED_EMPLOYEE_ID,
        )

        if employee is None:
            return {
                "success": False,
                "message": "Employee record not found or inactive.",
            }

        return {
            "success": True,
            "data": {
                "employee_id": employee.employee_id,
                "full_name": employee.full_name,
                "department": employee.department,
                "email": employee.email,
            },
        }

    except Exception:
        return {
            "success": False,
            "message": "Unable to retrieve employee information.",
        }

    finally:
        db.close()


if __name__ == "__main__":
    mcp.run(transport="stdio")
