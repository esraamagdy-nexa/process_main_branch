# Nexa Access Rights Module

This Odoo module provides comprehensive access rights and control for product, project, accounting operations, purchase requests, and scrap operations with enhanced confirmation workflows.

## Features

### Access Rights Groups
- **Product Creator**: Users can create products
- **Product Category Creator**: Users can create product categories  
- **Project Creator**: Users can create projects
- **Invoice Confirmer**: Users can confirm invoices
- **Payment Confirmer**: Users can confirm payments
- **Bill Confirmer**: Users can confirm bills
- **Journal Entry Confirmer**: Users can confirm journal entries

### Reset to Draft Access Rights
- **Reset to Draft (Invoice/Bill)**: Users can reset invoices and bills to draft
- **Reset to Draft (Payment)**: Users can reset payments to draft
- **Reset to Draft (Journal Entry)**: Users can reset journal entries to draft

### Access Control Groups
- **Team Leader**: Team leaders can view and manage their direct team members based on manager hierarchy
- **Scrap Approver**: Users can approve scrap operations

### Enhanced Confirmation Workflow

When a user without proper confirmation rights tries to confirm a transaction, the system:

1. **Creates Activities**: Automatically creates activities for users who have the required confirmation rights
2. **Shows Warning Message**: Displays a popup warning with the names of users who can confirm the transaction
3. **Prevents Confirmation**: Blocks the confirmation until a user with proper rights confirms it

### Team Leader Access Control for Purchase Requests

Team leaders have restricted access to Purchase Requests:
- Can only view their team's Purchase Requests
- Can see all their approved PR and their requested PR
- Requested by field fills employee by default
- Employee field fills approver by default with employee's manager
- Based on manager hierarchy in HR module

### Scrap Operations Approval

Enhanced scrap operations with approval workflow:
- Access rights for scrap approvers
- Activity creation for approval requests on action_validate
- Confirmation wizard for users without scrap approval rights
- Automatic activity completion when scrap is validated

### Reset to Draft Button Control

The module provides intelligent button visibility control for reset to draft functionality:
- **Button Visibility**: Reset to draft buttons are only visible to users with appropriate group membership
- **Original Behavior Preserved**: Maintains all original button conditions (e.g., hidden when state is 'draft')
- **Combined Logic**: Button is hidden if user lacks group membership OR original conditions are met
- **Security**: Prevents unauthorized users from seeing reset to draft buttons
- **Dynamic Control**: Button visibility is calculated in real-time based on user permissions

### Activity Creation

The module automatically creates activities for the following confirmation types:
- **Invoice Confirmation**: Creates activities for Invoice Confirmer users
- **Bill Confirmation**: Creates activities for Bill Confirmer users  
- **Payment Confirmation**: Creates activities for Payment Confirmer users
- **Journal Entry Confirmation**: Creates activities for Journal Entry Confirmer users
- **Scrap Approval**: Creates activities for Scrap Approver users

### Warning Messages

The warning messages follow this format:
- Single user: "Please contact Ahmed to confirm the transaction."
- Two users: "Please contact Ahmed & Hassan to confirm the transaction."
- Multiple users: "Please contact Ahmed, Hassan & Sara to confirm the transaction."

## Installation

1. Install the module in Odoo
2. Assign users to the appropriate confirmation groups
3. The system will automatically handle permission checks and activity creation

## Usage

### For Regular Users
When trying to confirm a transaction without proper rights:
1. A warning popup will appear with the names of users who can confirm
2. Activities will be created for those users automatically
3. The transaction will not be confirmed until a user with proper rights confirms it

### For Confirmer Users
Users with confirmation rights will:
1. See activities in their activity list for pending confirmations
2. Be able to confirm transactions directly
3. Have the activities marked as done after confirmation

## Technical Details

### Dependencies
- base
- product
- project  
- account
- purchase
- sale
- mail (for activities)
- stock (for scrap operations)
- purchase_request (for purchase request access control)
- nx_purchase_request_extend (for extended purchase request functionality)

### Models
- `account.move`: Enhanced with confirmation checks, activity creation, and reset to draft access control
- `account.payment`: Enhanced with confirmation checks, activity creation, and reset to draft access control
- `product.template`: Enhanced with creation permission checks
- `product.category`: Enhanced with creation permission checks
- `project.project`: Enhanced with creation permission checks
- `purchase.request`: Enhanced with team leader access control and default field population
- `stock.scrap`: Enhanced with approval workflow and activity creation
- `stock.warn.insufficient.qty.scrap`: Enhanced to complete approval activities
- `nexa.confirmation.wizard`: Unified popup wizard for warning messages

### Reset to Draft Features
- **Boolean Fields**: Computed fields that determine button visibility based on user group membership
- **View Inheritance**: Smart view inheritance that preserves original button behavior while adding security
- **Access Control**: Model-level access control that prevents unauthorized reset to draft operations
- **Button Visibility**: Dynamic button visibility based on user permissions and record state

### Security
- Custom security groups for each confirmation type
- Activity access rights for confirmer users
- Proper permission checks before confirmation

## Configuration

To configure the module:

1. Go to Settings > Users & Companies > Users
2. Assign users to the appropriate groups:
   
   **Access Rights Groups:**
   - Product Creator
   - Product Category Creator
   - Project Creator
   - Invoice Confirmer
   - Bill Confirmer  
   - Payment Confirmer
   - Journal Entry Confirmer
   
   **Reset to Draft Access Rights:**
   - Reset to Draft (Invoice/Bill)
   - Reset to Draft (Payment)
   - Reset to Draft (Journal Entry)
   
   **Access Control Groups:**
   - Team Leader
   - Scrap Approver

3. For Team Leader functionality:
   - Ensure proper manager hierarchy is set up in HR > Employees
   - Team leaders will automatically see only their team's purchase requests

4. For Scrap approval:
   - Assign scrap approver rights to relevant users
   - Users without scrap approval rights will see confirmation wizard and activities will be created

The system will automatically handle the rest of the workflow.