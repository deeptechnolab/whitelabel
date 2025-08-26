// Copyright (c) 2025, Sanskar Technolabs and contributors
// For license information, please see license.txt

frappe.ui.form.on('Distributor', {
	refresh (frm) {
		if (!frm.doc.__unsaved) {
			frm.add_custom_button(
				__('Sync Distributor'),
				function () {
					instanceDialog(frm)
				},
				__('Actions')
			)
		}
	},
	gstin (frm) {
		india_compliance.set_gstin_status(frm.get_field('gstin'))
		frm.call('get_pan_from_gstin').then(() => {
			india_compliance.set_pan_status(frm.get_field('pan'))
		})
	},

	id (frm) {
		load_address_card(frm)
	},

	onload (frm) {
		if (frm.doc.id) {
			load_address_card(frm)
			load_contact_card(frm)
		}
	},

	add_address (frm) {
		frappe.new_doc('Address', {
			links: [
				{
					link_doctype: frm.doc.doctype,
					link_name: frm.doc.name
				}
			]
		})
	},

	add_contact (frm) {
		frappe.new_doc('Contact', {
			links: [
				{
					link_doctype: frm.doc.doctype,
					link_name: frm.doc.name
				}
			]
		})
	}
})

// Helper function to load address and phone cards
function load_address_card (frm) {
	frm.call('fetch_lead_details').then(r => {
		if (r.message.addr) {
			const desk_theme = frappe.boot.desk_theme
			const header_class =
				desk_theme === 'Dark' ? 'bg-light text-dark' : 'bg-primary text-white'
			const card_html = `
                <div class="card shadow-sm mb-3">
                    <div class="card-header ${header_class}">
                        <strong>Address</strong>
                    </div>
                    <div class="card-body p-3 text-dark">
                        ${r.message.addr}
                    </div>
                </div>
            `

			frm.set_df_property('address_html', 'options', card_html)
			frm.refresh_field('address_html')
		}
	})
}

function load_contact_card (frm) {
	frm.call('fetch_lead_details').then(r => {
		if (r.message.contact) {
			const desk_theme = frappe.boot.desk_theme
			const header_class =
				desk_theme === 'Dark' ? 'bg-light text-dark' : 'bg-primary text-white'
			const card_html = `
                <div class="card shadow-sm mb-3">
                    <div class="card-header ${header_class}">
                        <strong>Contact</strong>
                    </div>
                    <div class="card-body p-3 text-dark">
                        <p>${r.message.contact[0].full_name}</p>
                        <p>${r.message.contact[0].mobile_no}</p>
                    </div>
                </div>
            `
			frm.set_df_property('contact_html', 'options', card_html)
			frm.refresh_field('contact_html')
		}
	})
}

// Instance  details dialog
function instanceDialog (frm) {
	let d = new frappe.ui.Dialog({
		title: 'Server Config',
		fields: [
			{
				label: 'Company Name',
				fieldname: 'company_name',
				fieldtype: 'Data',
				default: frm.doc.distributor_name,
				read_only: 1
			},
			{
				label: 'Email Id',
				fieldname: 'email_id',
				fieldtype: 'Data',
				read_only: 1
			},
			{
				label: 'Server',
				fieldname: 'server',
				fieldtype: 'Link',
				options: 'Instances',
				reqd: 1,
				onchange: function () {
					let server = d.get_value('server')
					if (server) {
						frappe.db.get_value('Instances', server, 'instance').then(r => {
							if (r.message) {
								d.set_value('instance_url', r.message.instance)
							}
						})
					}
				}
			},
			{
				label: 'Instance URL',
				fieldname: 'instance_url',
				fieldtype: 'Data',
				read_only: 1
			}
		],
		size: 'medium',
		primary_action_label: 'Sync',
		primary_action (values) {
			frappe.dom.freeze(__('Syncing distributor...'))
			frappe.call({
				method: 'distribution_management_system.utils.syncDistributor.syncDistributorOnServer',
				args: {
					...values,
					distributor_name: frm.doc.distributor_name,
					gstin: frm.doc.gstin,
					pan: frm.doc.pan,
					leadId: frm.doc.id
				},
				callback: function (r) {
					if (!r.exc) {
						if (r.message && r.message.status === 'success') {
							frappe.msgprint({
								title: __('Success'),
								message: __('Distributor synced successfully.'),
								indicator: 'green'
							})
						} else {
							frappe.msgprint({
								title: __('Info'),
								message: JSON.stringify('Sync finished but there are some issues'),
								indicator: 'blue'
							})
						}
						frappe.dom.unfreeze();
						frm.set_value('status', 'Synced') 
						frm.save() 
					} else {
						frappe.msgprint({
							title: __('Error'),
							message: __('An error occurred while syncing distributor.'),
							indicator: 'red'
						})
					}
				},
				error: function (err) {
					frappe.msgprint({
						title: __('Request Failed'),
						message: __('Could not connect to server. Check console for details.'),
						indicator: 'red'
					})
					console.error(err)
				}
			})
			d.hide()
		}
	})
	frappe.db.get_value('Lead', frm.doc.id, 'email_id').then(r => {
		if (r.message) {
			d.set_value('email_id', r.message.email_id)
		}
	})
	d.show()
}
