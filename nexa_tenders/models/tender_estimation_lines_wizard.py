from odoo import api, fields, models


class TenderEstimationLinesWizard(models.TransientModel):
    """Wizard for viewing all estimation lines of a tender grouped by Division"""
    _name = 'tender.estimation.lines.wizard'
    _description = 'Tender Estimation Lines Wizard'

    tender_id = fields.Many2one('tender', string='Tender', required=True, readonly=True)
    estimation_line_ids = fields.One2many(
        'tender.estimation.lines.wizard.line',
        'wizard_id',
        string='Estimation Lines'
    )

    @api.model
    def default_get(self, fields_list):
        """Load all estimation lines for the tender grouped by division (only from activated divisions)"""
        res = super().default_get(fields_list)
        active_id = self.env.context.get('active_id')
        
        if active_id:
            tender = self.env['tender'].browse(active_id)
            res['tender_id'] = tender.id
            
            # Get only activated division models
            division_models = tender._get_activated_division_models()
            
            # Collect all estimation lines grouped by division
            estimation_lines = []
            for div_model in division_models:
                # Get all division lines for this tender
                division_lines = self.env[div_model].search([('tender_id', '=', tender.id)])
                
                for division_line in division_lines:
                    # Get estimation lines for this division line
                    division_line_ref = f'{div_model},{division_line.id}'
                    est_lines = self.env['estimation.line'].search([
                        ('division_line_id', '=', division_line_ref)
                    ])
                    
                    for est_line in est_lines:
                        # Get division name
                        division_name = division_line.master_division_id.name_en if division_line.master_division_id else div_model
                        estimation_lines.append((0, 0, {
                            'estimation_line_id': est_line.id,
                            'division_name': division_name,
                            'division_line_code': division_line.code or '',
                            'division_line_item_name': division_line.item_name or '',
                            'analytical_account': est_line.analytical_account.id,
                            'quantity': est_line.quantity,
                            'price': est_line.price,
                            'total': est_line.total,
                        }))
            
            res['estimation_line_ids'] = estimation_lines
        
        return res


class TenderEstimationLinesWizardLine(models.TransientModel):
    """Lines in the tender estimation lines wizard"""
    _name = 'tender.estimation.lines.wizard.line'
    _description = 'Tender Estimation Lines Wizard Line'
    _order = 'division_name, division_line_code'

    wizard_id = fields.Many2one('tender.estimation.lines.wizard', string='Wizard', required=True, ondelete='cascade')
    estimation_line_id = fields.Many2one('estimation.line', string='Estimation Line', required=True, ondelete='cascade')
    division_name = fields.Char(string='Division', readonly=True)
    division_line_code = fields.Char(string='Division Line Code', readonly=True)
    division_line_item_name = fields.Char(string='Division Line Item', readonly=True)
    analytical_account = fields.Many2one(
        'account.analytic.account', 
        string='Analytical Account'
    )
    available_analytical_account_ids = fields.Many2many(
        'account.analytic.account',
        compute='_compute_available_analytical_account_ids',
        string='Available Analytical Accounts'
    )
    quantity = fields.Float(string='Quantity')
    price = fields.Float(string='Price')
    total = fields.Float(string='Total', compute='_compute_total', readonly=True)
    
    @api.depends('quantity', 'price')
    def _compute_total(self):
        """Compute total as quantity * price"""
        for record in self:
            record.total = record.quantity * record.price
    
    def write(self, vals):
        """Update the actual estimation line when wizard line is updated"""
        result = super().write(vals)
        # Update the actual estimation line
        for record in self:
            if record.estimation_line_id:
                update_vals = {}
                if 'analytical_account' in vals:
                    update_vals['analytical_account'] = vals['analytical_account']
                if 'quantity' in vals:
                    update_vals['quantity'] = vals['quantity']
                if 'price' in vals:
                    update_vals['price'] = vals['price']
                if update_vals:
                    record.estimation_line_id.write(update_vals)
        return result

