# Activated Divisions Filtering

## Overview
This document explains the implementation of filtering that ensures only **activated divisions** are considered in tender calculations, quotations, and views.

## Problem Statement
Previously, the system processed **all division lines** regardless of whether the division was activated (checked) in the tender form. This meant:
- Total amounts included deactivated divisions
- Quotations included products from deactivated divisions
- Estimation lines count included lines from deactivated divisions

## Solution

### Helper Method: `_get_activated_division_models()`

A new helper method was added to the `tender` model that returns a list of activated division model names:

```python
def _get_activated_division_models(self):
    """Get list of activated division model names for this tender"""
    self.ensure_one()
    activated_models = []
    
    # Get all published master divisions
    published_divisions = self.env['master.division'].search([('is_published', '=', True)])
    
    for division in published_divisions:
        # Check if this division is activated in the tender
        checkbox_value = getattr(self, division.dynamic_field_name, False)
        if checkbox_value:
            # Get the predefined model name for this division
            mapping = self.env['division.model.mapping'].search([
                ('master_division_id', '=', division.id),
                ('is_active', '=', True)
            ], limit=1)
            if mapping and mapping.model_name:
                activated_models.append(mapping.model_name)
    
    return activated_models
```

### How It Works

1. **Published Divisions**: Gets all divisions that are published (available in the system)
2. **Checkbox Check**: For each division, checks if the checkbox is checked using `division.dynamic_field_name` (e.g., `nx_concrete_works_checkbox`)
3. **Model Mapping**: Retrieves the corresponding predefined model name (e.g., `div03`) from `division.model.mapping`
4. **Return**: Returns a list of activated model names (e.g., `['div03', 'div05', 'div26']`)

## Updated Methods

### 1. `_compute_estimation_lines_count()`

**File:** `models/tender.py`

**Change:** Now only counts estimation lines from activated divisions

```python
@api.depends()
def _compute_estimation_lines_count(self):
    """Compute count of estimation lines for this tender (only from activated divisions)"""
    for record in self:
        # Get only activated division models
        division_models = record._get_activated_division_models()
        
        count = 0
        for div_model in division_models:
            # ... count estimation lines
```

**Impact:** The estimation lines badge/count on the tender form only shows lines from activated divisions.

---

### 2. `_compute_division_totals()`

**File:** `models/tender.py`

**Change:** Only computes totals for activated divisions, sets others to 0

```python
def _compute_division_totals(self):
    """Compute totals for each division (only for activated divisions)"""
    all_division_models = [...]  # All 37 division models
    
    for record in self:
        # Get only activated division models
        activated_models = record._get_activated_division_models()
        
        for div_model in all_division_models:
            # Only compute total if division is activated
            if div_model in activated_models:
                lines = getattr(record, line_field, [])
                total_amount = sum(line.total_amount for line in lines)
                setattr(record, total_amount_field, total_amount)
            else:
                # Set to 0 if division is not activated
                setattr(record, total_amount_field, 0.0)
```

**Impact:** 
- Division totals (e.g., `div00_total_amount`, `div03_total_amount`) are only computed for activated divisions
- Deactivated divisions show `0.00` as their total
- The main `total_amount` field automatically reflects only activated divisions

---

### 3. `_create_quotation_from_tender()`

**File:** `models/tender.py`

**Change:** Only creates quotation lines from activated divisions

```python
def _create_quotation_from_tender(self):
    """Create a quotation (sale order) from the confirmed tender"""
    # ... create sale order ...
    
    # Get only activated division line models
    division_models = self._get_activated_division_models()
    
    # Create sale order lines from division lines
    line_count = 0
    for div_model in division_models:
        division_lines = self.env[div_model].search([('tender_id', '=', self.id)])
        
        for division_line in division_lines:
            if division_line.division_item_id and division_line.division_item_id.product_id:
                # Create sale order line
                self.env['sale.order.line'].create({...})
                line_count += 1
    
    self.message_post(
        body=f'Quotation {sale_order.name} has been created from this tender with {line_count} product lines from activated divisions.'
    )
```

**Impact:** 
- Quotations only include products from division lines in activated divisions
- Message clearly states lines are from "activated divisions"
- Deactivated division lines are ignored

---

### 4. Tender Estimation Lines Wizard

**File:** `models/tender_estimation_lines_wizard.py`

**Change:** Only loads estimation lines from activated divisions

```python
@api.model
def default_get(self, fields_list):
    """Load all estimation lines for the tender grouped by division (only from activated divisions)"""
    # ...
    if active_id:
        tender = self.env['tender'].browse(active_id)
        
        # Get only activated division models
        division_models = tender._get_activated_division_models()
        
        # Collect estimation lines
        for div_model in division_models:
            # ... load estimation lines
```

**Impact:** The "View Estimation Lines" wizard only shows estimation lines from activated divisions.

---

## Benefits

### 1. **Accurate Calculations**
- Tender total amount only reflects activated divisions
- No confusion from deactivated division data

### 2. **Clean Quotations**
- Quotations are focused and relevant
- Only include products from divisions that are actually in scope

### 3. **Better User Experience**
- Clear indication of what's included/excluded
- Estimation lines view is cleaner and more relevant

### 4. **Flexibility**
- Users can activate/deactivate divisions as project scope changes (before confirmation)
- System automatically adjusts all calculations and views

---

## Usage Example

### Scenario: Construction Tender with Partial Scope

**Setup:**
1. Tender has these divisions available:
   - ☑️ Division 03 - Concrete (activated)
   - ☐ Division 04 - Masonry (deactivated)
   - ☑️ Division 05 - Metals (activated)
   - ☐ Division 06 - Wood (deactivated)

2. Division lines exist:
   - Division 03: 5 lines totaling $50,000
   - Division 04: 3 lines totaling $20,000
   - Division 05: 4 lines totaling $30,000
   - Division 06: 2 lines totaling $10,000

### Results:

**Tender Totals:**
- `div03_total_amount`: $50,000
- `div04_total_amount`: $0.00 (deactivated)
- `div05_total_amount`: $30,000
- `div06_total_amount`: $0.00 (deactivated)
- **`total_amount`**: **$80,000** ✅

**Quotation on Confirmation:**
- Creates 9 sale order lines (5 from div03 + 4 from div05)
- Ignores 5 lines from deactivated divisions
- Message: "Quotation SO001 has been created from this tender with 9 product lines from activated divisions."

**Estimation Lines View:**
- Shows only estimation lines from Division 03 and Division 05
- Doesn't clutter view with lines from deactivated divisions

---

## Technical Notes

### Division Activation Mechanism

Each published division creates a boolean field on the `tender` model:
- Field name: `{division.dynamic_field_name}` (e.g., `nx_concrete_works_checkbox`)
- Type: Boolean
- UI: Checkbox in tender form

### Division Model Mapping

The `division.model.mapping` model links:
- `master_division_id` → `model_name`
- Example: Division "03 - Concrete" → `div03`

### Performance Considerations

The helper method `_get_activated_division_models()`:
- Only queries published divisions (typically 10-20 records)
- Uses simple attribute checks (fast)
- Returns a simple list of strings
- Called once per computation cycle

---

## Future Enhancements

Possible improvements:
1. **Caching**: Cache activated division list if performance becomes an issue
2. **Audit Trail**: Log division activation/deactivation changes
3. **Warnings**: Warn user if deactivating a division with existing lines
4. **Bulk Operations**: Allow batch activation/deactivation with confirmation

---

## Version Information

- **Odoo Version:** 18.0
- **Module:** nexa_tenders
- **Date Implemented:** November 13, 2025
- **Files Modified:**
  - `models/tender.py`
  - `models/tender_estimation_lines_wizard.py`

---

**Document Maintained By:** Odoo Development Team  
**Last Updated:** November 13, 2025
