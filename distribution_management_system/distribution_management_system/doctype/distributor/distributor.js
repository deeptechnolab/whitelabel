// Copyright (c) 2025, Sanskar Technolabs and contributors
// For license information, please see license.txt

frappe.ui.form.on('Distributor', {
	refresh (frm) {
		if (frm.doc.status !== 'Synced') {
			frm.set_intro(__('This distributor hasn`t been synced to any instance!'))
		} else {
			frm.set_intro(__('This distributor has been synced!'))
		}
		frm.add_custom_button(
			__('Sync Distributor'),
			function () {
				instanceDialog(frm)
			},
			__('Actions')
		)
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

// Instance Details Dialog
function instanceDialog (frm) {
	const d = new frappe.ui.Dialog({
		title: __('Server Config'),
		size: 'medium',
		fields: [
			{
				label: __('Company Name'),
				fieldname: 'company_name',
				fieldtype: 'Data',
				default: frm.doc.distributor_name,
				read_only: 1
			},
			{
				label: __('Email Id'),
				fieldname: 'email_id',
				fieldtype: 'Data',
				read_only: 1
			},
			{
				label: __('Server'),
				fieldname: 'server',
				fieldtype: 'Link',
				options: 'Instances',
				reqd: 1,
				onchange: () => {
					const server = d.get_value('server')
					if (!server) return

					frappe.db.get_value('Instances', server, 'instance').then(r => {
						if (r.message) {
							d.set_value('instance_url', r.message.instance)
						}
					})
				}
			},
			{
				label: __('Instance URL'),
				fieldname: 'instance_url',
				fieldtype: 'Data',
				read_only: 1
			}
		],
		primary_action_label: __('Sync'),
		primary_action: values => {
			frappe.dom.freeze(__('Syncing distributor...'))

			frappe.call({
				method: 'distribution_management_system.utils.syncDistributor.syncDistributorOnServer',
				args: {
					...values,
					distributor_name: frm.doc.distributor_name,
					gstin: frm.doc.gstin,
					pan: frm.doc.pan,
					leadId: frm.doc.id,
					recordId: frm.doc.name
				},
				callback: r => {
					frappe.dom.unfreeze()
					d.hide()

					if (r.exc) {
						frappe.msgprint({
							title: __('Error'),
							message: __('An error occurred while syncing distributor.'),
							indicator: 'red'
						})
						return
					}

					if (r.message?.status === 'success') {
						frappe.msgprint({
							title: __('Success'),
							message: __('Distributor synced successfully.'),
							indicator: 'green'
						})
						frm.set_value('status', 'Synced')
						frm.save()
					} else {
						frappe.msgprint({
							title: __('Info'),
							message: __('Sync finished but there are some issues'),
							indicator: 'blue'
						})
						frm.set_value('status', 'Synced')
						frm.save()
					}
				},
				error: err => {
					frappe.dom.unfreeze()
					frappe.msgprint({
						title: __('Request Failed'),
						message: __('Could not connect to server. Check console for details.'),
						indicator: 'red'
					})
					console.error(err)
				}
			})
		}
	})

	// Fetch Email Id
	frappe.db.get_value('Lead', frm.doc.id, 'email_id').then(r => {
		if (r.message) {
			d.set_value('email_id', r.message.email_id)
			addEditableIcon(d.fields_dict.email_id.$input_wrapper[0], d)
		}
	})

	d.show()
}

// Email Id UI
function addEditableIcon (wrapper, d) {
	if (!wrapper) return

	wrapper.classList.add('position-relative')

	const pencilIcon = document.createElement('span')
	pencilIcon.innerHTML = '<i class="fa fa-pencil"></i>'
	Object.assign(pencilIcon.style, {
		position: 'absolute',
		right: '10px',
		top: '50%',
		transform: 'translateY(-50%)',
		cursor: 'pointer'
	})

	pencilIcon.addEventListener('click', () => {
		const emailField = d.get_field('email_id')
		emailField.df.read_only = !emailField.df.read_only
		emailField.refresh()
	})

	wrapper.appendChild(pencilIcon)
}
