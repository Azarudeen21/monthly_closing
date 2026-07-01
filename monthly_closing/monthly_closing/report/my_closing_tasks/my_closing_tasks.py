import frappe


def execute(filters=None):
    user = frappe.session.user

    columns = [
        {"label": "Period", "fieldname": "period", "fieldtype": "Link", "options": "Monthly Closing Period", "width": 220},
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 180},
        {"label": "Task", "fieldname": "task_name", "fieldtype": "Data", "width": 260},
        {"label": "Category", "fieldname": "category", "fieldtype": "Data", "width": 120},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 120},
        {"label": "Priority", "fieldname": "priority", "fieldtype": "Data", "width": 100},
        {"label": "Due Date", "fieldname": "due_date", "fieldtype": "Date", "width": 120},
        {"label": "Remarks", "fieldname": "remarks", "fieldtype": "Small Text", "width": 300}
    ]

    data = frappe.db.sql(
        """
        SELECT
            parent.name AS period,
            parent.company AS company,
            task.task_name AS task_name,
            task.category AS category,
            task.status AS status,
            task.priority AS priority,
            task.due_date AS due_date,
            task.remarks AS remarks
        FROM `tabMonthly Closing Task` task
        INNER JOIN `tabMonthly Closing Period` parent
            ON parent.name = task.parent
        WHERE task.responsible_user = %s
        ORDER BY parent.year DESC, parent.month DESC, task.idx ASC
        """,
        user,
        as_dict=True
    )

    return columns, data
