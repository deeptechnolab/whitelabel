frappe.ui.form.on('Sales Partner', {
	refresh(frm) {
		if (!frm.is_new()) {
			frm.add_custom_button('Create Company', function () {
				frappe.model.open_mapped_doc({
					method: 'distribution_management_system.public.py.salesPartner.salesPartnerCompany',
					source_name: frm.doc.name 
				});
			});
		}

		frm.set_query('territory', () => {
			return {
				filters: {
					custom_territory_type: 'Country'
				}
			};
		});
	}
});
