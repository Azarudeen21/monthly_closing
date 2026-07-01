frappe.ui.form.on("Monthly Closing Period", {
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