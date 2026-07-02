import json
import frappe


def setup_workspace():
    workspace_name = "Monthly Closing"

    if frappe.db.exists("Workspace", workspace_name):
        doc = frappe.get_doc("Workspace", workspace_name)
    else:
        doc = frappe.new_doc("Workspace")
        doc.name = workspace_name

    doc.title = "Monthly Closing"
    doc.label = "Monthly Closing"
    doc.module = "Monthly Closing"
    doc.app = "monthly_closing"
    doc.public = 1
    doc.is_hidden = 0
    doc.icon = "calendar"
    doc.type = "Workspace"

    doc.content = json.dumps([
        {"type": "header", "data": {"text": "Monthly Closing"}},
        {"type": "shortcut", "data": {"shortcut_name": "Monthly Closing Dashboard"}},
        {"type": "shortcut", "data": {"shortcut_name": "Monthly Closing Period"}},
        {"type": "shortcut", "data": {"shortcut_name": "Monthly Closing Template"}},
        {"type": "shortcut", "data": {"shortcut_name": "Monthly Closing Settings"}},
        {"type": "header", "data": {"text": "Reports"}},
        {"type": "shortcut", "data": {"shortcut_name": "Monthly Closing Summary"}},
        {"type": "shortcut", "data": {"shortcut_name": "Pending Closing Tasks"}},
        {"type": "shortcut", "data": {"shortcut_name": "My Closing Tasks"}},
        {"type": "shortcut", "data": {"shortcut_name": "Monthly Closing User Performance"}},
        {"type": "shortcut", "data": {"shortcut_name": "Monthly Closing Category Summary"}},
        {"type": "shortcut", "data": {"shortcut_name": "Monthly Closing Audit Report"}}
    ])

    doc.set("shortcuts", [])

    shortcuts = [
        ("Monthly Closing Dashboard", "Page", "monthly-closing-dashboard"),
        ("Monthly Closing Period", "DocType", "Monthly Closing Period"),
        ("Monthly Closing Template", "DocType", "Monthly Closing Template"),
        ("Monthly Closing Settings", "DocType", "Monthly Closing Settings"),
        ("Monthly Closing Summary", "Report", "Monthly Closing Summary"),
        ("Pending Closing Tasks", "Report", "Pending Closing Tasks"),
        ("My Closing Tasks", "Report", "My Closing Tasks"),
        ("Monthly Closing User Performance", "Report", "Monthly Closing User Performance"),
        ("Monthly Closing Category Summary", "Report", "Monthly Closing Category Summary"),
        ("Monthly Closing Audit Report", "Report", "Monthly Closing Audit Report"),
    ]

    for label, link_type, link_to in shortcuts:
        row = {
            "label": label,
            "type": link_type,
            "link_to": link_to
        }
        if link_type == "Report":
            row["report_ref_doctype"] = "Monthly Closing Period"
        doc.append("shortcuts", row)

    doc.save(ignore_permissions=True)
    frappe.db.commit()
