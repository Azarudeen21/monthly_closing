frappe.ui.form.on("Monthly Closing Period", {
    refresh(frm) {
        if (!frm.is_new()) {
            frm.add_custom_button("Run Closing Check", () => {
                frappe.call({
                    method: "monthly_closing.monthly_closing.doctype.monthly_closing_period.monthly_closing_period.run_closing_checks",
                    args: {
                        period: frm.doc.name
                    },
                    freeze: true,
                    freeze_message: "Running closing checks...",
                    callback(r) {
                        if (r.message) {
                            frappe.msgprint(r.message.message);
                            frm.reload_doc();
                        }
                    }
                });
            });
        }
    },

    closing_template(frm) {
        if (!frm.doc.closing_template) {
            return;
        }

        frappe.call({
            method: "monthly_closing.monthly_closing.doctype.monthly_closing_period.monthly_closing_period.get_template_tasks",
            args: {
                template: frm.doc.closing_template
            },
            callback(r) {
                if (!r.message) {
                    return;
                }

                frm.clear_table("tasks");

                r.message.forEach(task => {
                    let row = frm.add_child("tasks");
                    row.task_name = task.task_name;
                    row.category = task.category;
                    row.responsible_user = task.responsible_user;
                    row.status = "Pending";
                });

                frm.refresh_field("tasks");
                frappe.msgprint("Tasks loaded from template.");
            }
        });
    }
});