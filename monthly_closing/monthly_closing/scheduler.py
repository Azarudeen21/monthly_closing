import frappe
from monthly_closing.monthly_closing.notifications import send_closing_notification


def daily_pending_task_reminders():
    if not frappe.db.get_single_value("Monthly Closing Settings", "enable_email_reminders"):
        return

    tasks = frappe.db.sql(
        """
        SELECT
            task.responsible_user,
            task.task_name,
            task.status,
            parent.name AS period,
            parent.company
        FROM `tabMonthly Closing Task` task
        INNER JOIN `tabMonthly Closing Period` parent
            ON parent.name = task.parent
        WHERE
            task.responsible_user IS NOT NULL
            AND task.status IN ('Pending', 'In Progress', 'Overdue')
            AND parent.docstatus = 0
        ORDER BY task.responsible_user, parent.name, task.idx
        """,
        as_dict=True
    )

    grouped = {}

    for task in tasks:
        grouped.setdefault(task.responsible_user, []).append(task)

    for user, user_tasks in grouped.items():
        rows = ""

        for task in user_tasks:
            rows += f"""
                <tr>
                    <td>{task.period}</td>
                    <td>{task.company}</td>
                    <td>{task.task_name}</td>
                    <td>{task.status}</td>
                </tr>
            """

        message = f"""
        <p>Dear User,</p>
        <p>You have pending Monthly Closing tasks.</p>

        <table border="1" cellpadding="6" cellspacing="0">
            <tr>
                <th>Period</th>
                <th>Company</th>
                <th>Task</th>
                <th>Status</th>
            </tr>
            {rows}
        </table>

        <p>Please complete them in ERPNext.</p>
        """

        send_closing_notification(
            subject="Pending Monthly Closing Tasks",
            message=message,
            recipients=[user]
        )


def auto_create_monthly_closing_period():
    settings_template = frappe.db.get_single_value(
        "Monthly Closing Settings",
        "default_closing_template"
    )

    if not settings_template:
        return

    today = frappe.utils.getdate()
    month = today.strftime("%B")
    year = today.year

    template = frappe.get_doc("Monthly Closing Template", settings_template)

    for company in frappe.get_all("Company", pluck="name"):
        existing = frappe.db.exists(
            "Monthly Closing Period",
            {
                "company": company,
                "month": month,
                "year": year
            }
        )

        if existing:
            continue

        doc = frappe.new_doc("Monthly Closing Period")
        doc.company = company
        doc.month = month
        doc.year = year
        doc.closing_template = settings_template
        doc.status = "Draft"
        doc.approval_status = "Draft"

        for task in template.tasks:
            doc.append("tasks", {
                "task_name": task.task_name,
                "category": task.category,
                "responsible_user": task.default_responsible_user,
                "status": "Pending",
                "priority": "Medium",
                "mandatory": 1
            })

        doc.insert(ignore_permissions=True)
