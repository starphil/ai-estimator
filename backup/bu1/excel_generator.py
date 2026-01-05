"""
GenAI Foundational Components - Excel Export Module (Relative Formulas v3.3)
===================================================================
All formulas use relative references (no \$ signs) for flexibility.

Author: GenAI Architecture Team
Version: 3.3
Last Updated: 2025
"""

import io
import xlsxwriter
from datetime import datetime
from typing import Dict, List
import re

from estimation_profile import (
    Phase, ImplementationOption, Complexity, get_blended_day_rate
)


def sanitize_sheet_name(name: str, max_length: int = 31) -> str:
    """Sanitize string for Excel worksheet name."""
    sanitized = re.sub(r'[\\/*?:$$$$&+,]', '_', name)
    sanitized = re.sub(r'_+', '_', sanitized)
    sanitized = sanitized.strip('_')
    return sanitized[:max_length]


def generate_excel_export(session_state, total_costs_data: Dict) -> io.BytesIO:
    """Generate Excel file with relative formulas."""
    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    
    # ========================================================================
    # DEFINE FORMATS
    # ========================================================================
    
    header_format = workbook.add_format({
        'bold': True,
        'bg_color': '#4472C4',
        'font_color': 'white',
        'border': 1,
        'align': 'center',
        'valign': 'vcenter'
    })
    
    subheader_format = workbook.add_format({
        'bold': True,
        'bg_color': '#D9E1F2',
        'border': 1,
        'align': 'left'
    })
    
    currency_format = workbook.add_format({
        'num_format': '£#,##0',
        'border': 1
    })
    
    number_format = workbook.add_format({
        'num_format': '#,##0',
        'border': 1
    })
    
    decimal_format = workbook.add_format({
        'num_format': '0.00',
        'border': 1
    })
    
    percent_format = workbook.add_format({
        'num_format': '0.0%',
        'border': 1
    })
    
    text_format = workbook.add_format({
        'border': 1,
        'align': 'left',
        'valign': 'top',
        'text_wrap': True
    })
    
    total_format = workbook.add_format({
        'bold': True,
        'num_format': '£#,##0',
        'border': 1,
        'bg_color': '#FFF2CC'
    })
    
    link_format = workbook.add_format({
        'font_color': 'blue',
        'underline': 1,
        'border': 1
    })
    
    # Track sheet names and reference cells
    sheet_refs = {}
    cap_config = {}
    
    # Get dynamic data
    roles = session_state.roles
    pricing = session_state.pricing
    scaling = session_state.scaling_factors
    blended_rate = session_state.blended_rate
    
    # ========================================================================
    # SHEET 2: Scaling Factors
    # ========================================================================
    
    sheet_scaling = workbook.add_worksheet('Scaling_Factors')
    sheet_scaling.set_column('A:A', 35)
    sheet_scaling.set_column('B:D', 15)
    sheet_scaling.set_column('E:E', 50)
    
    row = 0
    sheet_scaling.write(row, 0, 'Factor', header_format)
    sheet_scaling.write(row, 1, 'Year 1', header_format)
    sheet_scaling.write(row, 2, 'Year 2', header_format)
    sheet_scaling.write(row, 3, 'Year 3', header_format)
    sheet_scaling.write(row, 4, 'Description', header_format)
    row += 1
    
    scaling_rows = {}
    
    scaling_configs = [
        ('Active Users', 'active_users', 'Concurrent platform users'),
        ('Total Requests per Month', 'requests_per_month', 'API calls to GenAI services'),
        ('Document Corpus GB', 'document_corpus_gb', 'Total indexed content'),
        ('Documents Ingested per Day', 'documents_per_day', 'New content processing rate'),
        ('Avg Prompt Tokens', 'avg_prompt_tokens', 'Context window usage'),
        ('Avg Completion Tokens', 'avg_completion_tokens', 'Generated response length'),
        ('Agent Workflows per Month', 'agent_workflows_per_month', 'Autonomous task executions')
    ]
    
    for label, attr_name, description in scaling_configs:
        values = getattr(scaling, attr_name, [0, 0, 0])
        sheet_scaling.write(row, 0, label, text_format)
        sheet_scaling.write(row, 1, values[0] if len(values) > 0 else 0, number_format)
        sheet_scaling.write(row, 2, values[1] if len(values) > 1 else 0, number_format)
        sheet_scaling.write(row, 3, values[2] if len(values) > 2 else 0, number_format)
        sheet_scaling.write(row, 4, description, text_format)
        scaling_rows[attr_name] = row + 1
        row += 1
    
    # ========================================================================
    # SHEET 3: Pricing Factors
    # ========================================================================
    
    sheet_pricing = workbook.add_worksheet('Pricing_Factors')
    sheet_pricing.set_column('A:A', 30)
    sheet_pricing.set_column('B:C', 20)
    sheet_pricing.set_column('D:D', 50)
    
    row = 0
    pricing_rows = {}
    
    sheet_pricing.write(row, 0, 'Role Day Rates', header_format)
    sheet_pricing.write(row, 1, 'Day Rate GBP', header_format)
    sheet_pricing.write(row, 2, 'Annual Rate GBP', header_format)
    sheet_pricing.write(row, 3, 'Description', header_format)
    row += 1
    
    for role_name, role in roles.items():
        sheet_pricing.write(row, 0, role_name, text_format)
        sheet_pricing.write(row, 1, role.day_rate_gbp, currency_format)
        # ✅ RELATIVE: =B2*233
        sheet_pricing.write_formula(row, 2, f'=B{row+1}*233', currency_format, role.annual_rate_gbp)
        sheet_pricing.write(row, 3, role.description, text_format)
        pricing_rows[role_name] = row + 1
        row += 1
    
    sheet_pricing.write(row, 0, 'Blended Day Rate', text_format)
    sheet_pricing.write(row, 1, blended_rate, currency_format)
    sheet_pricing.write(row, 2, '', text_format)
    sheet_pricing.write(row, 3, 'Used for overhead calculations', text_format)
    pricing_rows['blended_day_rate'] = row + 1
    row += 2
    
    # Infrastructure costs
    sheet_pricing.write(row, 0, 'Infrastructure Unit Costs', header_format)
    sheet_pricing.write(row, 1, 'Unit Cost GBP', header_format)
    sheet_pricing.write(row, 2, 'Unit', header_format)
    row += 1
    
    infra_items = [
        ('Compute vCPU hour', pricing.compute_vcpu_hour, 'hour'),
        ('Storage GB month', pricing.storage_gb_month, 'GB'),
        ('Vector DB GB month', pricing.vector_db_gb_month, 'GB')
    ]
    
    for item_name, cost, unit in infra_items:
        sheet_pricing.write(row, 0, item_name, text_format)
        sheet_pricing.write(row, 1, cost, decimal_format)
        sheet_pricing.write(row, 2, unit, text_format)
        pricing_rows[f'infra_{item_name}'] = row + 1
        row += 1
    
    row += 1
    
    # LLM costs
    sheet_pricing.write(row, 0, 'LLM API Costs per 1M tokens', header_format)
    sheet_pricing.write(row, 1, 'Input GBP', header_format)
    sheet_pricing.write(row, 2, 'Output GBP', header_format)
    row += 1
    
    sheet_pricing.write(row, 0, 'Default for calculations', text_format)
    sheet_pricing.write(row, 1, pricing.llm_input_default, currency_format)
    sheet_pricing.write(row, 2, pricing.llm_output_default, currency_format)
    pricing_rows['llm_default_input'] = row + 1
    pricing_rows['llm_default_output'] = row + 1
    row += 2
    
    # Complexity multipliers
    sheet_pricing.write(row, 0, 'Complexity Multipliers', header_format)
    sheet_pricing.write(row, 1, 'Multiplier', header_format)
    row += 1
    
    for complexity, multiplier in pricing.complexity_multipliers.items():
        sheet_pricing.write(row, 0, complexity, text_format)
        sheet_pricing.write(row, 1, multiplier, decimal_format)
        pricing_rows[f'complexity_{complexity}'] = row + 1
        row += 1
    
    row += 1
    
    # Phase overheads
    sheet_pricing.write(row, 0, 'Phase Overheads (days)', header_format)
    sheet_pricing.write(row, 1, 'Days', header_format)
    row += 1
    
    for phase, days in pricing.phase_overheads.items():
        sheet_pricing.write(row, 0, phase, text_format)
        sheet_pricing.write(row, 1, days, number_format)
        pricing_rows[f'phase_overhead_{phase}'] = row + 1
        row += 1
    
    row += 1
    
    # Project setup days
    sheet_pricing.write(row, 0, 'Project Setup Days', header_format)
    sheet_pricing.write(row, 1, 'Days', header_format)
    row += 1
    
    setup_items = [
        ('Infrastructure Setup', pricing.infrastructure_setup_days),
        ('LLM Provisioning', pricing.llm_provisioning_days),
        ('Security Assessment', pricing.security_assessment_days),
        ('Compliance Documentation', pricing.compliance_documentation_days)
    ]
    
    for item_name, days in setup_items:
        sheet_pricing.write(row, 0, item_name, text_format)
        sheet_pricing.write(row, 1, days, number_format)
        pricing_rows[f'setup_{item_name}'] = row + 1
        row += 1
    
    # ========================================================================
    # SHEET 4: Scope
    # ========================================================================
    
    sheet_scope = workbook.add_worksheet('Scope')
    sheet_scope.set_column('A:A', 30)
    sheet_scope.set_column('B:B', 15)
    sheet_scope.set_column('C:C', 50)
    
    row = 0
    scope_rows = {}
    
    sheet_scope.write(row, 0, 'Scope Item', header_format)
    sheet_scope.write(row, 1, 'Included (1=Yes, 0=No)', header_format)
    sheet_scope.write(row, 2, 'Description', header_format)
    row += 1
    
    # Cost types
    sheet_scope.write(row, 0, 'Cost Categories', subheader_format)
    sheet_scope.write(row, 1, '', subheader_format)
    sheet_scope.write(row, 2, '', subheader_format)
    row += 1
    
    cost_type_descriptions = {
        'delivery': 'One-time development and deployment costs',
        'licensing': 'Annual software licenses',
        'infrastructure': 'Cloud hosting costs',
        'llm_api': 'Token consumption costs',
        'support_maintenance': 'Percentage of delivery cost annually'
    }
    
    for cost_type, included in session_state.cost_types_included.items():
        sheet_scope.write(row, 0, cost_type.replace('_', ' ').title(), text_format)
        sheet_scope.write(row, 1, 1 if included else 0, number_format)
        sheet_scope.write(row, 2, cost_type_descriptions.get(cost_type, ''), text_format)
        scope_rows[f'cost_type_{cost_type}'] = row + 1
        row += 1
    
    row += 1
    
    # Phases
    sheet_scope.write(row, 0, 'Phases', subheader_format)
    sheet_scope.write(row, 1, '', subheader_format)
    sheet_scope.write(row, 2, '', subheader_format)
    row += 1
    
    for phase_idx, phase in enumerate([Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]):
        included = session_state.phase_included.get(phase, True)
        phase_caps = [c for c in session_state.capabilities if c.phase == phase]
        
        sheet_scope.write(row, 0, phase.value, text_format)
        sheet_scope.write(row, 1, 1 if included else 0, number_format)
        sheet_scope.write(row, 2, f"{len(phase_caps)} capabilities", text_format)
        scope_rows[f'phase_{phase_idx + 1}'] = row + 1
        row += 1
    
    row += 1
    
    # Capabilities
    sheet_scope.write(row, 0, 'Capabilities', subheader_format)
    sheet_scope.write(row, 1, 'Included', subheader_format)
    sheet_scope.write(row, 2, 'Selected Option', subheader_format)
    row += 1
    
    for cap in session_state.capabilities:
        included = session_state.capability_included.get(cap.id, True)
        option = session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
        
        option_letter = 'B'
        if option == ImplementationOption.CHEAPEST:
            option_letter = 'A'
        elif option == ImplementationOption.BEST_IN_CLASS:
            option_letter = 'C'
        
        sheet_scope.write(row, 0, f"Cap{cap.id}: {cap.name}", text_format)
        sheet_scope.write(row, 1, 1 if included else 0, number_format)
        sheet_scope.write(row, 2, option_letter, text_format)
        scope_rows[f'cap_{cap.id}_included'] = row + 1
        scope_rows[f'cap_{cap.id}_option'] = row + 1
        row += 1
    
    # ========================================================================
    # CAPABILITY SHEETS (Relative Formulas)
    # ========================================================================
    
    # First pass: create sheet names
    for cap in session_state.capabilities:
        sheet_name = sanitize_sheet_name(f"Cap{cap.id}_{cap.name}")
        cap_config[cap.id] = {'sheet_name': sheet_name}
    
    # Second pass: populate sheets
    for cap in session_state.capabilities:
        sheet_name = cap_config[cap.id]['sheet_name']
        sheet_cap = workbook.add_worksheet(sheet_name)
        sheet_cap.set_column('A:A', 30)
        sheet_cap.set_column('B:D', 25)
        
        row = 0
        
        # Header
        sheet_cap.merge_range(row, 0, row, 3, f"Capability #{cap.id}: {cap.name}", header_format)
        row += 1
        
        # Metadata
        sheet_cap.write(row, 0, 'Phase', subheader_format)
        sheet_cap.write(row, 1, cap.phase.value, text_format)
        sheet_cap.write(row, 2, 'Domain', subheader_format)
        sheet_cap.write(row, 3, cap.domain, text_format)
        row += 1
        
        # Included checkbox
        included_val = 1 if session_state.capability_included.get(cap.id, True) else 0
        sheet_cap.write(row, 0, 'Included', subheader_format)
        sheet_cap.write_formula(row, 1, f'=Scope!B{scope_rows[f"cap_{cap.id}_included"]}', 
                                number_format, included_val)
        included_ref_row = row + 1
        
        # Selected option
        option = session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
        option_letter = 'B' if option == ImplementationOption.BALANCED else ('A' if option == ImplementationOption.CHEAPEST else 'C')
        sheet_cap.write(row, 2, 'Selected Option', subheader_format)
        sheet_cap.write_formula(row, 3, f'=Scope!C{scope_rows[f"cap_{cap.id}_option"]}', 
                                text_format, option_letter)
        option_ref_row = row + 1
        row += 2
        
        # Description
        sheet_cap.write(row, 0, 'Description', subheader_format)
        row += 1
        sheet_cap.merge_range(row, 0, row, 3, cap.description, text_format)
        row += 2
        
        # Key Features
        sheet_cap.write(row, 0, 'Key Features', subheader_format)
        row += 1
        for feature in cap.key_features:
            sheet_cap.merge_range(row, 0, row, 3, f"• {feature}", text_format)
            row += 1
        row += 1
        
        # Implementation Options
        sheet_cap.merge_range(row, 0, row, 3, 'Implementation Options', header_format)
        row += 1
        
        options_list = [
            cap.get_option(ImplementationOption.CHEAPEST),
            cap.get_option(ImplementationOption.BALANCED),
            cap.get_option(ImplementationOption.BEST_IN_CLASS)
        ]
        
        # Headers
        sheet_cap.write(row, 0, 'Attribute', subheader_format)
        sheet_cap.write(row, 1, 'Option A (Cheapest)', subheader_format)
        sheet_cap.write(row, 2, 'Option B (Balanced)', subheader_format)
        sheet_cap.write(row, 3, 'Option C (Best-in-Class)', subheader_format)
        row += 1
        
        # Static info
        sheet_cap.write(row, 0, 'Tools', text_format)
        for col, impl in enumerate(options_list, 1):
            sheet_cap.write(row, col, impl.tools, text_format)
        row += 1
        
        sheet_cap.write(row, 0, 'Deployment', text_format)
        for col, impl in enumerate(options_list, 1):
            sheet_cap.write(row, col, impl.deployment, text_format)
        row += 1
        
        sheet_cap.write(row, 0, 'Complexity', text_format)
        for col, impl in enumerate(options_list, 1):
            sheet_cap.write(row, col, impl.complexity.value, text_format)
        row += 1
        
        # Base Effort
        sheet_cap.write(row, 0, 'Base Effort (days)', text_format)
        for col, impl in enumerate(options_list, 1):
            sheet_cap.write(row, col, impl.base_effort_days, number_format)
        base_effort_row = row + 1
        row += 1
        
        # Scaled Effort - CALCULATED VALUE (scaling formula is too complex)
        sheet_cap.write(row, 0, 'Scaled Effort Year 1 (days)', text_format)
        for col, impl in enumerate(options_list, 1):
            scaled_effort = impl.calculate_effort(scaling, year=1)
            sheet_cap.write(row, col, scaled_effort, number_format)
        scaled_effort_row = row + 1
        row += 1
        
        # Role breakdown - PROPERLY TRACKED
        sheet_cap.write(row, 0, 'Role Breakdown', subheader_format)
        row += 1
        
        all_roles = set()
        for impl in options_list:
            all_roles.update(impl.roles.keys())
        
        # ✅ KEY FIX: Track first role row BEFORE writing
        first_role_row = row + 1  # Excel 1-indexed, NEXT row
        
        role_to_pricing_map = {}  # Map role to its pricing row
        for role_name in sorted(all_roles):
            sheet_cap.write(row, 0, f"  {role_name}", text_format)
            
            for col, impl in enumerate(options_list, 1):
                days = impl.roles.get(role_name, 0)
                sheet_cap.write(row, col, days, number_format)
            
            # Store pricing row for this role
            if role_name in pricing_rows:
                role_to_pricing_map[row + 1] = pricing_rows[role_name]  # Excel rows
            
            row += 1
        
        # ✅ KEY FIX: Last role row is current row (in Excel)
        last_role_row = row  # Excel 1-indexed
        row += 1  # Blank line
        
        # Total effort - ✅ RELATIVE SUM with correct range
        sheet_cap.write(row, 0, 'Total Effort (days)', subheader_format)
        
        for col in range(1, 4):
            col_letter = chr(65 + col)
            if len(all_roles) > 0:
                # ✅ RELATIVE: =SUM(B15:B18) where 15 is first role, 18 is last role
                formula = f'=SUM({col_letter}{first_role_row}:{col_letter}{last_role_row})'
                sheet_cap.write_formula(row, col, formula, number_format)
            else:
                sheet_cap.write(row, col, 0, number_format)
        
        total_effort_row = row + 1
        row += 1
        
        # Base delivery cost - ✅ RELATIVE formulas with cross-sheet
        sheet_cap.write(row, 0, 'Base Delivery Cost (£)', subheader_format)
        
        for col_idx, col_letter in enumerate(['B', 'C', 'D'], 1):
            formula_parts = []
            current_role_row = first_role_row
            
            for role_name in sorted(all_roles):
                if current_role_row in role_to_pricing_map:
                    pricing_row = role_to_pricing_map[current_role_row]
                    # ✅ RELATIVE: Days × Rate
                    part = f'({col_letter}{current_role_row}*Pricing_Factors!B{pricing_row})'
                    formula_parts.append(part)
                current_role_row += 1
            
            if formula_parts:
                formula = "=" + "+".join(formula_parts)
                sheet_cap.write_formula(row, col_idx, formula, currency_format)
            else:
                sheet_cap.write(row, col_idx, 0, currency_format)
        
        base_delivery_cost_row = row + 1
        row += 1
        
        # Total delivery cost - ✅ RELATIVE reference to cell above
        sheet_cap.write(row, 0, 'Total Delivery Cost (£)', total_format)
        for col in range(1, 4):
            col_letter = chr(65 + col)
            sheet_cap.write_formula(row, col, f'={col_letter}{base_delivery_cost_row}', total_format)
        total_delivery_cost_row = row + 1
        row += 2
        
        # Annual costs section
        sheet_cap.write(row, 0, 'ANNUAL COSTS', header_format)
        row += 1
        
        # Annual License
        sheet_cap.write(row, 0, 'Annual License (£)', text_format)
        for col, impl in enumerate(options_list, 1):
            sheet_cap.write(row, col, impl.annual_license_gbp, currency_format)
        annual_license_row = row + 1
        row += 1
        
        # Infrastructure breakdown
        sheet_cap.write(row, 0, 'Infrastructure Breakdown', subheader_format)
        row += 1
        
        # Base monthly
        sheet_cap.write(row, 0, '  Base Monthly Infra (£)', text_format)
        for col, impl in enumerate(options_list, 1):
            sheet_cap.write(row, col, impl.base_monthly_infra_gbp, currency_format)
        base_monthly_infra_row = row + 1
        row += 1
        
        # Scaled monthly - CALCULATED VALUE
        sheet_cap.write(row, 0, '  Scaled Monthly Infra Y1 (£)', text_format)
        for col, impl in enumerate(options_list, 1):
            scaled_infra = impl.calculate_infra(scaling, pricing, year=1)
            sheet_cap.write(row, col, scaled_infra, currency_format)
        scaled_monthly_infra_row = row + 1
        row += 1
        
        # Annual infrastructure - ✅ RELATIVE: =B35*12
        sheet_cap.write(row, 0, 'Annual Infrastructure (£)', text_format)
        for col in range(1, 4):
            col_letter = chr(65 + col)
            sheet_cap.write_formula(row, col, f'={col_letter}{scaled_monthly_infra_row}*12', currency_format)
        annual_infra_row = row + 1
        row += 2
        
        # SELECTED OPTION SUMMARY - ✅ RELATIVE IF formulas
        sheet_cap.write(row, 0, 'SELECTED OPTION SUMMARY', header_format)
        sheet_cap.write(row, 1, 'Value', header_format)
        row += 1
        
        # Total Effort Days (Scaled)
        sheet_cap.write(row, 0, 'Total Effort Days (Scaled)', text_format)
        # ✅ RELATIVE: =IF(B3=1,IF(D3="A",B13,IF(D3="C",D13,C13)),0)
        formula = f'=IF(B{included_ref_row}=1,IF(D{option_ref_row}="A",B{scaled_effort_row},IF(D{option_ref_row}="C",D{scaled_effort_row},C{scaled_effort_row})),0)'
        sheet_cap.write_formula(row, 1, formula, number_format)
        selected_effort_row = row + 1
        row += 1
        
        # Total Delivery Cost
        sheet_cap.write(row, 0, 'Total Delivery Cost', text_format)
        formula = f'=IF(B{included_ref_row}=1,IF(D{option_ref_row}="A",B{total_delivery_cost_row},IF(D{option_ref_row}="C",D{total_delivery_cost_row},C{total_delivery_cost_row})),0)'
        sheet_cap.write_formula(row, 1, formula, currency_format)
        selected_delivery_row = row + 1
        row += 1
        
        # Annual License
        sheet_cap.write(row, 0, 'Annual License', text_format)
        formula = f'=IF(B{included_ref_row}=1,IF(D{option_ref_row}="A",B{annual_license_row},IF(D{option_ref_row}="C",D{annual_license_row},C{annual_license_row})),0)'
        sheet_cap.write_formula(row, 1, formula, currency_format)
        selected_license_row = row + 1
        row += 1
        
        # Annual Infrastructure (Scaled)
        sheet_cap.write(row, 0, 'Annual Infrastructure (Scaled)', text_format)
        formula = f'=IF(B{included_ref_row}=1,IF(D{option_ref_row}="A",B{annual_infra_row},IF(D{option_ref_row}="C",D{annual_infra_row},C{annual_infra_row})),0)'
        sheet_cap.write_formula(row, 1, formula, currency_format)
        selected_infra_row = row + 1
        row += 2
        
        # Store references
        cap_config[cap.id]['selected_effort_row'] = selected_effort_row
        cap_config[cap.id]['selected_delivery_row'] = selected_delivery_row
        cap_config[cap.id]['selected_license_row'] = selected_license_row
        cap_config[cap.id]['selected_infra_row'] = selected_infra_row
        
        # Pros/Cons section
        row += 1
        sheet_cap.write(row, 0, 'PROS & CONS', header_format)
        row += 1
        
        for col, impl in enumerate(options_list, 1):
            sheet_cap.write(row, col, 'Pros:', subheader_format)
        row += 1
        
        max_pros = max(len(impl.pros) for impl in options_list)
        for i in range(max_pros):
            for col, impl in enumerate(options_list, 1):
                if i < len(impl.pros):
                    sheet_cap.write(row, col, f"• {impl.pros[i]}", text_format)
                else:
                    sheet_cap.write(row, col, '', text_format)
            row += 1
        
        for col, impl in enumerate(options_list, 1):
            sheet_cap.write(row, col, 'Cons:', subheader_format)
        row += 1
        
        max_cons = max(len(impl.cons) for impl in options_list)
        for i in range(max_cons):
            for col, impl in enumerate(options_list, 1):
                if i < len(impl.cons):
                    sheet_cap.write(row, col, f"• {impl.cons[i]}", text_format)
                else:
                    sheet_cap.write(row, col, '', text_format)
            row += 1
        
        # Technology info
        if cap.tech_gaps:
            row += 1
            sheet_cap.write(row, 0, 'Technology Gaps', subheader_format)
            row += 1
            sheet_cap.merge_range(row, 0, row, 3, ', '.join(cap.tech_gaps), text_format)
            row += 1
        
        if cap.oss_recommendations:
            row += 1
            sheet_cap.write(row, 0, 'OSS Recommendations', subheader_format)
            row += 1
            sheet_cap.merge_range(row, 0, row, 3, ', '.join(cap.oss_recommendations), text_format)
            row += 1
        
        if cap.scaling_notes:
            row += 1
            sheet_cap.write(row, 0, 'Scaling Notes', subheader_format)
            row += 1
            sheet_cap.merge_range(row, 0, row, 3, cap.scaling_notes, text_format)
    
    # ========================================================================
    # PHASE SUMMARIES (Relative Formulas)
    # ========================================================================
    
    phase_row_refs = {}
    
    for phase_idx, phase in enumerate([Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]):
        sheet_name = f"Phase{phase_idx + 1}_Summary"
        sheet_phase = workbook.add_worksheet(sheet_name)
        sheet_phase.set_column('A:A', 40)
        sheet_phase.set_column('B:D', 20)
        
        row = 0
        
        sheet_phase.merge_range(row, 0, row, 2, f"{phase.value} Summary", header_format)
        row += 2
        
        phase_capabilities = [c for c in session_state.capabilities if c.phase == phase]
        
        # Phase included
        phase_included = 1 if session_state.phase_included.get(phase, True) else 0
        sheet_phase.write(row, 0, 'Phase Included', text_format)
        sheet_phase.write_formula(row, 1, f'=Scope!B{scope_rows[f"phase_{phase_idx + 1}"]}', 
                                  number_format, phase_included)
        phase_included_row = row + 1
        row += 2
        
        sheet_phase.write(row, 0, 'Capability', header_format)
        sheet_phase.write(row, 1, 'Effort Days', header_format)
        sheet_phase.write(row, 2, 'Cost (£)', header_format)
        row += 1
        
        capability_detail_start_row = row + 1
        
        for cap in phase_capabilities:
            cap_sheet = cap_config[cap.id]['sheet_name']
            
            sheet_phase.write_url(row, 0, 
                f"internal:'{cap_sheet}'!A1",
                link_format,
                f"Cap{cap.id}: {cap.name}")
            
            effort_row = cap_config[cap.id]['selected_effort_row']
            delivery_row = cap_config[cap.id]['selected_delivery_row']
            
            # ✅ RELATIVE cross-sheet references
            sheet_phase.write_formula(row, 1, f"='{cap_sheet}'!B{effort_row}", number_format)
            sheet_phase.write_formula(row, 2, f"='{cap_sheet}'!B{delivery_row}", currency_format)
            
            row += 1
        
        # Phase overhead
        phase_overhead_days = pricing.phase_overheads.get(phase.value, 20)
        sheet_phase.write(row, 0, f'{phase.value} Overhead', text_format)
        sheet_phase.write(row, 1, phase_overhead_days, number_format)
        # ✅ RELATIVE: =B9*Pricing_Factors!B11
        sheet_phase.write_formula(row, 2, f'=B{row+1}*Pricing_Factors!B{pricing_rows["blended_day_rate"]}', currency_format)
        row += 1
        
        capability_detail_end_row = row
        
        # Total phase delivery - ✅ RELATIVE SUM
        sheet_phase.write(row, 0, 'TOTAL PHASE DELIVERY', total_format)
        if len(phase_capabilities) > 0:
            sheet_phase.write_formula(row, 1, f'=SUM(B{capability_detail_start_row}:B{capability_detail_end_row})', number_format)
            sheet_phase.write_formula(row, 2, f'=SUM(C{capability_detail_start_row}:C{capability_detail_end_row})', total_format)
        else:
            sheet_phase.write(row, 1, 0, number_format)
            sheet_phase.write(row, 2, 0, total_format)
        total_phase_delivery_row = row + 1
        row += 2
        
        sheet_phase.write(row, 0, 'ANNUAL RECURRING COSTS', subheader_format)
        row += 1
        
        annual_costs_start = row + 1
        
        # License - SUM of cross-sheet
        sheet_phase.write(row, 0, 'Annual License', text_format)
        if len(phase_capabilities) > 0:
            license_refs = [f"'{cap_config[cap.id]['sheet_name']}'!B{cap_config[cap.id]['selected_license_row']}" 
                           for cap in phase_capabilities]
            formula = "=SUM(" + ",".join(license_refs) + ")"
            sheet_phase.write_formula(row, 1, formula, currency_format)
        else:
            sheet_phase.write(row, 1, 0, currency_format)
        annual_license_row = row + 1
        row += 1
        
        # Infrastructure - SUM of cross-sheet
        sheet_phase.write(row, 0, 'Annual Infrastructure', text_format)
        if len(phase_capabilities) > 0:
            infra_refs = [f"'{cap_config[cap.id]['sheet_name']}'!B{cap_config[cap.id]['selected_infra_row']}" 
                         for cap in phase_capabilities]
            formula = "=SUM(" + ",".join(infra_refs) + ")"
            sheet_phase.write_formula(row, 1, formula, currency_format)
        else:
            sheet_phase.write(row, 1, 0, currency_format)
        annual_infra_row = row + 1
        row += 1
            
        # Support - ✅ RELATIVE: =C10*0.2
        sheet_phase.write(row, 0, f'Support & Maintenance ({int(pricing.support_maintenance_pct*100)}%)', text_format)
        sheet_phase.write_formula(row, 1, f'=C{total_phase_delivery_row}*{pricing.support_maintenance_pct}', currency_format)
        support_row = row + 1
        row += 1
        
        # Total annual - ✅ RELATIVE SUM
        sheet_phase.write(row, 0, 'TOTAL ANNUAL RUN', total_format)
        sheet_phase.write_formula(row, 1, f'=SUM(B{annual_costs_start}:B{row})', total_format)
        total_annual_row = row + 1
        
        phase_row_refs[phase_idx] = {
            'sheet_name': sheet_name,
            'total_phase_delivery_row': total_phase_delivery_row,
            'annual_license_row': annual_license_row,
            'annual_infra_row': annual_infra_row,
            'support_row': support_row,
            'total_annual_row': total_annual_row
        }
    
    # ========================================================================
    # TOTALS SHEET (Relative Formulas)
    # ========================================================================
    
    sheet_totals = workbook.add_worksheet('Totals')
    sheet_totals.set_column('A:A', 35)
    sheet_totals.set_column('B:B', 20)
    
    row = 0
    
    sheet_totals.merge_range(row, 0, row, 1, 'Total Program Costs', header_format)
    row += 2
    
    sheet_totals.write(row, 0, 'Executive Summary', subheader_format)
    row += 1
    
    # Total delivery - ✅ RELATIVE: Sum of phase deliveries
    sheet_totals.write(row, 0, 'Total Delivery Cost', text_format)
    phase_delivery_refs = [
        f'{phase_row_refs[i]["sheet_name"]}!C{phase_row_refs[i]["total_phase_delivery_row"]}' 
        for i in range(3)
    ]
    formula = "=SUM(" + ",".join(phase_delivery_refs) + ")"
    sheet_totals.write_formula(row, 1, formula, total_format)
    total_delivery_row = row + 1
    sheet_refs['total_delivery_row'] = total_delivery_row
    row += 1
    
    # Included capabilities count
    sheet_totals.write(row, 0, 'Included Capabilities', text_format)
    cap_refs = [f'Scope!B{scope_rows[f"cap_{cap.id}_included"]}' for cap in session_state.capabilities]
    formula = "=SUM(" + ",".join(cap_refs) + ")"
    sheet_totals.write_formula(row, 1, formula, number_format)
    row += 1
    
    # Total effort days
    sheet_totals.write(row, 0, 'Total Effort Days', text_format)
    effort_refs = [f"'{cap_config[cap.id]['sheet_name']}'!B{cap_config[cap.id]['selected_effort_row']}" 
                   for cap in session_state.capabilities]
    # Add phase overheads
    phase_overhead_refs = [f'Phase{i+1}_Summary!B{phase_row_refs[i]["total_phase_delivery_row"]-2}' for i in range(3)]
    formula = "=SUM(" + ",".join(effort_refs + phase_overhead_refs) + ")"
    sheet_totals.write_formula(row, 1, formula, number_format)
    row += 2
    
    sheet_totals.write(row, 0, 'Cost Category', header_format)
    sheet_totals.write(row, 1, 'Cost (£)', header_format)
    row += 1
    
    # Delivery with filter - ✅ RELATIVE
    sheet_totals.write(row, 0, 'ONE-TIME DELIVERY', subheader_format)
    formula = f'=B{total_delivery_row}*Scope!B{scope_rows["cost_type_delivery"]}'
    sheet_totals.write_formula(row, 1, formula, currency_format)
    delivery_cost_row = row + 1
    row += 2
    
    sheet_totals.write(row, 0, 'ANNUAL RUN COSTS (Year 1)', subheader_format)
    row += 1
    
    annual_costs_start = row + 1
    
    # Licensing with filter - ✅ RELATIVE
    sheet_totals.write(row, 0, '  Licensing', text_format)
    phase_license_refs = [
        f'{phase_row_refs[i]["sheet_name"]}!B{phase_row_refs[i]["annual_license_row"]}' 
        for i in range(3)
    ]
    formula = "=SUM(" + ",".join(phase_license_refs) + f')*Scope!B{scope_rows["cost_type_licensing"]}'
    sheet_totals.write_formula(row, 1, formula, currency_format)
    row += 1
    
    # Infrastructure with filter - ✅ RELATIVE
    sheet_totals.write(row, 0, '  Infrastructure', text_format)
    phase_infra_refs = [
        f'{phase_row_refs[i]["sheet_name"]}!B{phase_row_refs[i]["annual_infra_row"]}' 
        for i in range(3)
    ]
    formula = "=SUM(" + ",".join(phase_infra_refs) + f')*Scope!B{scope_rows["cost_type_infrastructure"]}'
    sheet_totals.write_formula(row, 1, formula, currency_format)
    row += 1
    
    # LLM with filter - ✅ RELATIVE
    llm_cost = total_costs_data.get('llm_costs', {}).get('annual_cost', 0)
    sheet_totals.write(row, 0, '  LLM API', text_format)
    formula = f'={llm_cost}*Scope!B{scope_rows["cost_type_llm_api"]}'
    sheet_totals.write_formula(row, 1, formula, currency_format)
    row += 1
    
    # Support with filter - ✅ RELATIVE
    sheet_totals.write(row, 0, '  Support & Maintenance', text_format)
    phase_support_refs = [
        f'{phase_row_refs[i]["sheet_name"]}!B{phase_row_refs[i]["support_row"]}' 
        for i in range(3)
    ]
    formula = "=SUM(" + ",".join(phase_support_refs) + f')*Scope!B{scope_rows["cost_type_support_maintenance"]}'
    sheet_totals.write_formula(row, 1, formula, currency_format)
    row += 1
    
    # Total annual - ✅ RELATIVE SUM
    sheet_totals.write(row, 0, 'TOTAL ANNUAL RUN', total_format)
    sheet_totals.write_formula(row, 1, f'=SUM(B{annual_costs_start}:B{row})', total_format)
    total_annual_row = row + 1
    sheet_refs['total_annual_row'] = total_annual_row
    row += 2
    
    # Grand total - ✅ RELATIVE
    sheet_totals.write(row, 0, 'TOTAL PROGRAM (Delivery + Year 1)', header_format)
    sheet_totals.write_formula(row, 1, f'=B{delivery_cost_row}+B{total_annual_row}', total_format)
    grand_total_row = row + 1
    sheet_refs['grand_total_row'] = grand_total_row
    
    # ========================================================================
    # TABLE OF CONTENTS (First Sheet)
    # ========================================================================
    
    sheet_toc = workbook.add_worksheet('Table_of_Contents')
    sheet_toc.set_column('A:A', 40)
    sheet_toc.set_column('B:B', 60)
    
    # Make TOC the active sheet
    workbook.worksheets_objs[0], workbook.worksheets_objs[-1] = workbook.worksheets_objs[-1], workbook.worksheets_objs[0]
    sheet_toc.activate()
    
    row = 0
    sheet_toc.merge_range(row, 0, row, 1, 'GenAI Estimation Model - Table of Contents', header_format)
    row += 2
    
    sheet_toc.write(row, 0, 'Quick Summary', subheader_format)
    row += 1
    
    # Summary with relative formulas
    sheet_toc.write(row, 0, 'Total Program Cost (Year 1)', text_format)
    sheet_toc.write_formula(row, 1, f'=Totals!B{grand_total_row}', currency_format)
    row += 1
    
    sheet_toc.write(row, 0, 'Total Delivery Cost', text_format)
    sheet_toc.write_formula(row, 1, f'=Totals!B{total_delivery_row}', currency_format)
    row += 1
    
    sheet_toc.write(row, 0, 'Annual Run Cost (Year 1)', text_format)
    sheet_toc.write_formula(row, 1, f'=Totals!B{total_annual_row}', currency_format)
    row += 1
    
    sheet_toc.write(row, 0, 'Report Generated', text_format)
    sheet_toc.write(row, 1, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), text_format)
    row += 2
    
    sheet_toc.write(row, 0, 'Section', header_format)
    sheet_toc.write(row, 1, 'Description', header_format)
    row += 1
    
    # Main sheets
    main_sheets = [
        ('Scaling_Factors', 'Input parameters - user volumes, data sizes (Year 1 focus)'),
        ('Pricing_Factors', 'Day rates, infrastructure costs, LLM pricing, complexity multipliers'),
        ('Scope', 'Cost types and phase inclusion configuration'),
    ]
    
    for sheet_name, description in main_sheets:
        sheet_toc.write_url(row, 0, f"internal:'{sheet_name}'!A1", link_format, sheet_name)
        sheet_toc.write(row, 1, description, text_format)
        row += 1
    
    row += 1
    
    # Capabilities by phase
    for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]:
        phase_caps = [c for c in session_state.capabilities if c.phase == phase]
        
        sheet_toc.write(row, 0, f'{phase.value} Capabilities ({len(phase_caps)})', subheader_format)
        row += 1
        
        for cap in phase_caps:
            cap_sheet = cap_config[cap.id]['sheet_name']
            sheet_toc.write_url(row, 0, f"internal:'{cap_sheet}'!A1", link_format, f"Cap{cap.id}: {cap.name}")
            sheet_toc.write(row, 1, f"{cap.domain} - {cap.description[:80]}...", text_format)
            row += 1
        row += 1
    
    # Summary sheets
    sheet_toc.write(row, 0, 'Summary Reports', subheader_format)
    row += 1
    
    for phase_idx in range(3):
        sheet_name = phase_row_refs[phase_idx]['sheet_name']
        sheet_toc.write_url(row, 0, f"internal:'{sheet_name}'!A1", link_format, sheet_name)
        sheet_toc.write(row, 1, f'Phase {phase_idx + 1} cost breakdown with scaled infrastructure', text_format)
        row += 1
    
    sheet_toc.write_url(row, 0, "internal:'Totals'!A1", link_format, 'Totals')
    sheet_toc.write(row, 1, 'Total program costs (Year 1 focus)', text_format)
    
    workbook.close()
    output.seek(0)
    return output