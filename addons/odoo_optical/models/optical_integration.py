# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

# List of all prescription fields for easy iteration
PRESCRIPTION_FIELDS = [
    'od_sphere', 'od_cylinder', 'od_axis', 'od_add', 'od_cl', 'od_prism',
    'os_sphere', 'os_cylinder', 'os_axis', 'os_add', 'os_cl', 'os_prism',
    'ipd'
]


# -------------------------------------------------------------------------
# 1. Eye Test History on Invoice Line (Snapshot Model)
# -------------------------------------------------------------------------
class OpticalInvoiceLineHistory(models.Model):
    _name = 'optical.invoice.line.history'
    _description = 'Historical Eye Test Data on Invoice Line'

    move_line_id = fields.Many2one('account.move.line', string='Invoice Line', required=True, ondelete='cascade')

    # Store the prescription details as a snapshot (read-only fields)
    od_sphere = fields.Float(string='OD SPH', digits=(4, 2), readonly=True)
    od_cylinder = fields.Float(string='OD CYL', digits=(4, 2), readonly=True)
    od_axis = fields.Integer(string='OD AXIS', readonly=True)
    od_add = fields.Float(string='OD ADD', digits=(4, 2), readonly=True)
    od_cl = fields.Float(string='OD CL', digits=(4, 2), readonly=True)
    od_prism = fields.Float(string='OD PRISM', digits=(4, 2), readonly=True)

    os_sphere = fields.Float(string='OS SPH', digits=(4, 2), readonly=True)
    os_cylinder = fields.Float(string='OS CYL', digits=(4, 2), readonly=True)
    os_axis = fields.Integer(string='OS AXIS', readonly=True)
    os_add = fields.Float(string='OS ADD', digits=(4, 2), readonly=True)
    os_cl = fields.Float(string='OS CL', digits=(4, 2), readonly=True)
    os_prism = fields.Float(string='OS PRISM', digits=(4, 2), readonly=True)

    ipd = fields.Float(string='IPD', digits=(4, 2), readonly=True)


# -------------------------------------------------------------------------
# 2. Core Model Extensions (Sale, Account, POS)
# -------------------------------------------------------------------------

# Helper function to define prescription fields on core models
def _define_prescription_fields():
    fields_dict = {}
    for field_name in PRESCRIPTION_FIELDS:
        # Use the same field definition as in optical.eye.test
        if 'axis' in field_name:
            fields_dict[field_name] = fields.Integer(string=field_name.replace('_', ' ').upper())
        elif 'ipd' in field_name:
            fields_dict[field_name] = fields.Float(string='IPD', digits=(4, 2))
        else:
            fields_dict[field_name] = fields.Float(string=field_name.replace('_', ' ').upper(), digits=(4, 2))
    return fields_dict


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # Checkbox to enable prescription entry
    has_eye_test = fields.Boolean(string='Eye Test Required', default=False, tracking=True)

    # Fields to hold the prescription data temporarily/for snapshot
    # These fields are defined dynamically
    _inherit_fields = _define_prescription_fields()
    for name, field in _inherit_fields.items():
        vars()[name] = field

    # This field is now used to link to the *newly created* eye test record
    eye_test_id = fields.Many2one('optical.eye.test', string='Eye Test Record', tracking=True,
                                  help="The eye test record created from this sales order.")

    def _prepare_invoice(self):
        # 1. Create the Eye Test Record before preparing the invoice
        if self.has_eye_test and not self.eye_test_id:
            test_vals = {
                'patient_id': self.partner_id.id,
                'test_date': fields.Date.today(),
            }
            # Copy prescription fields from sale.order to optical.eye.test
            for field in PRESCRIPTION_FIELDS:
                test_vals[field] = self[field]

            new_test = self.env['optical.eye.test'].create(test_vals)
            self.eye_test_id = new_test.id

        # 2. Pass the eye_test_id to the created invoice
        invoice_vals = super(SaleOrder, self)._prepare_invoice()
        invoice_vals['eye_test_id'] = self.eye_test_id.id
        return invoice_vals


class AccountMove(models.Model):
    _inherit = 'account.move'

    # Checkbox to enable prescription entry (inherited from Sale/POS)
    has_eye_test = fields.Boolean(string='Eye Test Required', related='invoice_origin_id.has_eye_test', readonly=True,
                                  store=True)

    # Fields to hold the prescription data (inherited from Sale/POS or entered directly)
    _inherit_fields = _define_prescription_fields()
    for name, field in _inherit_fields.items():
        vars()[name] = field

    # Link to the Eye Test Record
    eye_test_id = fields.Many2one('optical.eye.test', string='Eye Test Record', tracking=True,
                                  help="The eye test record created from the source document.")


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    optical_history_ids = fields.One2many('optical.invoice.line.history', 'move_line_id', string='Eye Test Snapshot',
                                          help="Snapshot of the eye test prescription at the time of invoicing.")

    @api.model_create_multi
    def create(self, vals_list):
        lines = super(AccountMoveLine, self).create(vals_list)

        # Logic to create the historical snapshot
        for line in lines:
            move = line.move_id
            if move.eye_test_id:
                test = move.eye_test_id

                # Prepare snapshot values
                snapshot_vals = {'move_line_id': line.id}
                for field in PRESCRIPTION_FIELDS:
                    snapshot_vals[field] = test[field]

                self.env['optical.invoice.line.history'].create(snapshot_vals)
        return lines


class PosOrder(models.Model):
    _inherit = 'pos.order'

    # Checkbox to enable prescription entry
    has_eye_test = fields.Boolean(string='Eye Test Required', default=False, tracking=True)

    # Fields to hold the prescription data temporarily/for snapshot
    _inherit_fields = _define_prescription_fields()
    for name, field in _inherit_fields.items():
        vars()[name] = field

    # Link to the Eye Test Record
    eye_test_id = fields.Many2one('optical.eye.test', string='Eye Test Record', tracking=True,
                                  help="The eye test record created from this POS order.")

    def _prepare_invoice_vals(self):
        # 1. Create the Eye Test Record before preparing the invoice
        if self.has_eye_test and not self.eye_test_id:
            test_vals = {
                'patient_id': self.partner_id.id,
                'test_date': fields.Date.today(),
            }
            # Copy prescription fields from pos.order to optical.eye.test
            for field in PRESCRIPTION_FIELDS:
                test_vals[field] = self[field]

            new_test = self.env['optical.eye.test'].create(test_vals)
            self.eye_test_id = new_test.id

        # 2. Pass the eye_test_id to the created invoice from POS
        invoice_vals = super(PosOrder, self)._prepare_invoice_vals()
        invoice_vals['eye_test_id'] = self.eye_test_id.id
        return invoice_vals
