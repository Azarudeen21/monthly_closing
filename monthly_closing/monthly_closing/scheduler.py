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
