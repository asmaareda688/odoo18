# -*- coding: utf-8 -*-
{
    'name': 'Optical Management',
    'version': '18.0.1.0.0',
    'category': 'Sales/Point of Sale',
    'summary': 'Integrates Eye Test Management and Lens Details into Sales, POS, and Invoicing workflows.',
    'description': """
Optical / Eye Clinic Solution for Odoo 18.
==========================================
This module provides the necessary models and extensions to manage patient eye tests, link them to sales and invoices, and customize reports for optical businesses.

Key Features:
- Dedicated Eye Test record model.
- Integration with Sales Order, POS Order, and Invoices.
- Historical snapshot of prescription on invoice lines.
- Configuration for Lens Details Management.
- Customized print reports for Quotations and Invoices.
    """,
    'author': 'Asmaa Reda',
    'license': 'AGPL-3',
    'installable': True,
    'application': True,
    'depends': [
        'base',
        'sale_management',
        'account',
        'point_of_sale',
        'hr',        # For potential employee/optometrist linkage
        'product',   # For product attributes used in Lens Details
    ],
    'data': [
        # Security first
        'security/ir.model.access.csv',

        # Data and sequences
        'data/ir_sequence_data.xml',

        # Views
        'views/optical_eye_test_views.xml',
        'views/optical_integration_views.xml',

        # Reports (QWeb)
        'reports/sale_order_report_templates.xml',
        'reports/account_invoice_report_templates.xml',
        'reports/pos_report_templates.xml',
    ],
}
