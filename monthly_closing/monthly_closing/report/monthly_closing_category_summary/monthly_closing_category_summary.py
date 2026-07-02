import frappe


def execute(filters=None):
    columns = [
        {"label": "Category", "fieldname": "category", "fieldtype": "Data", "width": 180},
        {"label": "Total Tasks", "fieldname": "total_tasks", "fieldtype": "Int", "width": 120},
        {"label": "Completed", "fieldname": "completed_tasks", "fieldtype": "Int", "width": 120},
        {"label": "Pending", "fieldname": "pending_tasks", "fieldtype": "Int", "width": 120},
        {"label": "Completion %", "fieldname": "completion_percentage", "fieldtype": "Percent", "width": 120}
    ]

    data = frappe.db.sql(
        """
        SELECT
            IFNULL(task.category, 'Uncategorized') AS category,
            COUNT(*) AS total_tasks,
            SUM(CASE WHEN task.status = 'Completed' THEN 1 ELSE 0 END) AS completed_tasks,
            SUM(CASE WHEN task.status NOT IN ('Completed', 'Not Applicable') THEN 1 ELSE 0 END) AS pending_tasks
        FROM `tabMonthly Closing Task` task
        INNER JOIN `tabMonthly Closing Period` parent
            ON parent.name = task.parent
        GROUP BY IFNULL(task.category, 'Uncategorized')
        ORDER BY pending_tasks DESC, total_tasks DESC
        """,
        as_dict=True
    )

    for row in data:
        row.completion_percentage = (row.completed_tasks / row.total_tasks) * 100 if row.total_tasks else 0

    return columns, data
