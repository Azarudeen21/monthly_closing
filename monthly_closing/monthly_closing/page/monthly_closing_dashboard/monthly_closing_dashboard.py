import frappe


@frappe.whitelist()
def get_dashboard_data():
    periods = frappe.get_all(
        "Monthly Closing Period",
        fields=["name", "company", "month", "year", "status", "approval_status", "closing_percentage"],
        order_by="modified desc",
        limit=10
    )

    total_periods = frappe.db.count("Monthly Closing Period")
    draft_periods = frappe.db.count("Monthly Closing Period", {"docstatus": 0})
    approved_periods = frappe.db.count("Monthly Closing Period", {"approval_status": "Approved"})
    pending_approval = frappe.db.count("Monthly Closing Period", {"approval_status": "Pending Approval"})

    total_tasks = frappe.db.count("Monthly Closing Task")
    completed_tasks = frappe.db.count("Monthly Closing Task", {"status": "Completed"})
    pending_tasks = frappe.db.count("Monthly Closing Task", {"status": ["in", ["Pending", "In Progress", "Overdue"]]})

    completion_percentage = (completed_tasks / total_tasks) * 100 if total_tasks else 0

    return {
        "total_periods": total_periods,
        "draft_periods": draft_periods,
        "approved_periods": approved_periods,
        "pending_approval": pending_approval,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "completion_percentage": completion_percentage,
        "recent_periods": periods
    }
