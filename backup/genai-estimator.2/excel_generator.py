"""
GenAI Foundational Components - Excel Export Module
===================================================
Handles Excel file generation with formulas and cross-references.

Author: GenAI Architecture Team
Version: 1.0
Last Updated: 2025
"""

import io
import xlsxwriter
from datetime import datetime
from typing import Dict, List
import re

from estimation_profile import (
    Phase, ImplementationOption, Complexity, ROLES, BLENDED_DAY_RATE
)


def sanitize_sheet_name(name: str, max_length: int = 31) -> str:
    """Sanitize string for Excel worksheet name."""
    sanitized = re.sub(r'[\\/*?:\$\$\$\$\s&+,]', '_', name)
    sanitized = re.sub(r'_+', '_', sanitized)
    sanitized = sanitized.strip('_')
    return sanitized[:max_length]


def generate_excel_export(session_state, total_costs_data: Dict) -> io.BytesIO:
    """Generate Excel file with complete estimation model using formulas."""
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
    
    scaling = session_state.scaling_factors
    scaling_rows = {}
    
    sheet_scaling.write(row, 0, 'Active Users', text_format)
    sheet_scaling.write(row, 1, scaling.active_users_year1, number_format)
    sheet_scaling.write(row, 2, scaling.active_users_year2, number_format)
    sheet_scaling.write(row, 3, scaling.active_users_year3, number_format)
    sheet_scaling.write(row, 4, 'Concurrent platform users', text_format)
    scaling_rows['active_users'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Total Requests per Month', text_format)
    sheet_scaling.write(row, 1, scaling.requests_per_month_year1, number_format)
    sheet_scaling.write(row, 2, scaling.requests_per_month_year2, number_format)
    sheet_scaling.write(row, 3, scaling.requests_per_month_year3, number_format)
    sheet_scaling.write(row, 4, 'API calls to GenAI services', text_format)
    scaling_rows['requests_per_month'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Document Corpus GB', text_format)
    sheet_scaling.write(row, 1, scaling.document_corpus_gb_year1, number_format)
    sheet_scaling.write(row, 2, scaling.document_corpus_gb_year2, number_format)
    sheet_scaling.write(row, 3, scaling.document_corpus_gb_year3, number_format)
    sheet_scaling.write(row, 4, 'Total indexed content', text_format)
    scaling_rows['document_corpus_gb'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Documents Ingested per Day', text_format)
    sheet_scaling.write(row, 1, scaling.documents_ingested_per_day_year1, number_format)
    sheet_scaling.write(row, 2, scaling.documents_ingested_per_day_year2, number_format)
    sheet_scaling.write(row, 3, scaling.documents_ingested_per_day_year3, number_format)
    sheet_scaling.write(row, 4, 'New content processing rate', text_format)
    scaling_rows['documents_ingested_per_day'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Vector Dimensions', text_format)
    sheet_scaling.write(row, 1, scaling.vector_dimensions, number_format)
    sheet_scaling.write(row, 2, scaling.vector_dimensions, number_format)
    sheet_scaling.write(row, 3, scaling.vector_dimensions, number_format)
    sheet_scaling.write(row, 4, 'Embedding model size', text_format)
    scaling_rows['vector_dimensions'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Avg Vectors per Query', text_format)
    sheet_scaling.write(row, 1, scaling.avg_vectors_per_query_year1, number_format)
    sheet_scaling.write(row, 2, scaling.avg_vectors_per_query_year2, number_format)
    sheet_scaling.write(row, 3, scaling.avg_vectors_per_query_year3, number_format)
    sheet_scaling.write(row, 4, 'Retrieved candidates', text_format)
    scaling_rows['avg_vectors_per_query'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Complex Query Percent', text_format)
    sheet_scaling.write(row, 1, scaling.complex_query_pct_year1, percent_format)
    sheet_scaling.write(row, 2, scaling.complex_query_pct_year2, percent_format)
    sheet_scaling.write(row, 3, scaling.complex_query_pct_year3, percent_format)
    sheet_scaling.write(row, 4, 'Multi-hop reasoning required', text_format)
    scaling_rows['complex_query_pct'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Agent Workflows per Month', text_format)
    sheet_scaling.write(row, 1, scaling.agent_workflows_per_month_year1, number_format)
    sheet_scaling.write(row, 2, scaling.agent_workflows_per_month_year2, number_format)
    sheet_scaling.write(row, 3, scaling.agent_workflows_per_month_year3, number_format)
    sheet_scaling.write(row, 4, 'Autonomous task executions', text_format)
    scaling_rows['agent_workflows_per_month'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Knowledge Graph Nodes', text_format)
    sheet_scaling.write(row, 1, scaling.knowledge_graph_nodes_year1, number_format)
    sheet_scaling.write(row, 2, scaling.knowledge_graph_nodes_year2, number_format)
    sheet_scaling.write(row, 3, scaling.knowledge_graph_nodes_year3, number_format)
    sheet_scaling.write(row, 4, 'Entities in graph store', text_format)
    scaling_rows['knowledge_graph_nodes'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Avg Prompt Tokens', text_format)
    sheet_scaling.write(row, 1, scaling.avg_prompt_tokens_year1, number_format)
    sheet_scaling.write(row, 2, scaling.avg_prompt_tokens_year2, number_format)
    sheet_scaling.write(row, 3, scaling.avg_prompt_tokens_year3, number_format)
    sheet_scaling.write(row, 4, 'Context window usage', text_format)
    scaling_rows['avg_prompt_tokens'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Avg Completion Tokens', text_format)
    sheet_scaling.write(row, 1, scaling.avg_completion_tokens_year1, number_format)
    sheet_scaling.write(row, 2, scaling.avg_completion_tokens_year2, number_format)
    sheet_scaling.write(row, 3, scaling.avg_completion_tokens_year3, number_format)
    sheet_scaling.write(row, 4, 'Generated response length', text_format)
    scaling_rows['avg_completion_tokens'] = row + 1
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
    
    for role_name, role in ROLES.items():
        sheet_pricing.write(row, 0, role_name, text_format)
        sheet_pricing.write(row, 1, role.day_rate_gbp, currency_format)
        # RELATIVE: =B2*220
        sheet_pricing.write_formula(row, 2, '=B%d*220' % (row+1), currency_format, role.day_rate_gbp * 220)
        sheet_pricing.write(row, 3, role.description, text_format)
        pricing_rows[role_name] = row + 1
        row += 1
    
    sheet_pricing.write(row, 0, 'Blended Day Rate Overheads', text_format)
    sheet_pricing.write(row, 1, BLENDED_DAY_RATE, currency_format)
    sheet_pricing.write(row, 2, '', text_format)
    sheet_pricing.write(row, 3, 'Used for overhead calculations', text_format)
    pricing_rows['blended_day_rate'] = row + 1
    row += 2
    
    sheet_pricing.write(row, 0, 'Infrastructure Unit Costs', header_format)
    sheet_pricing.write(row, 1, 'Unit Cost GBP', header_format)
    sheet_pricing.write(row, 2, 'Unit', header_format)
    row += 1
    
    infra = session_state.infra_pricing
    
    infra_items = [
        ('Compute vCPU hour', infra.compute_vcpu_hour_gbp, 'hour'),
        ('GPU A100 hour', infra.gpu_a100_hour_gbp, 'hour'),
        ('Storage GB month', infra.storage_gb_month_gbp, 'GB'),
        ('Vector DB GB month', infra.vector_db_gb_month_gbp, 'GB'),
        ('Network GB egress', infra.network_gb_egress_gbp, 'GB'),
        ('Managed Service Baseline', infra.managed_service_baseline_gbp, 'service per month')
    ]
    
    for item_name, cost, unit in infra_items:
        sheet_pricing.write(row, 0, item_name, text_format)
        sheet_pricing.write(row, 1, cost, currency_format)
        sheet_pricing.write(row, 2, unit, text_format)
        pricing_rows[f'infra_{item_name}'] = row + 1
        row += 1
    
    row += 1
    
    sheet_pricing.write(row, 0, 'LLM API Costs per 1M tokens', header_format)
    sheet_pricing.write(row, 1, 'Input GBP', header_format)
    sheet_pricing.write(row, 2, 'Output GBP', header_format)
    row += 1
    
    llm = session_state.llm_pricing
    
    llm_items = [
        ('GPT4_Turbo', llm.gpt4_turbo_input, llm.gpt4_turbo_output),
        ('GPT35_Turbo', llm.gpt35_turbo_input, llm.gpt35_turbo_output),
        ('Claude3_Opus', llm.claude3_opus_input, llm.claude3_opus_output),
        ('Claude3_Sonnet', llm.claude3_sonnet_input, llm.claude3_sonnet_output),
        ('Llama3_70B', llm.llama3_70b_input, llm.llama3_70b_output),
        ('Default_for_calc', llm.default_input, llm.default_output)
    ]
    
    for model_name, input_cost, output_cost in llm_items:
        sheet_pricing.write(row, 0, model_name, text_format)
        sheet_pricing.write(row, 1, input_cost, currency_format)
        sheet_pricing.write(row, 2, output_cost, currency_format)
        if 'Default' in model_name:
            pricing_rows['llm_default_input'] = row + 1
            pricing_rows['llm_default_output'] = row + 1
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
    sheet_scope.write(row, 1, 'Included 1 or 0', header_format)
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
        'infrastructure': 'Cloud hosting costs compute storage networking',
        'llm_api': 'Token consumption costs',
        'support_maintenance': '20 percent of delivery cost annually'
    }
    
    for cost_type, included in session_state.cost_types_included.items():
        sheet_scope.write(row, 0, cost_type.replace('_', ' ').title(), text_format)
        sheet_scope.write(row, 1, 1 if included else 0, number_format)
        sheet_scope.write(row, 2, cost_type_descriptions[cost_type], text_format)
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
    sheet_scope.write(row, 1, 'Included 1 or 0', subheader_format)
    sheet_scope.write(row, 2, 'Selected Option A B or C', subheader_format)
    row += 1
    
    for cap in session_state.capabilities:
        included = session_state.capability_included.get(cap.id, True)
        option = session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
        
        option_letter = 'B'
        if option == ImplementationOption.CHEAPEST:
            option_letter = 'A'
        elif option == ImplementationOption.BEST_IN_CLASS:
            option_letter = 'C'
        
        sheet_scope.write(row, 0, f"Cap{cap.id} {cap.name}", text_format)
        sheet_scope.write(row, 1, 1 if included else 0, number_format)
        sheet_scope.write(row, 2, option_letter, text_format)
        scope_rows[f'cap_{cap.id}_included'] = row + 1
        scope_rows[f'cap_{cap.id}_option'] = row + 1
        
        row += 1
    
    # ========================================================================
    # SHEETS 5-21: Individual Capabilities
    # ========================================================================
    
    # First pass: create sheet names
    for cap in session_state.capabilities:
        sheet_name = f"Cap{cap.id}"
        cap_config[cap.id] = {'sheet_name': sheet_name}
    
    # Second pass: populate sheets
    for cap in session_state.capabilities:
        sheet_name = cap_config[cap.id]['sheet_name']
        sheet_cap = workbook.add_worksheet(sheet_name)
        sheet_cap.set_column('A:A', 30)
        sheet_cap.set_column('B:D', 25)
        
        row = 0
        
        # Header
        sheet_cap.merge_range(row, 0, row, 3, f"Capability {cap.id} {cap.name}", header_format)
        row += 1
        
        # Metadata
        sheet_cap.write(row, 0, 'Phase', subheader_format)
        sheet_cap.write(row, 1, cap.phase.value, text_format)
        sheet_cap.write(row, 2, 'Domain', subheader_format)
        sheet_cap.write(row, 3, cap.domain, text_format)
        row += 1
        
        sheet_cap.write(row, 0, 'Included', subheader_format)
        # RELATIVE: =Scope!B15 (needs absolute: =Scope!\$B\$15)
        included_val = 1 if session_state.capability_included.get(cap.id, True) else 0
        sheet_cap.write_formula(row, 1, '=Scope!B%d' % scope_rows[f'cap_{cap.id}_included'], number_format, included_val)
        included_ref_row = row + 1
        
        sheet_cap.write(row, 2, 'Selected Option', subheader_format)
        # RELATIVE: =Scope!C15 (needs absolute: =Scope!\$C\$15)
        option = session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
        option_letter = 'B' if option == ImplementationOption.BALANCED else ('A' if option == ImplementationOption.CHEAPEST else 'C')
        sheet_cap.write_formula(row, 3, '=Scope!C%d' % scope_rows[f'cap_{cap.id}_option'], text_format, option_letter)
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
            sheet_cap.merge_range(row, 0, row, 3, feature, text_format)
            row += 1
        row += 1
        
        # Implementation Options
        sheet_cap.merge_range(row, 0, row, 3, 'Implementation Options', header_format)
        row += 1
        
        # Headers
        sheet_cap.write(row, 0, 'Attribute', subheader_format)
        sheet_cap.write(row, 1, 'Option A Cheapest', subheader_format)
        sheet_cap.write(row, 2, 'Option B Balanced', subheader_format)
        sheet_cap.write(row, 3, 'Option C Best in Class', subheader_format)
        row += 1
        
        # Static info
        sheet_cap.write(row, 0, 'Tools', text_format)
        sheet_cap.write(row, 1, cap.option_a.tools, text_format)
        sheet_cap.write(row, 2, cap.option_b.tools, text_format)
        sheet_cap.write(row, 3, cap.option_c.tools, text_format)
        row += 1
        
        sheet_cap.write(row, 0, 'Deployment', text_format)
        sheet_cap.write(row, 1, cap.option_a.deployment, text_format)
        sheet_cap.write(row, 2, cap.option_b.deployment, text_format)
        sheet_cap.write(row, 3, cap.option_c.deployment, text_format)
        row += 1
        
        sheet_cap.write(row, 0, 'Complexity', text_format)
        sheet_cap.write(row, 1, cap.option_a.complexity.value, text_format)
        sheet_cap.write(row, 2, cap.option_b.complexity.value, text_format)
        sheet_cap.write(row, 3, cap.option_c.complexity.value, text_format)
        row += 1
        
        # Base Effort (editable)
        sheet_cap.write(row, 0, 'Base Effort days', text_format)
        sheet_cap.write(row, 1, cap.option_a.effort_days, number_format)
        sheet_cap.write(row, 2, cap.option_b.effort_days, number_format)
        sheet_cap.write(row, 3, cap.option_c.effort_days, number_format)
        base_effort_row = row + 1
        row += 1
        
        # Role breakdown
        sheet_cap.write(row, 0, 'Role Breakdown', subheader_format)
        sheet_cap.write(row, 1, '', subheader_format)
        sheet_cap.write(row, 2, '', subheader_format)
        sheet_cap.write(row, 3, '', subheader_format)
        row += 1
        
        all_roles = set()
        for impl in [cap.option_a, cap.option_b, cap.option_c]:
            all_roles.update(impl.roles.keys())
        
        role_rows_map = {}
        role_breakdown_start_row = row + 1
        
        for role_name in sorted(all_roles):
            sheet_cap.write(row, 0, f"  {role_name}", text_format)
            
            days_a = cap.option_a.roles.get(role_name, 0)
            days_b = cap.option_b.roles.get(role_name, 0)
            days_c = cap.option_c.roles.get(role_name, 0)
            
            sheet_cap.write(row, 1, days_a, number_format)
            sheet_cap.write(row, 2, days_b, number_format)
            sheet_cap.write(row, 3, days_c, number_format)
            role_rows_map[role_name] = row + 1
            row += 1
        
        role_breakdown_end_row = row
        row += 1
        
        # Total effort
        sheet_cap.write(row, 0, 'Total Effort days', subheader_format)
        
        if len(role_rows_map) > 0:
            sum_a = sum(cap.option_a.roles.get(r, 0) for r in all_roles)
            sum_b = sum(cap.option_b.roles.get(r, 0) for r in all_roles)
            sum_c = sum(cap.option_c.roles.get(r, 0) for r in all_roles)
            
            # RELATIVE: =SUM(B20:B22)
            sheet_cap.write_formula(row, 1, '=SUM(B%d:B%d)' % (role_breakdown_start_row, role_breakdown_end_row), number_format, sum_a)
            sheet_cap.write_formula(row, 2, '=SUM(C%d:C%d)' % (role_breakdown_start_row, role_breakdown_end_row), number_format, sum_b)
            sheet_cap.write_formula(row, 3, '=SUM(D%d:D%d)' % (role_breakdown_start_row, role_breakdown_end_row), number_format, sum_c)
        else:
            sheet_cap.write(row, 1, 0, number_format)
            sheet_cap.write(row, 2, 0, number_format)
            sheet_cap.write(row, 3, 0, number_format)
        total_effort_row = row + 1
        row += 1
        
        # Base delivery cost
        sheet_cap.write(row, 0, 'Base Delivery Cost', subheader_format)
        
        for col_idx, col_letter in enumerate(['B', 'C', 'D'], start=1):
            role_cost_parts = []
            calc_value = 0
            
            for role_name in sorted(all_roles):
                if role_name in ROLES:
                    role_row = role_rows_map[role_name]
                    role_rate_row = pricing_rows.get(role_name)
                    
                    if role_rate_row:
                        # RELATIVE: =(B20*Pricing_Factors!B2) (needs absolute on Pricing_Factors!\$B\$2)
                        part = '(%s%d*Pricing_Factors!B%d)' % (col_letter, role_row, role_rate_row)
                        role_cost_parts.append(part)
                        
                        if col_letter == 'B':
                            role_days = cap.option_a.roles.get(role_name, 0)
                        elif col_letter == 'C':
                            role_days = cap.option_b.roles.get(role_name, 0)
                        else:
                            role_days = cap.option_c.roles.get(role_name, 0)
                        calc_value += role_days * ROLES[role_name].day_rate_gbp
            
            if role_cost_parts:
                formula = "=" + "+".join(role_cost_parts)
                sheet_cap.write_formula(row, col_idx, formula, currency_format, calc_value)
            else:
                sheet_cap.write(row, col_idx, 0, currency_format)
        
        base_delivery_cost_row = row + 1
        row += 1
        
        # Total delivery cost
        sheet_cap.write(row, 0, 'Total Delivery Cost', total_format)
        
        calc_a = sum(cap.option_a.roles.get(r, 0) * ROLES[r].day_rate_gbp for r in all_roles if r in ROLES)
        calc_b = sum(cap.option_b.roles.get(r, 0) * ROLES[r].day_rate_gbp for r in all_roles if r in ROLES)
        calc_c = sum(cap.option_c.roles.get(r, 0) * ROLES[r].day_rate_gbp for r in all_roles if r in ROLES)
        
        # RELATIVE: =B30
        sheet_cap.write_formula(row, 1, '=B%d' % base_delivery_cost_row, total_format, calc_a)
        sheet_cap.write_formula(row, 2, '=C%d' % base_delivery_cost_row, total_format, calc_b)
        sheet_cap.write_formula(row, 3, '=D%d' % base_delivery_cost_row, total_format, calc_c)
        total_delivery_cost_row = row + 1
        row += 2
        
        # Annual costs
        sheet_cap.write(row, 0, 'Annual License', text_format)
        sheet_cap.write(row, 1, cap.option_a.annual_license_gbp, currency_format)
        sheet_cap.write(row, 2, cap.option_b.annual_license_gbp, currency_format)
        sheet_cap.write(row, 3, cap.option_c.annual_license_gbp, currency_format)
        annual_license_row = row + 1
        row += 1
        
        sheet_cap.write(row, 0, 'Monthly Infrastructure', text_format)
        sheet_cap.write(row, 1, cap.option_a.monthly_infra_gbp, currency_format)
        sheet_cap.write(row, 2, cap.option_b.monthly_infra_gbp, currency_format)
        sheet_cap.write(row, 3, cap.option_c.monthly_infra_gbp, currency_format)
        monthly_infra_row = row + 1
        row += 1
        
        sheet_cap.write(row, 0, 'Annual Infrastructure', text_format)
        # RELATIVE: =B35*12
        sheet_cap.write_formula(row, 1, '=B%d*12' % monthly_infra_row, currency_format, cap.option_a.monthly_infra_gbp * 12)
        sheet_cap.write_formula(row, 2, '=C%d*12' % monthly_infra_row, currency_format, cap.option_b.monthly_infra_gbp * 12)
        sheet_cap.write_formula(row, 3, '=D%d*12' % monthly_infra_row, currency_format, cap.option_c.monthly_infra_gbp * 12)
        annual_infra_row = row + 1
        row += 2
        
        # SELECTED OPTION SUMMARY
        sheet_cap.write(row, 0, 'SELECTED OPTION SUMMARY', header_format)
        sheet_cap.write(row, 1, 'Value', header_format)
        row += 1
        
        # Calculate selected values
        included_actual = session_state.capability_included.get(cap.id, True)
        option_actual = session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
        
        if option_actual == ImplementationOption.CHEAPEST:
            selected_effort = sum(cap.option_a.roles.get(r, 0) for r in all_roles)
            selected_cost = calc_a
            selected_license = cap.option_a.annual_license_gbp
            selected_infra = cap.option_a.monthly_infra_gbp * 12
        elif option_actual == ImplementationOption.BEST_IN_CLASS:
            selected_effort = sum(cap.option_c.roles.get(r, 0) for r in all_roles)
            selected_cost = calc_c
            selected_license = cap.option_c.annual_license_gbp
            selected_infra = cap.option_c.monthly_infra_gbp * 12
        else:
            selected_effort = sum(cap.option_b.roles.get(r, 0) for r in all_roles)
            selected_cost = calc_b
            selected_license = cap.option_b.annual_license_gbp
            selected_infra = cap.option_b.monthly_infra_gbp * 12
        
        if not included_actual:
            selected_effort = 0
            selected_cost = 0
            selected_license = 0
            selected_infra = 0
        
        # Total Effort Days
        sheet_cap.write(row, 0, 'Total Effort Days', text_format)
        # RELATIVE: =IF(B3=1,IF(D3="A",B25,IF(D3="C",D25,C25)),0) (needs absolute on B3, D3)
        formula = '=IF(B%d=1,IF(D%d="A",B%d,IF(D%d="C",D%d,C%d)),0)' % (
            included_ref_row, option_ref_row, total_effort_row,
            option_ref_row, total_effort_row, total_effort_row
        )
        sheet_cap.write_formula(row, 1, formula, number_format, selected_effort)
        selected_effort_row = row + 1
        row += 1
        
        # Total Delivery Cost
        sheet_cap.write(row, 0, 'Total Delivery Cost', text_format)
        # RELATIVE: =IF(B3=1,IF(D3="A",B31,IF(D3="C",D31,C31)),0) (needs absolute on B3, D3)
        formula = '=IF(B%d=1,IF(D%d="A",B%d,IF(D%d="C",D%d,C%d)),0)' % (
            included_ref_row, option_ref_row, total_delivery_cost_row,
            option_ref_row, total_delivery_cost_row, total_delivery_cost_row
        )
        sheet_cap.write_formula(row, 1, formula, currency_format, selected_cost)
        selected_delivery_row = row + 1
        row += 1
        
        # Annual License
        sheet_cap.write(row, 0, 'Annual License', text_format)
        # RELATIVE: =IF(B3=1,IF(D3="A",B33,IF(D3="C",D33,C33)),0) (needs absolute on B3, D3)
        formula = '=IF(B%d=1,IF(D%d="A",B%d,IF(D%d="C",D%d,C%d)),0)' % (
            included_ref_row, option_ref_row, annual_license_row,
            option_ref_row, annual_license_row, annual_license_row
        )
        sheet_cap.write_formula(row, 1, formula, currency_format, selected_license)
        selected_license_row = row + 1
        row += 1
        
        # Annual Infrastructure
        sheet_cap.write(row, 0, 'Annual Infrastructure', text_format)
        # RELATIVE: =IF(B3=1,IF(D3="A",B36,IF(D3="C",D36,C36)),0) (needs absolute on B3, D3)
        formula = '=IF(B%d=1,IF(D%d="A",B%d,IF(D%d="C",D%d,C%d)),0)' % (
            included_ref_row, option_ref_row, annual_infra_row,
            option_ref_row, annual_infra_row, annual_infra_row
        )
        sheet_cap.write_formula(row, 1, formula, currency_format, selected_infra)
        selected_infra_row = row + 1
        row += 2
        
        # Store references
        cap_config[cap.id]['selected_effort_row'] = selected_effort_row
        cap_config[cap.id]['selected_delivery_row'] = selected_delivery_row
        cap_config[cap.id]['selected_license_row'] = selected_license_row
        cap_config[cap.id]['selected_infra_row'] = selected_infra_row
        
        # Technology info
        sheet_cap.write(row, 0, 'Approved Tech', subheader_format)
        row += 1
        if cap.approved_tech:
            sheet_cap.merge_range(row, 0, row, 3, ', '.join(cap.approved_tech), text_format)
        else:
            sheet_cap.merge_range(row, 0, row, 3, "None available", text_format)
        row += 1
        
        if cap.oss_recommendations:
            sheet_cap.write(row, 0, 'OSS Recommendations', subheader_format)
            row += 1
            sheet_cap.merge_range(row, 0, row, 3, ', '.join(cap.oss_recommendations), text_format)
            row += 1
    
    # ========================================================================
    # SHEETS 22-24: Phase Summaries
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
        
        sheet_phase.write(row, 0, 'Phase Included', text_format)
        phase_included = 1 if session_state.phase_included.get(phase, True) else 0
        # RELATIVE: =Scope!B9 (needs absolute: =Scope!\$B\$9)
        sheet_phase.write_formula(row, 1, '=Scope!B%d' % scope_rows[f'phase_{phase_idx + 1}'], number_format, phase_included)
        phase_included_row = row + 1
        row += 2
        
        sheet_phase.write(row, 0, 'Capability', header_format)
        sheet_phase.write(row, 1, 'Effort Days', header_format)
        sheet_phase.write(row, 2, 'Cost GBP', header_format)
        row += 1
        
        capability_detail_start_row = row + 1
        
        for cap in phase_capabilities:
            cap_sheet = cap_config[cap.id]['sheet_name']
            
            sheet_phase.write_url(row, 0, 
                f"internal:'{cap_sheet}'!A1",
                link_format,
                f"Cap{cap.id} {cap.name}")
            
            effort_row = cap_config[cap.id]['selected_effort_row']
            delivery_row = cap_config[cap.id]['selected_delivery_row']
            
            # RELATIVE: =Cap1!B40 (needs absolute: =Cap1!\$B\$40)
            sheet_phase.write_formula(row, 1, '=%s!B%d' % (cap_sheet, effort_row), number_format)
            sheet_phase.write_formula(row, 2, '=%s!B%d' % (cap_sheet, delivery_row), currency_format)
            
            row += 1
        
        sheet_phase.write(row, 0, 'TOTAL PHASE DELIVERY COST', total_format)
        if len(phase_capabilities) > 0:
            # RELATIVE: =SUM(B7:B12)
            sheet_phase.write_formula(row, 1, '=SUM(B%d:B%d)' % (capability_detail_start_row, row), number_format)
            sheet_phase.write_formula(row, 2, '=SUM(C%d:C%d)' % (capability_detail_start_row, row), total_format)
        else:
            sheet_phase.write(row, 1, 0, number_format)
            sheet_phase.write(row, 2, 0, total_format)
        total_phase_delivery_row = row + 1
        row += 2
        
        sheet_phase.write(row, 0, 'ANNUAL RECURRING COSTS', subheader_format)
        row += 1
        
        annual_costs_start = row + 1
        
        # License
        sheet_phase.write(row, 0, 'Annual License', text_format)
        if len(phase_capabilities) > 0:
            license_parts = []
            for cap in phase_capabilities:
                cap_sheet = cap_config[cap.id]['sheet_name']
                license_row = cap_config[cap.id]['selected_license_row']
                # RELATIVE: =Cap1!B42 (needs absolute: =Cap1!\$B\$42)
                license_parts.append('%s!B%d' % (cap_sheet, license_row))
            formula = "=SUM(" + ",".join(license_parts) + ")"
            sheet_phase.write_formula(row, 1, formula, currency_format)
        else:
            sheet_phase.write(row, 1, 0, currency_format)
        annual_license_row = row + 1
        row += 1
        
        # Infrastructure
        sheet_phase.write(row, 0, 'Annual Infrastructure', text_format)
        if len(phase_capabilities) > 0:
            infra_parts = []
            for cap in phase_capabilities:
                cap_sheet = cap_config[cap.id]['sheet_name']
                infra_row = cap_config[cap.id]['selected_infra_row']
                # RELATIVE: =Cap1!B43 (needs absolute: =Cap1!\$B\$43)
                infra_parts.append('%s!B%d' % (cap_sheet, infra_row))
            formula = "=SUM(" + ",".join(infra_parts) + ")"
            sheet_phase.write_formula(row, 1, formula, currency_format)
        else:
            sheet_phase.write(row, 1, 0, currency_format)
        annual_infra_row = row + 1
        row += 1
        
        # Support
        sheet_phase.write(row, 0, 'Support and Maintenance Annual', text_format)
        # RELATIVE: =C13*0.2
        sheet_phase.write_formula(row, 1, '=C%d*0.2' % total_phase_delivery_row, currency_format)
        support_row = row + 1
        row += 1
        
        # Total annual
        sheet_phase.write(row, 0, 'TOTAL ANNUAL RUN', total_format)
        # RELATIVE: =SUM(B16:B18)
        sheet_phase.write_formula(row, 1, '=SUM(B%d:B%d)' % (annual_costs_start, row), total_format)
        total_annual_row = row + 1
        row += 1
        
        phase_row_refs[phase_idx] = {
            'sheet_name': sheet_name,
            'total_phase_delivery_row': total_phase_delivery_row,
            'annual_license_row': annual_license_row,
            'annual_infra_row': annual_infra_row,
            'support_row': support_row,
            'total_annual_row': total_annual_row
        }
    
    # ========================================================================
    # SHEET 25: Totals
    # ========================================================================
    
    sheet_totals = workbook.add_worksheet('Totals')
    sheet_totals.set_column('A:A', 35)
    sheet_totals.set_column('B:B', 20)
    
    row = 0
    
    sheet_totals.merge_range(row, 0, row, 1, 'Total Program Costs', header_format)
    row += 2
    
    sheet_totals.write(row, 0, 'Executive Summary', subheader_format)
    row += 1
    
    # Total delivery
    sheet_totals.write(row, 0, 'Total Delivery Cost', text_format)
    # RELATIVE: =Phase1_Summary!C13+Phase2_Summary!C13+Phase3_Summary!C13 (needs absolute on cross-sheet)
    formula = '=%s!C%d+%s!C%d+%s!C%d' % (
        phase_row_refs[0]['sheet_name'], phase_row_refs[0]['total_phase_delivery_row'],
        phase_row_refs[1]['sheet_name'], phase_row_refs[1]['total_phase_delivery_row'],
        phase_row_refs[2]['sheet_name'], phase_row_refs[2]['total_phase_delivery_row']
    )
    sheet_totals.write_formula(row, 1, formula, total_format)
    total_delivery_row = row + 1
    sheet_refs['total_delivery_row'] = total_delivery_row
    row += 1
    
    # Count included capabilities
    sheet_totals.write(row, 0, 'Included Capabilities', text_format)
    cap_refs = []
    for cap in session_state.capabilities:
        # RELATIVE: =Scope!B15 (needs absolute: =Scope!\$B\$15)
        cap_refs.append('Scope!B%d' % scope_rows[f'cap_{cap.id}_included'])
    formula = "=SUM(" + ",".join(cap_refs) + ")"
    sheet_totals.write_formula(row, 1, formula, number_format)
    row += 2
    
    sheet_totals.write(row, 0, 'Cost Category', header_format)
    sheet_totals.write(row, 1, 'Cost GBP', header_format)
    row += 1
    
    # Delivery
    sheet_totals.write(row, 0, 'ONE TIME DELIVERY', subheader_format)
    # RELATIVE: =B4*Scope!B2 (needs absolute: =B4*Scope!\$B\$2)
    formula = '=B%d*Scope!B%d' % (total_delivery_row, scope_rows['cost_type_delivery'])
    sheet_totals.write_formula(row, 1, formula, currency_format)
    delivery_cost_row = row + 1
    row += 2
    
    sheet_totals.write(row, 0, 'ANNUAL RUN COSTS', subheader_format)
    row += 1
    
    annual_costs_start = row + 1
    
    # Licensing
    sheet_totals.write(row, 0, '  Licensing', text_format)
    # RELATIVE: =(Phase1_Summary!B16+Phase2_Summary!B16+Phase3_Summary!B16)*Scope!B3
    formula = '=(%s!B%d+%s!B%d+%s!B%d)*Scope!B%d' % (
        phase_row_refs[0]['sheet_name'], phase_row_refs[0]['annual_license_row'],
        phase_row_refs[1]['sheet_name'], phase_row_refs[1]['annual_license_row'],
        phase_row_refs[2]['sheet_name'], phase_row_refs[2]['annual_license_row'],
        scope_rows['cost_type_licensing']
    )
    sheet_totals.write_formula(row, 1, formula, currency_format)
    row += 1
    
    # Infrastructure
    sheet_totals.write(row, 0, '  Infrastructure', text_format)
    # RELATIVE: =(Phase1_Summary!B17+Phase2_Summary!B17+Phase3_Summary!B17)*Scope!B4
    formula = '=(%s!B%d+%s!B%d+%s!B%d)*Scope!B%d' % (
        phase_row_refs[0]['sheet_name'], phase_row_refs[0]['annual_infra_row'],
        phase_row_refs[1]['sheet_name'], phase_row_refs[1]['annual_infra_row'],
        phase_row_refs[2]['sheet_name'], phase_row_refs[2]['annual_infra_row'],
        scope_rows['cost_type_infrastructure']
    )
    sheet_totals.write_formula(row, 1, formula, currency_format)
    row += 1
    
    # LLM
    llm_cost = total_costs_data['llm_costs']['annual_cost']
    sheet_totals.write(row, 0, '  LLM API', text_format)
    sheet_totals.write(row, 1, llm_cost, currency_format)
    llm_api_row = row + 1
    row += 1
    
    # Support
    sheet_totals.write(row, 0, '  Support and Maintenance', text_format)
    # RELATIVE: =(Phase1_Summary!B18+Phase2_Summary!B18+Phase3_Summary!B18)*Scope!B6
    formula = '=(%s!B%d+%s!B%d+%s!B%d)*Scope!B%d' % (
        phase_row_refs[0]['sheet_name'], phase_row_refs[0]['support_row'],
        phase_row_refs[1]['sheet_name'], phase_row_refs[1]['support_row'],
        phase_row_refs[2]['sheet_name'], phase_row_refs[2]['support_row'],
        scope_rows['cost_type_support_maintenance']
    )
    sheet_totals.write_formula(row, 1, formula, currency_format)
    row += 1
    
    # Total annual
    sheet_totals.write(row, 0, 'TOTAL ANNUAL RUN', total_format)
    # RELATIVE: =SUM(B10:B13)
    sheet_totals.write_formula(row, 1, '=SUM(B%d:B%d)' % (annual_costs_start, row), total_format)
    total_annual_row = row + 1
    sheet_refs['total_annual_row'] = total_annual_row
    row += 2
    
    # Grand total
    sheet_totals.write(row, 0, 'TOTAL PROGRAM Delivery plus Year 1', header_format)
    # RELATIVE: =B7+B14
    sheet_totals.write_formula(row, 1, '=B%d+B%d' % (delivery_cost_row, total_annual_row), total_format)
    grand_total_row = row + 1
    sheet_refs['grand_total_row'] = grand_total_row
    row += 2
    
    # LLM breakdown
    sheet_totals.write(row, 0, 'LLM API Cost Breakdown', header_format)
    sheet_totals.write(row, 1, 'Amount GBP', header_format)
    row += 1
    
    sheet_totals.write(row, 0, 'Embeddings Monthly', text_format)
    sheet_totals.write(row, 1, total_costs_data['llm_costs']['embedding_cost_monthly'], currency_format)
    embeddings_monthly_row = row + 1
    row += 1
    
    sheet_totals.write(row, 0, 'Generation Monthly', text_format)
    sheet_totals.write(row, 1, total_costs_data['llm_costs']['generation_cost_monthly'], currency_format)
    generation_monthly_row = row + 1
    row += 1
    
    sheet_totals.write(row, 0, 'Agent Workflows Monthly', text_format)
    sheet_totals.write(row, 1, total_costs_data['llm_costs']['agent_cost_monthly'], currency_format)
    agent_monthly_row = row + 1
    row += 1
    
    sheet_totals.write(row, 0, 'TOTAL Monthly', subheader_format)
    # RELATIVE: =B19+B20+B21
    sheet_totals.write_formula(row, 1, '=B%d+B%d+B%d' % (embeddings_monthly_row, generation_monthly_row, agent_monthly_row), total_format)
    llm_monthly_row = row + 1
    row += 1
    
    sheet_totals.write(row, 0, 'TOTAL Annual', subheader_format)
    # RELATIVE: =B22*12
    sheet_totals.write_formula(row, 1, '=B%d*12' % llm_monthly_row, total_format)
    llm_annual_row = row + 1
    row += 2
    
    # Phase Cost Breakdown Table
    sheet_totals.write(row, 0, 'Phase Cost Breakdown', header_format)
    sheet_totals.write(row, 1, 'Delivery Cost', header_format)
    sheet_totals.write(row, 2, 'Annual License', header_format)
    sheet_totals.write(row, 3, 'Annual Infrastructure', header_format)
    sheet_totals.write(row, 4, 'Annual Support', header_format)
    row += 1
    
    phase_breakdown_start_row = row + 1
    
    for phase_idx in range(3):
        phase_name = f"Phase {phase_idx + 1}"
        sheet_totals.write(row, 0, phase_name, text_format)
        
        # RELATIVE: =Phase1_Summary!C13 (needs absolute: =Phase1_Summary!\$C\$13)
        sheet_totals.write_formula(row, 1, '=%s!C%d' % (phase_row_refs[phase_idx]['sheet_name'], phase_row_refs[phase_idx]['total_phase_delivery_row']), currency_format)
        sheet_totals.write_formula(row, 2, '=%s!B%d' % (phase_row_refs[phase_idx]['sheet_name'], phase_row_refs[phase_idx]['annual_license_row']), currency_format)
        sheet_totals.write_formula(row, 3, '=%s!B%d' % (phase_row_refs[phase_idx]['sheet_name'], phase_row_refs[phase_idx]['annual_infra_row']), currency_format)
        sheet_totals.write_formula(row, 4, '=%s!B%d' % (phase_row_refs[phase_idx]['sheet_name'], phase_row_refs[phase_idx]['support_row']), currency_format)
        row += 1
    
    # Totals row
    sheet_totals.write(row, 0, 'TOTAL ALL PHASES', total_format)
    # RELATIVE: =SUM(B26:B28)
    sheet_totals.write_formula(row, 1, '=SUM(B%d:B%d)' % (phase_breakdown_start_row, row), total_format)
    sheet_totals.write_formula(row, 2, '=SUM(C%d:C%d)' % (phase_breakdown_start_row, row), total_format)
    sheet_totals.write_formula(row, 3, '=SUM(D%d:D%d)' % (phase_breakdown_start_row, row), total_format)
    sheet_totals.write_formula(row, 4, '=SUM(E%d:E%d)' % (phase_breakdown_start_row, row), total_format)
    
    # ========================================================================
    # SHEET 1: Table of Contents
    # ========================================================================
    
    sheet_toc = workbook.add_worksheet('Table_of_Contents')
    sheet_toc.set_column('A:A', 40)
    sheet_toc.set_column('B:B', 60)
    
    sheet_toc.activate()
    
    row = 0
    sheet_toc.merge_range(row, 0, row, 1, 'GenAI Foundational Components Estimation Model', header_format)
    row += 1
    sheet_toc.merge_range(row, 0, row, 1, 'Table of Contents', header_format)
    row += 2
    
    sheet_toc.write(row, 0, 'Quick Summary', subheader_format)
    row += 1
    
    sheet_toc.write(row, 0, 'Total Program Cost', text_format)
    # RELATIVE: =Totals!B15 (needs absolute: =Totals!\$B\$15)
    sheet_toc.write_formula(row, 1, '=Totals!B%d' % sheet_refs['grand_total_row'], currency_format)
    row += 1
    
    sheet_toc.write(row, 0, 'Total Delivery Cost', text_format)
    # RELATIVE: =Totals!B4 (needs absolute: =Totals!\$B\$4)
    sheet_toc.write_formula(row, 1, '=Totals!B%d' % sheet_refs['total_delivery_row'], currency_format)
    row += 1
    
    sheet_toc.write(row, 0, 'Annual Run Cost', text_format)
    # RELATIVE: =Totals!B14 (needs absolute: =Totals!\$B\$14)
    sheet_toc.write_formula(row, 1, '=Totals!B%d' % sheet_refs['total_annual_row'], currency_format)
    row += 1
    
    sheet_toc.write(row, 0, 'Report Generated', text_format)
    sheet_toc.write(row, 1, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), text_format)
    row += 2
    
    sheet_toc.write(row, 0, 'Section', header_format)
    sheet_toc.write(row, 1, 'Description', header_format)
    row += 1
    
    toc_items = [
        ('Scaling_Factors', 'Input Parameters User volumes data sizes request rates'),
        ('Pricing_Factors', 'Input Parameters Day rates infrastructure costs LLM pricing'),
        ('Scope', 'Configuration Cost types and phase inclusion'),
    ]
    
    for sheet_name, description in toc_items:
        sheet_toc.write_url(row, 0, f"internal:'{sheet_name}'!A1", link_format, sheet_name)
        sheet_toc.write(row, 1, description, text_format)
        row += 1
    
    row += 1
    
    # Phase capabilities
    for phase_name, phase_caps in [
        ('Phase 1 Capabilities Months 1 to 6', [c for c in session_state.capabilities if c.phase == Phase.PHASE_1]),
        ('Phase 2 Capabilities Months 7 to 12', [c for c in session_state.capabilities if c.phase == Phase.PHASE_2]),
        ('Phase 3 Capabilities Months 13 to 18', [c for c in session_state.capabilities if c.phase == Phase.PHASE_3])
    ]:
        sheet_toc.write(row, 0, phase_name, subheader_format)
        row += 1
        
        for cap in phase_caps:
            cap_sheet = cap_config[cap.id]['sheet_name']
            sheet_toc.write_url(row, 0, f"internal:'{cap_sheet}'!A1", link_format, f"Cap{cap.id} {cap.name}")
            sheet_toc.write(row, 1, cap.domain, text_format)
            row += 1
        row += 1
    
    # Summary reports
    sheet_toc.write(row, 0, 'Summary Reports', subheader_format)
    row += 1
    
    summary_items = [
        ('Phase1_Summary', 'Phase 1 cost breakdown'),
        ('Phase2_Summary', 'Phase 2 cost breakdown'),
        ('Phase3_Summary', 'Phase 3 cost breakdown'),
        ('Totals', 'Total program costs'),
    ]
    
    for sheet_name, description in summary_items:
        sheet_toc.write_url(row, 0, f"internal:'{sheet_name}'!A1", link_format, sheet_name)
        sheet_toc.write(row, 1, description, text_format)
        row += 1
    
    workbook.close()
    output.seek(0)
    return output