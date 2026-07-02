import frappe


def execute(filters=None):
    columns = [
        {"label": "Responsible User", "fieldname": "responsible_user", "fieldtype": "Link", "options": "User", "width": 220},
        {"label": "Total Tasks", "fieldname": "total_tasks", "fieldtype": "Int", "width": 120},
        {"label": "Completed", "fieldname": "completed_tasks", "fieldtype": "Int", "width": 120},
        {"label": "Pending", "fieldname": "pending_tasks", "fieldtype": "Int", "width": 120},
        {"label": "Completion %", "fieldname": "completion_percentage", "fieldtype": "Percent", "width": 120}
    ]

    data = frappe.db.sql(
        """
        SELECT
            IFNULL(task.responsible_user, 'Unassigned') AS responsible_user,
            COUNT(*) AS total_tasks,
            SUM(CASE WHEN task.status = 'Completed' THEN 1 ELSE 0 END) AS completed_tasks,
            SUM(CASE WHEN task.status NOT IN ('Completed', 'Not Applicable') THEN 1 ELSE 0 END) AS pending_tasks
        FROM `tabMonthly Closing Task` task
        INNER JOIN `tabMonthly Closing Period` parent
            ON parent.name = task.parent
        GROUP BY IFNULL(task.responsible_user, 'Unassigned')
        ORDER BY pending_tasks DESC, total_tasks DESC
        """,
        as_dict=True
    )

    for row in data:
        if row.total_tasks:
            row.completion_percentage = (row.completed_tasks / row.total_tasks) * 100
        else:
            row.completion_percentage = 0

    return columns, data
