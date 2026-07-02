import frappe


def execute(filters=None):
    columns = [
        {"label": "Period", "fieldname": "period", "fieldtype": "Link", "options": "Monthly Closing Period", "width": 220},
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 180},
        {"label": "Task", "fieldname": "task_name", "fieldtype": "Data", "width": 260},
        {"label": "Category", "fieldname": "category", "fieldtype": "Data", "width": 120},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 120},
        {"label": "Checked By", "fieldname": "checked_by", "fieldtype": "Link", "options": "User", "width": 180},
        {"label": "Checked On", "fieldname": "checked_on", "fieldtype": "Datetime", "width": 170},
        {"label": "Evidence", "fieldname": "evidence", "fieldtype": "Data", "width": 220},
        {"label": "Remarks", "fieldname": "remarks", "fieldtype": "Small Text", "width": 300}
    ]

    data = frappe.db.sql(
        """
        SELECT
            parent.name AS period,
            parent.company AS company,
            task.task_name,
            task.category,
            task.status,
            task.checked_by,
            task.checked_on,
            task.evidence,
            task.remarks
        FROM `tabMonthly Closing Task` task
        INNER JOIN `tabMonthly Closing Period` parent
            ON parent.name = task.parent
        ORDER BY parent.year DESC, parent.month DESC, task.idx ASC
        """,
        as_dict=True
    )

    return columns, data
