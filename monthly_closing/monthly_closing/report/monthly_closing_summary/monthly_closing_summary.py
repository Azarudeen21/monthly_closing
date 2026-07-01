import frappe


def execute(filters=None):
    columns = [
        {"label": "Period", "fieldname": "period", "fieldtype": "Link", "options": "Monthly Closing Period", "width": 220},
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 180},
        {"label": "Month", "fieldname": "month", "fieldtype": "Data", "width": 100},
        {"label": "Year", "fieldname": "year", "fieldtype": "Int", "width": 80},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 120},
        {"label": "Closing %", "fieldname": "closing_percentage", "fieldtype": "Percent", "width": 100},
        {"label": "Total Tasks", "fieldname": "total_tasks", "fieldtype": "Int", "width": 110},
        {"label": "Completed", "fieldname": "completed_tasks", "fieldtype": "Int", "width": 110},
        {"label": "Pending", "fieldname": "pending_tasks", "fieldtype": "Int", "width": 110}
    ]

    periods = frappe.get_all(
        "Monthly Closing Period",
        fields=["name", "company", "month", "year", "status", "closing_percentage"],
        order_by="year desc, month desc"
    )

    data = []

    for period in periods:
        tasks = frappe.get_all(
            "Monthly Closing Task",
            filters={"parent": period.name},
            fields=["status"]
        )

        total = len(tasks)
        completed = len([t for t in tasks if t.status == "Completed"])
        pending = len([t for t in tasks if t.status not in ["Completed", "Not Applicable"]])

        data.append({
            "period": period.name,
            "company": period.company,
            "month": period.month,
            "year": period.year,
            "status": period.status,
            "closing_percentage": period.closing_percentage,
            "total_tasks": total,
            "completed_tasks": completed,
            "pending_tasks": pending
        })

    return columns, data
