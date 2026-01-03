from odoo import fields, models, api, _
from odoo.exceptions import UserError


class StockPicking(models.Model):
    _inherit = "stock.picking"

    dest_stock_keeper_ids = fields.Many2many(
        'res.users',
        string='Destination Stock Keepers',
        compute='_compute_dest_stock_keeper_ids',
        store=False,
        help='Stock Keepers assigned to the destination location'
    )

    source_stock_keeper_ids = fields.Many2many(
        'res.users',
        string='Source Stock Keepers',
        compute='_compute_source_stock_keeper_ids',
        store=False,
        help='Stock Keepers assigned to the source location'
    )

    @api.depends('location_dest_id', 'location_dest_id.stock_keeper_ids')
    def _compute_dest_stock_keeper_ids(self):
        for picking in self:
            if picking.location_dest_id and picking.location_dest_id.stock_keeper_ids:
                picking.dest_stock_keeper_ids = picking.location_dest_id.stock_keeper_ids
            else:
                picking.dest_stock_keeper_ids = [(5, 0, 0)]

    @api.depends('location_id', 'location_id.stock_keeper_ids')
    def _compute_source_stock_keeper_ids(self):
        for picking in self:
            if picking.location_id and picking.location_id.stock_keeper_ids:
                picking.source_stock_keeper_ids = picking.location_id.stock_keeper_ids
            else:
                picking.source_stock_keeper_ids = [(5, 0, 0)]

    def button_validate(self):
        """Override button_validate to check Stock Keeper permissions for Internal Transfers, Receipts, and Deliveries"""
        for picking in self:
            current_user = self.env.user
            
            if picking.picking_type_code == 'internal':
                # Check if destination location has stock keepers assigned
                if not picking.location_dest_id:
                    raise UserError(_(
                        'Internal Transfer must have a destination location specified.'
                    ))
                
                if not picking.location_dest_id.stock_keeper_ids:
                    raise UserError(_(
                        'No Stock Keepers are assigned to the destination location "%s".\n'
                        'Please assign Stock Keepers to this location before validating Internal Transfers.'
                    ) % picking.location_dest_id.display_name)
                
                # Check if current user is a Stock Keeper for the destination location
                if current_user not in picking.location_dest_id.stock_keeper_ids:
                    raise UserError(_(
                        'You are not authorized to validate this Internal Transfer.\n'
                        'Only Stock Keepers assigned to the destination location "%s" can validate this transfer.\n'
                        'Assigned Stock Keepers: %s'
                    ) % (picking.location_dest_id.display_name, 
                         ', '.join(picking.location_dest_id.stock_keeper_ids.mapped('name'))))
            
            elif picking.picking_type_code == 'incoming':
                # For Receipts, check destination location (same as internal)
                if not picking.location_dest_id:
                    raise UserError(_(
                        'Receipt must have a destination location specified.'
                    ))
                
                if not picking.location_dest_id.stock_keeper_ids:
                    raise UserError(_(
                        'No Stock Keepers are assigned to the destination location "%s".\n'
                        'Please assign Stock Keepers to this location before validating Receipts.'
                    ) % picking.location_dest_id.display_name)
                
                # Check if current user is a Stock Keeper for the destination location
                if current_user not in picking.location_dest_id.stock_keeper_ids:
                    raise UserError(_(
                        'You are not authorized to validate this Receipt.\n'
                        'Only Stock Keepers assigned to the destination location "%s" can validate this receipt.\n'
                        'Assigned Stock Keepers: %s'
                    ) % (picking.location_dest_id.display_name, 
                         ', '.join(picking.location_dest_id.stock_keeper_ids.mapped('name'))))
            
            elif picking.picking_type_code == 'outgoing':
                # For Deliveries, check source location
                if not picking.location_id:
                    raise UserError(_(
                        'Delivery must have a source location specified.'
                    ))
                
                if not picking.location_id.stock_keeper_ids:
                    raise UserError(_(
                        'No Stock Keepers are assigned to the source location "%s".\n'
                        'Please assign Stock Keepers to this location before validating Deliveries.'
                    ) % picking.location_id.display_name)
                
                # Check if current user is a Stock Keeper for the source location
                if current_user not in picking.location_id.stock_keeper_ids:
                    raise UserError(_(
                        'You are not authorized to validate this Delivery.\n'
                        'Only Stock Keepers assigned to the source location "%s" can validate this delivery.\n'
                        'Assigned Stock Keepers: %s'
                    ) % (picking.location_id.display_name, 
                         ', '.join(picking.location_id.stock_keeper_ids.mapped('name'))))
            
            # Validate that received quantity doesn't exceed demand quantity
            for move in picking.move_ids_without_package:
                # Check if required fields exist on the move
                if not hasattr(move, 'product_uom_qty') or not hasattr(move, 'quantity'):
                    continue
                
                # Get demand quantity from stock move
                demand_qty = move.product_uom_qty
                
                # Get received quantity from stock move
                received_qty = move.quantity
                
                if received_qty > demand_qty:
                    raise UserError(_(
                        'Received quantity cannot exceed demand quantity.\n'
                        'Product: %s\n'
                        'Demand Quantity: %s %s\n'
                        'Received Quantity: %s %s'
                    ) % (
                        move.product_id.display_name,
                        demand_qty,
                        move.product_uom.name,
                        received_qty,
                        move.product_uom.name
                    ))
        
        return super().button_validate() 