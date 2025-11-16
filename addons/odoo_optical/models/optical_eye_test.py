from odoo import models, fields, api

class OpticalEyeTest(models.Model):
    _name = 'optical.eye.test'
    _description = 'Optical Eye Test Record'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'test_date desc, id desc'

    name = fields.Char(string='Test Reference', required=True, copy=False, readonly=True,
                       default=lambda self: self.env['ir.sequence'].next_by_code('optical.eye.test'))

    customer_id = fields.Many2one('res.partner', string='Customer', required=True, tracking=True,
                                 domain=[('is_company', '=', False)])

    test_date = fields.Date(string='Test Date', required=True, default=fields.Date.today(), tracking=True)

    # Detailed Prescription Fields (Sphere, Cylinder, Axis, Add, CL, Prism)
    # Right Eye (OD - Oculus Dexter)
    od_sphere = fields.Float(string='OD SPH', digits=(4, 2))
    od_cylinder = fields.Float(string='OD CYL', digits=(4, 2))
    od_axis = fields.Integer(string='OD AXIS', help='0 to 180 degrees')
    od_add = fields.Float(string='OD ADD', digits=(4, 2))
    od_cl = fields.Float(string='OD CL', digits=(4, 2))
    od_prism = fields.Float(string='OD PRISM', digits=(4, 2))

    # Left Eye (OS - Oculus Sinister)
    os_sphere = fields.Float(string='OS SPH', digits=(4, 2))
    os_cylinder = fields.Float(string='OS CYL', digits=(4, 2))
    os_axis = fields.Integer(string='OS AXIS', help='0 to 180 degrees')
    os_add = fields.Float(string='OS ADD', digits=(4, 2))
    os_cl = fields.Float(string='OS CL', digits=(4, 2))
    os_prism = fields.Float(string='OS PRISM', digits=(4, 2))

    # Interpupillary Distance (IPD)
    ipd = fields.Float(string='IPD', digits=(4, 2))

    # Other details
    notes = fields.Text(string='Notes')

    # Relational fields for history tracking
    sale_order_ids = fields.One2many('sale.order', 'eye_test_id', string='Sales Orders')
    invoice_ids = fields.One2many('account.move', 'eye_test_id', string='Invoices')

    @api.depends('patient_id', 'test_date')
    def _compute_display_name(self):
        for record in self:
            record.display_name = f"{record.name} - {record.patient_id.display_name} ({record.test_date})"

    # Constraint to ensure axis is between 0 and 180
    @api.constrains('od_axis', 'os_axis')
    def _check_axis_range(self):
        for record in self:
            if record.od_axis and (record.od_axis < 0 or record.od_axis > 180):
                raise models.ValidationError("Right Eye Axis must be between 0 and 180 degrees.")
            if record.os_axis and (record.os_axis < 0 or record.os_axis > 180):
                raise models.ValidationError("Left Eye Axis must be between 0 and 180 degrees.")


class ResPartner(models.Model):
    _inherit = 'res.partner'

    eye_test_history_ids = fields.One2many('optical.eye.test', 'patient_id', string='Eye Test History')
