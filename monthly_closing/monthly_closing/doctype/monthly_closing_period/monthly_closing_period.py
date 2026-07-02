import frappe
from frappe.model.document import Document

from monthly_closing.monthly_closing.checks.finance import run_finance_check
from monthly_closing.monthly_closing.checks.inventory import run_inventory_check
from monthly_closing.monthly_closing.checks.payroll import run_payroll_check
from monthly_closing.monthly_closing.checks.tax import run_tax_check
from monthly_closing.monthly_closing.checks.final import run_final_check
from monthly_closing.monthly_closing.notifications import notify_approver, notify_task_users


APPROVER_ROLES = ["System Manager", "Accounts Manager", "Finance Manager"]


class MonthlyClosingPeriod(Document):
    def validate(self):
        self.set_closing_period_name()
        self.calculate_closing_percentage()
        self.validate_evidence_required()


    def validate_evidence_required(self):
        require_evidence = frappe.db.get_single_value(
            "Monthly Closing Settings",
            "require_evidence"
        )

        if not require_evidence:
            return

        missing_evidence = [
            task.task_name for task in self.tasks
            if task.status == "Completed" and not task.evidence
        ]

        if missing_evidence:
            frappe.throw(
                "Evidence is required for completed tasks: "
                + ", ".join(missing_evidence)
            )

    def before_submit(self):
        pending_tasks = [
            task.task_name for task in self.tasks
            if task.status not in ["Completed", "Not Applicable"]
        ]

        if pending_tasks:
            frappe.throw(
                "Cannot submit Monthly Closing Period. Pending tasks: "
                + ", ".join(pending_tasks)
            )

        if self.approval_status != "Approved":
            frappe.throw("Monthly Closing Period must be approved before submit.")

        self.status = "Approved"

    def set_closing_period_name(self):
        if self.company and self.month and self.year:
            self.closing_period_name = f"{self.company} - {self.month} {self.year}"

    def calculate_closing_percentage(self):
        if not self.tasks:
            self.closing_percentage = 0
            return

        completed = len([task for task in self.tasks if task.status == "Completed"])
        self.closing_percentage = (completed / len(self.tasks)) * 100


@frappe.whitelist()
def get_template_tasks(template):
    if not template:
        return []

    template_doc = frappe.get_doc("Monthly Closing Template", template)

    return [
        {
            "task_name": task.task_name,
            "category": task.category,
            "responsible_user": task.default_responsible_user,
            "due_days": task.due_days
        }
        for task in template_doc.tasks
    ]


@frappe.whitelist()
def run_closing_checks(period):
    doc = frappe.get_doc("Monthly Closing Period", period)

    for task in doc.tasks:
        run_finance_check(task, doc.company)
        run_inventory_check(task, doc.company)
        run_payroll_check(task, doc.company)
        run_tax_check(task, doc.company)
        run_final_check(task, doc.company)

    doc.calculate_closing_percentage()
    doc.save(ignore_permissions=True)
    notify_task_users(doc)

    return {
        "message": "Closing checks completed",
        "closing_percentage": doc.closing_percentage
    }


def user_can_approve():
    roles = frappe.get_roles(frappe.session.user)
    return any(role in roles for role in APPROVER_ROLES)


@frappe.whitelist()
def submit_for_approval(period):
    doc = frappe.get_doc("Monthly Closing Period", period)

    pending_tasks = [
        task.task_name for task in doc.tasks
        if task.status not in ["Completed", "Not Applicable"]
    ]

    if pending_tasks:
        frappe.throw(
            "Cannot submit for approval. Pending tasks: "
            + ", ".join(pending_tasks)
        )

    doc.approval_status = "Pending Approval"
    doc.status = "Completed"
    doc.save(ignore_permissions=True)
    notify_approver(doc)

    return {"message": "Submitted for approval"}


@frappe.whitelist()
def approve_closing(period):
    if not user_can_approve():
        frappe.throw("You are not allowed to approve this closing period.")

    doc = frappe.get_doc("Monthly Closing Period", period)

    if doc.approval_status != "Pending Approval":
        frappe.throw("Only periods pending approval can be approved.")

    doc.approval_status = "Approved"
    doc.status = "Approved"
    doc.approved_by = frappe.session.user
    doc.approved_on = frappe.utils.now()
    doc.save(ignore_permissions=True)

    return {"message": "Monthly Closing approved"}


@frappe.whitelist()
def reject_closing(period, remarks=None):
    if not user_can_approve():
        frappe.throw("You are not allowed to reject this closing period.")

    doc = frappe.get_doc("Monthly Closing Period", period)

    if doc.approval_status != "Pending Approval":
        frappe.throw("Only periods pending approval can be rejected.")

    doc.approval_status = "Rejected"
    doc.status = "In Progress"
    doc.approval_remarks = remarks or "Rejected"
    doc.save(ignore_permissions=True)

    return {"message": "Monthly Closing rejected"}
