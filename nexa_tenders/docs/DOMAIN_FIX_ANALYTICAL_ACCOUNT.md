# Analytical Account Domain Fix Documentation

## Overview
This document explains the fix for the analytical account domain filtering in `estimation.line` and `estimation.line.wizard.line` models, which filters analytical accounts based on the division line's item configuration.

---

## Problem Statement

### Initial Issue
The domain on the `analytical_account` field in both `estimation.line` and `estimation.line.wizard.line` was not working properly. Users could not see the filtered list of analytical accounts when:
1. Creating estimation lines in the wizard
2. Adding new lines to the wizard's One2many field

### Root Causes

#### 1. **Deprecated Domain Method Pattern (Odoo 18)**
The original implementation used callable domain methods:
```python
def _domain_analytical_account(self):
    """Domain function for analytical account"""
    if not self.division_line_id:
        return []
    # ... logic to build domain
    return [('id', 'in', account_ids)]

analytical_account = fields.Many2one(
    'account.analytic.account',
    domain=_domain_analytical_account  # ❌ Not supported in Odoo 18
)
```

**Problem:** Callable domain methods are evaluated at class definition time, not runtime. The method cannot access `self` data dynamically, so the domain never updates based on the current record's values.

#### 2. **Reference Field Dependency Issues**
The `@api.depends()` decorator was using dot notation on Reference fields:
```python
@api.depends('division_line_id', 'division_line_id.division_item_id', ...)  # ❌ KeyError: None
```

**Problem:** Reference fields can point to multiple models (div00, div01, div02, etc.). Odoo cannot resolve `division_line_id.division_item_id` because it doesn't know which model to use at dependency resolution time, resulting in `KeyError: None`.

#### 3. **New Lines in One2many Don't Have Parent Context**
When adding a new line in the wizard's `estimation_line_ids` One2many field:
- The `wizard_id` field isn't populated yet (transient state)
- Computed fields that depend on `wizard_id` return empty
- The domain has no data to filter with

---

## Solution Implementation

### 1. Dynamic String-Based Domains

**Replaced callable methods with string-based domains:**

```python
# ✅ Modern Odoo 18 approach
available_analytical_account_ids = fields.Many2many(
    'account.analytic.account',
    compute='_compute_available_analytical_account_ids',
    store=False  # Not stored, always fresh
)

analytical_account = fields.Many2one(
    'account.analytic.account',
    domain="[('id', 'in', available_analytical_account_ids)]"  # ✅ Dynamic domain
)
```

**How it works:**
- The domain string is evaluated by Odoo at runtime
- It references the computed field `available_analytical_account_ids`
- When the field updates, the domain automatically updates

### 2. Simplified Dependencies for Reference Fields

**Removed dot notation dependencies:**

```python
# estimation_line.py
@api.depends('division_line_id')  # ✅ Only depend on the Reference field itself
def _compute_available_analytical_account_ids(self):
    for record in self:
        if record.division_line_id:
            division_line = record.division_line_id
            # Use hasattr() to safely check for division_item_id
            if division_line and hasattr(division_line, 'division_item_id'):
                # ... extract analytical accounts
```

**Why this works:**
- Dependencies trigger when `division_line_id` changes
- The compute method manually navigates through the reference
- `hasattr()` safely checks if the referenced model has the expected field

### 3. Context-Based Fallback for New Lines

**Added dual-path resolution in wizard lines:**

#### A. Related Field for Existing Lines
```python
wizard_division_line_id = fields.Reference(
    related='wizard_id.division_line_id',
    readonly=True
)
```

#### B. Context Dependency for New Lines
```python
@api.depends('wizard_division_line_id')
@api.depends_context('default_division_line_id')  # ✅ Triggers on context changes
def _compute_available_analytical_account_ids(self):
    for record in self:
        # Path 1: Try related field (existing lines)
        division_line = record.wizard_division_line_id
        
        # Path 2: Try context (new lines)
        if not division_line:
            division_line_ref = self.env.context.get('default_division_line_id')
            if division_line_ref and ',' in str(division_line_ref):
                model_name, record_id = division_line_ref.split(',')
                division_line = self.env[model_name].browse(int(record_id))
        
        # Extract analytical accounts from division_line
        # ...
```

#### C. View Context Injection
```xml
<field name="estimation_line_ids" context="{'default_division_line_id': division_line_id}">
    <list string="Estimation Lines" editable="bottom">
        <field name="wizard_division_line_id" column_invisible="1"/>
        <field name="available_analytical_account_ids" column_invisible="1"/>
        <field name="analytical_account" required="1"/>
        <!-- ... -->
    </list>
</field>
```

**How it works:**
- The view passes `division_line_id` in the context when creating new lines
- Invisible fields ensure they're computed and available to the domain
- The compute method picks up the context value for new lines

---

## Workflow Demonstration

### Scenario 1: Editing Existing Lines

**Log Output:**
```
================================================================================
ESTIMATION LINE WIZARD: Computing available analytical accounts
Processing wizard line ID: NewId_0x7fc6fa34baf0 (origin: False)
  - wizard_division_line_id: div05(10,)                    ← ✅ Related field works
  - Division line has division_item_id: division.item(1,)
  - Found 4 analytical accounts: [' Adailiya Villa Project', ' Girls Center at Jaber Al Ahmed', 'AL Shaab Villa', 'Al Arabi Sport Club -  Bldg C']
  ✓ Result: 4 accounts available
================================================================================
```

**Flow:**
1. User opens wizard with existing lines
2. `wizard_division_line_id` (related field) is populated
3. Compute method uses the related field directly
4. 4 analytical accounts are filtered and available in the domain

### Scenario 2: Adding New Lines

**Log Output:**
```
================================================================================
ESTIMATION LINE WIZARD: Computing available analytical accounts
Processing wizard line ID: NewId_0x7fc6fa34b220 (origin: False)
  - wizard_division_line_id: None                          ← ⚠️ Related field empty
  - No wizard_division_line_id, checking context...        ← 🔄 Fallback triggered
  - default_division_line_id from context: div05,10        ← ✅ Context has the value
  - Loaded division_line from context: div05,10 -> div05(10,)
  - Division line has division_item_id: division.item(1,)
  - Found 4 analytical accounts: [' Adailiya Villa Project', ' Girls Center at Jaber Al Ahmed', 'AL Shaab Villa', 'Al Arabi Sport Club -  Bldg C']
  ✓ Result: 4 accounts available
================================================================================
```

**Flow:**
1. User clicks "Add a line" in the wizard
2. New line created but `wizard_id` not set yet
3. `wizard_division_line_id` returns `None`
4. Compute method falls back to context
5. Retrieves `default_division_line_id` from context
6. Loads the division line using the reference string
7. Same 4 analytical accounts are available

---

## Technical Architecture

### Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     ESTIMATION LINE WIZARD                       │
│                                                                  │
│  division_line_id: Reference (div05,10)                         │
│                          │                                       │
│                          │ context={'default_division_line_id': │
│                          │          division_line_id}           │
│                          ▼                                       │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │         ESTIMATION LINE WIZARD LINE (One2many)             │ │
│  │                                                            │ │
│  │  ┌──────────────────────────────────────────────────────┐ │ │
│  │  │ EXISTING LINE                                        │ │ │
│  │  │                                                      │ │ │
│  │  │  wizard_id: ✅ Set                                   │ │ │
│  │  │      ▼                                               │ │ │
│  │  │  wizard_division_line_id (related): div05(10)       │ │ │
│  │  │      ▼                                               │ │ │
│  │  │  available_analytical_account_ids: [1,2,3,4]        │ │ │
│  │  │      ▼                                               │ │ │
│  │  │  analytical_account domain: ✅ Filtered              │ │ │
│  │  └──────────────────────────────────────────────────────┘ │ │
│  │                                                            │ │
│  │  ┌──────────────────────────────────────────────────────┐ │ │
│  │  │ NEW LINE                                             │ │ │
│  │  │                                                      │ │ │
│  │  │  wizard_id: ❌ Not set yet                           │ │ │
│  │  │      ▼                                               │ │ │
│  │  │  wizard_division_line_id (related): None            │ │ │
│  │  │      ▼                                               │ │ │
│  │  │  @api.depends_context('default_division_line_id')   │ │ │
│  │  │      ▼                                               │ │ │
│  │  │  Context lookup: 'div05,10'                         │ │ │
│  │  │      ▼                                               │ │ │
│  │  │  Browse reference: div05(10)                        │ │ │
│  │  │      ▼                                               │ │ │
│  │  │  available_analytical_account_ids: [1,2,3,4]        │ │ │
│  │  │      ▼                                               │ │ │
│  │  │  analytical_account domain: ✅ Filtered              │ │ │
│  │  └──────────────────────────────────────────────────────┘ │ │
│  └────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### Code Structure

#### Files Modified

1. **`models/estimation_line.py`**
   - Added logging
   - Simplified `@api.depends()` to avoid Reference field dot notation
   - Changed domain from callable method to string-based
   - Set `available_analytical_account_ids.store=False`

2. **`models/estimation_line_wizard.py`**
   - Added logging
   - Added `wizard_division_line_id` related field
   - Implemented dual-path resolution (related + context)
   - Added `@api.depends_context()`
   - Changed domain from callable method to string-based

3. **`views/estimation_line_wizard_views.xml`**
   - Added context injection: `context="{'default_division_line_id': division_line_id}"`
   - Added invisible fields to ensure computation

---

## Key Patterns and Best Practices

### ✅ DO

1. **Use string-based dynamic domains in Odoo 18:**
   ```python
   domain="[('id', 'in', computed_field_ids)]"
   ```

2. **Depend only on the Reference field itself:**
   ```python
   @api.depends('reference_field')  # Not 'reference_field.some_field'
   ```

3. **Use hasattr() with Reference fields:**
   ```python
   if hasattr(division_line, 'division_item_id'):
   ```

4. **Pass context to One2many fields for new lines:**
   ```xml
   <field name="line_ids" context="{'default_parent_field': parent_field}"/>
   ```

5. **Use `@api.depends_context()` when reading from context:**
   ```python
   @api.depends_context('default_some_field')
   ```

### ❌ DON'T

1. **Don't use callable domain methods:**
   ```python
   domain=_method_name  # Deprecated in Odoo 18
   ```

2. **Don't use dot notation on Reference fields in depends:**
   ```python
   @api.depends('ref_field.related_field')  # Causes KeyError: None
   ```

3. **Don't store computed domain helper fields unnecessarily:**
   ```python
   available_ids = fields.Many2many(compute='...', store=True)  # Unnecessary
   ```

---

## Logging and Debugging

### Log Format

If you need to debug the domain resolution workflow, you can temporarily add logging. Below is the complete code with comprehensive logging.

> **Note:** The production code does NOT include logging statements to avoid performance overhead. The logging code below is provided for debugging purposes only. Copy and paste the relevant sections into your code when troubleshooting, and remove them when done.

### Complete Code with Logging

#### estimation_line.py (with logging)

```python
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)


class EstimationLine(models.Model):
    """Model for estimation lines - additional costs for division lines"""
    _name = 'estimation.line'
    _description = 'Estimation Line'
    _order = 'id'

    division_line_id = fields.Reference(
        selection='_get_division_line_models',
        string='Division Line',
        required=True,
        ondelete='cascade'
    )
    available_analytical_account_ids = fields.Many2many(
        'account.analytic.account',
        compute='_compute_available_analytical_account_ids',
        string='Available Analytical Accounts',
        store=False
    )
    
    @api.depends('division_line_id')
    def _compute_available_analytical_account_ids(self):
        """Compute available analytical accounts based on division line item"""
        _logger.info("="*80)
        _logger.info("ESTIMATION LINE: Computing available analytical accounts")
        
        for record in self:
            _logger.info(f"Processing estimation line ID: {record.id}")
            
            if record.division_line_id:
                division_line = record.division_line_id
                _logger.info(f"  - division_line_id: {division_line}")
                
                if division_line and hasattr(division_line, 'division_item_id'):
                    _logger.info(f"  - Division line has division_item_id: {division_line.division_item_id}")
                    
                    if division_line.division_item_id and division_line.division_item_id.analytical_account_ids:
                        analytical_accounts = division_line.division_item_id.analytical_account_ids
                        _logger.info(f"  - Found {len(analytical_accounts)} analytical accounts: {analytical_accounts.mapped('name')}")
                        record.available_analytical_account_ids = analytical_accounts
                    else:
                        _logger.info(f"  - No analytical accounts found on division_item_id")
                        record.available_analytical_account_ids = False
                else:
                    _logger.info(f"  - Division line doesn't have division_item_id attribute")
                    record.available_analytical_account_ids = False
            else:
                _logger.info(f"  - No division_line_id set")
                record.available_analytical_account_ids = False
            
            _logger.info(f"  ✓ Result: {len(record.available_analytical_account_ids)} accounts available")
        
        _logger.info("="*80)
    
    analytical_account = fields.Many2one(
        'account.analytic.account',
        string='Analytical Account',
        required=True,
        domain="[('id', 'in', available_analytical_account_ids)]"
    )
    
    # ... rest of the class
```

#### estimation_line_wizard.py (with logging)

```python
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)


class EstimationLineWizardLine(models.TransientModel):
    """Lines in the estimation lines wizard"""
    _name = 'estimation.line.wizard.line'
    _description = 'Estimation Line Wizard Line'

    wizard_id = fields.Many2one('estimation.line.wizard', string='Wizard', required=True, ondelete='cascade')
    wizard_division_line_id = fields.Reference(
        related='wizard_id.division_line_id',
        string='Wizard Division Line',
        readonly=True
    )
    
    available_analytical_account_ids = fields.Many2many(
        'account.analytic.account',
        compute='_compute_available_analytical_account_ids',
        string='Available Analytical Accounts',
        store=False
    )
    
    @api.depends('wizard_division_line_id')
    @api.depends_context('default_division_line_id')
    def _compute_available_analytical_account_ids(self):
        """Compute available analytical accounts based on wizard's division line item"""
        _logger.info("="*80)
        _logger.info("ESTIMATION LINE WIZARD: Computing available analytical accounts")
        
        for record in self:
            _logger.info(f"Processing wizard line ID: {record.id} (origin: {record._origin.id})")
            
            # Try to get division_line from the wizard
            division_line = record.wizard_division_line_id
            _logger.info(f"  - wizard_division_line_id: {division_line}")
            
            # For new lines in form view, try context
            if not division_line:
                division_line_ref = self.env.context.get('default_division_line_id')
                _logger.info(f"  - No wizard_division_line_id, checking context...")
                _logger.info(f"  - default_division_line_id from context: {division_line_ref}")
                
                if division_line_ref and ',' in str(division_line_ref):
                    model_name, record_id = division_line_ref.split(',')
                    division_line = self.env[model_name].browse(int(record_id))
                    _logger.info(f"  - Loaded division_line from context: {model_name},{record_id} -> {division_line}")
            
            if division_line and hasattr(division_line, 'division_item_id'):
                _logger.info(f"  - Division line has division_item_id: {division_line.division_item_id}")
                
                if division_line.division_item_id and division_line.division_item_id.analytical_account_ids:
                    analytical_accounts = division_line.division_item_id.analytical_account_ids
                    _logger.info(f"  - Found {len(analytical_accounts)} analytical accounts: {analytical_accounts.mapped('name')}")
                    record.available_analytical_account_ids = analytical_accounts
                else:
                    _logger.info(f"  - No analytical accounts found on division_item_id")
                    record.available_analytical_account_ids = False
            else:
                _logger.info(f"  - No valid division_line or division_item_id attribute")
                record.available_analytical_account_ids = False
            
            _logger.info(f"  ✓ Result: {len(record.available_analytical_account_ids)} accounts available")
        
        _logger.info("="*80)
    
    analytical_account = fields.Many2one(
        'account.analytic.account', 
        string='Analytical Account', 
        required=True,
        domain="[('id', 'in', available_analytical_account_ids)]"
    )
    
    # ... rest of the class
```

### Reading Logs

Look for these patterns in your Odoo logs:

**Success Pattern (Existing Line):**
- `wizard_division_line_id: div05(10,)` ← Has value
- `Division line has division_item_id: division.item(1,)`
- `Found N analytical accounts: [...]`
- `✓ Result: N accounts available`

**Success Pattern (New Line):**
- `wizard_division_line_id: None` ← Empty
- `No wizard_division_line_id, checking context...`
- `default_division_line_id from context: div05,10` ← Retrieved
- `Loaded division_line from context: div05,10 -> div05(10,)`
- `Found N analytical accounts: [...]`
- `✓ Result: N accounts available`

**Failure Pattern:**
- `No wizard_division_line_id, checking context...`
- `default_division_line_id from context: None` ← Missing!
- `No valid division_line or division_item_id attribute`
- `✓ Result: 0 accounts available`

---

## Testing Checklist

- [ ] Open existing estimation line → analytical account shows filtered options
- [ ] Open wizard with existing lines → analytical account shows filtered options
- [ ] Open wizard, add new line → analytical account shows filtered options
- [ ] Change division line item → analytical account list updates
- [ ] Check logs show correct workflow (related field or context)
- [ ] Verify no `KeyError: None` in logs
- [ ] Confirm domain updates dynamically when dependencies change

---

## Troubleshooting

### Issue: Domain shows all accounts (no filtering)

**Check:**
1. Is `available_analytical_account_ids` computed correctly?
   - Look for log entry: `✓ Result: N accounts available`
2. Is the field included in the view?
   - Add: `<field name="available_analytical_account_ids" column_invisible="1"/>`
3. Is the domain syntax correct?
   - Should be: `domain="[('id', 'in', available_analytical_account_ids)]"`

### Issue: New lines show empty domain

**Check:**
1. Is context being passed in the view?
   - Should have: `context="{'default_division_line_id': division_line_id}"`
2. Is `@api.depends_context()` present?
   - Should have: `@api.depends_context('default_division_line_id')`
3. Check logs for: `default_division_line_id from context: None`

### Issue: KeyError: None during module load

**Check:**
1. Are you using dot notation on Reference fields in `@api.depends()`?
   - Remove: `'ref_field.related_field'`
   - Keep only: `'ref_field'`
2. Navigate the reference manually in the compute method

---

## Performance Considerations

- **`store=False`** on computed domain fields: No database storage, always fresh
- **Minimal dependencies**: Only depend on the Reference field, not nested paths
- **Context-based resolution**: Lightweight, no database queries for context lookup
- **Related fields**: Efficient, uses Odoo's built-in field resolution

---

## Version Information

- **Odoo Version:** 18.0
- **Module:** nexa_tenders
- **Date Fixed:** November 13, 2025
- **Models Affected:**
  - `estimation.line`
  - `estimation.line.wizard`
  - `estimation.line.wizard.line`

---

## Future Considerations

1. **Monitor Performance**: If the compute method is called too frequently, consider caching strategies
2. **Alternative Approaches**: For simpler cases, `domain="[('id', 'in', parent.some_field)]"` might work
3. **Odoo Framework Updates**: Keep an eye on new domain patterns in future Odoo versions

---

## References

- [Odoo 18 Fields Documentation](https://www.odoo.com/documentation/18.0/developer/reference/backend/orm.html#fields)
- [Dynamic Domains in Odoo](https://www.odoo.com/documentation/18.0/developer/reference/frontend/javascript_reference.html#domains)
- [@api.depends_context Documentation](https://www.odoo.com/documentation/18.0/developer/reference/backend/orm.html#odoo.api.depends_context)

---

**Document Maintained By:** Odoo Development Team  
**Last Updated:** November 13, 2025

