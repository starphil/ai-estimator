"""
GenAI Foundational Components - Streamlit Estimation Tool (v4.1)
========================================================================
Risk-based estimation with consistent OSS tooling.

Author: GenAI Architecture Team
Version: 4.1
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
from typing import Dict, List, Optional
import json
import os

from estimation_profile import (
    load_configuration, create_calculator, Phase, RiskLevel,
    Capability, get_blended_day_rate, CostInterval, EffortInterval
)

# Try imports
try:
    from ai_assistant import BedrockClient
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False

try:
    from excel_generator import generate_excel_export
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False

# Backwards compatibility
ImplementationOption = RiskLevel

# ============================================================================
# CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="GenAI Risk-Based Estimator",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# LOGO DISPLAY FUNCTIONS
# ============================================================================

def display_sidebar_logos():
    """Display two logos at the top of the sidebar using st.image()"""
    logo1_path = "sky_logo.png"
    logo2_path = "logo.png"
    
    # Use columns for side-by-side layout
    col1, col2 = st.sidebar.columns(2)
    
    # Display first logo
    if os.path.exists(logo1_path):
        with col1:
            st.image(logo1_path, use_column_width=True)  # Changed from use_container_width
    else:
        with col1:
            st.markdown("""
            <div style="
                height: 60px; 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                display: flex; 
                align-items: center; 
                justify-content: center; 
                border-radius: 8px;
                color: white;
                font-weight: bold;
            ">Sky</div>
            """, unsafe_allow_html=True)
    
    # Display second logo
    if os.path.exists(logo2_path):
        with col2:
            st.image(logo2_path, use_column_width=True)  # Changed from use_container_width
    else:
        with col2:
            st.markdown("""
            <div style="
                height: 60px; 
                background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); 
                display: flex; 
                align-items: center; 
                justify-content: center; 
                border-radius: 8px;
                color: white;
                font-weight: bold;
            ">Logo</div>
            """, unsafe_allow_html=True)
    
    st.sidebar.markdown("---")
# ============================================================================
# RISK LEVEL DESCRIPTIONS
# ============================================================================

RISK_DESCRIPTIONS = {
    RiskLevel.LOW: {
        "emoji": "🟢",
        "color": "#28a745",
        "title": "Low Level of Risk",
        "multiplier": 1.0,
        "variance": "±10%",
        "summary": "Well-understood scope with proven patterns and minimal unknowns",
        "characteristics": [
            "Established technology stack",
            "Clear requirements",
            "Experienced team available",
            "Standard integration patterns",
            "Proven deployment model"
        ],
        "typical_scenarios": [
            "Replicated from existing implementation",
            "Well-documented requirements",
            "Stable third-party dependencies",
            "Internal expertise available"
        ],
        "assumptions": [
            "Requirements are stable and well-defined",
            "Team has prior experience with similar implementations",
            "Infrastructure and tooling are pre-approved",
            "Stakeholder alignment is established",
            "Testing environments are available"
        ]
    },
    RiskLevel.AVERAGE: {
        "emoji": "🟡",
        "color": "#ffc107",
        "title": "Average Level of Risk",
        "multiplier": 1.5,
        "variance": "±20%",
        "summary": "Typical enterprise implementation with some unknowns requiring additional effort",
        "characteristics": [
            "Some new technology adoption",
            "Requirements need refinement",
            "Team ramp-up required",
            "Custom integrations needed",
            "Standard but complex deployment"
        ],
        "typical_scenarios": [
            "New capability for organization",
            "Multiple stakeholder groups",
            "Some legacy system integration",
            "Moderate compliance requirements"
        ],
        "assumptions": [
            "Requirements may evolve during implementation",
            "Team will need some training/ramp-up time",
            "Integration complexity is manageable",
            "Stakeholder availability for decisions",
            "Standard change management processes apply"
        ]
    },
    RiskLevel.HIGH: {
        "emoji": "🔴",
        "color": "#dc3545",
        "title": "High Level of Risk",
        "multiplier": 2.0,
        "variance": "±35%",
        "summary": "Significant unknowns, new technology, or complex requirements requiring substantial additional effort",
        "characteristics": [
            "Cutting-edge or unproven technology",
            "Ambiguous requirements",
            "New team or skill gaps",
            "Complex multi-system integration",
            "Novel deployment challenges"
        ],
        "typical_scenarios": [
            "First-of-kind implementation",
            "Regulatory uncertainty",
            "Multiple external dependencies",
            "Significant organizational change",
            "Tight timeline constraints"
        ],
        "assumptions": [
            "Requirements will change significantly",
            "Discovery work needed to refine scope",
            "External dependencies may cause delays",
            "Additional resources may be required",
            "Contingency budget should be available",
            "Executive sponsorship for risk decisions"
        ],
        "risk_factors": [
            "Technology maturity concerns",
            "Integration complexity with legacy systems",
            "Data quality and availability unknowns",
            "Regulatory/compliance uncertainty",
            "Resource availability and retention",
            "Vendor/third-party dependencies",
            "Organizational readiness",
            "Timeline pressure"
        ]
    }
}

# ============================================================================
# AGENT ESTIMATOR DATA
# ============================================================================

AGENT_ESTIMATOR_DATA = {
    "estimation_factors": [
        {"factor": "Data Type - Structured (Relational DB)", "v_simple": "0.5", "simple": "1", "medium": "1.5", "complex": "2"},
        {"factor": "Data Type - Unstructured (Text, Image, Videos, Web Scrapping etc)", "v_simple": "1", "simple": "1.5", "medium": "2.5", "complex": "3"},
        {"factor": "Infrastructure set up- (Platform/ Env set up, Cloud service, Cognitive services, Databases) approvals and configuration", "v_simple": "8", "simple": "", "medium": "", "complex": ""},
        {"factor": "LLM Approval & Provisioning - Existing", "v_simple": "2", "simple": "", "medium": "", "complex": ""},
        {"factor": "Total Effort for Set up & Subscription Procurement", "v_simple": "", "simple": "", "medium": "", "complex": "", "is_total": True},
        {"factor": "Requirement Analysis", "v_simple": "3", "simple": "", "medium": "", "complex": ""},
        {"factor": "Architecture and High Level Design", "v_simple": "1", "simple": "2", "medium": "3", "complex": "5"},
        {"factor": "Agent development (Amethyst Studio)", "v_simple": "2", "simple": "5", "medium": "15", "complex": "30+"},
        {"factor": "Backend development (Custom Agent)", "v_simple": "5", "simple": "15", "medium": "30", "complex": "45"},
        {"factor": "User Interface development - Angular", "v_simple": "20", "simple": "25", "medium": "30", "complex": "35"},
        {"factor": "User Interface development - Power Apps", "v_simple": "12", "simple": "15", "medium": "20", "complex": "25"},
        {"factor": "Total Effort for Development", "v_simple": "", "simple": "", "medium": "", "complex": "", "is_total": True},
        {"factor": "Amethyst Integration with Amethyst Orchestration", "v_simple": "NA", "simple": "35", "medium": "45", "complex": "60+"},
        {"factor": "Amethyst Integration without Orchestration", "v_simple": "8", "simple": "", "medium": "", "complex": ""},
        {"factor": "Integration Testing", "v_simple": "2", "simple": "3", "medium": "4", "complex": "5"},
        {"factor": "Perf Testing", "v_simple": "3", "simple": "", "medium": "", "complex": ""},
        {"factor": "UAT", "v_simple": "3", "simple": "4", "medium": "5", "complex": "6"},
        {"factor": "Production Acceptance Process & Deployment", "v_simple": "3", "simple": "4", "medium": "5", "complex": "6"},
        {"factor": "Post Production Support", "v_simple": "5", "simple": "", "medium": "", "complex": ""},
    ],
    "process_dependencies": [
        "AIR ID Creation",
        "Solution Review Board (SRB)",
        "LLM Approval & Provisioning - New Vendors",
        "Data Owner Approvals",
        "Workbench for AI Compliance & Governance (AICG) - Responsible AI Assessment",
        "Global Legal Review (GLR)",
        "Application Security Assessment (ASA)"
    ]
}

# ============================================================================
# SESSION STATE MANAGER
# ============================================================================

class SessionManager:
    @staticmethod
    def get_available_configs() -> List[str]:
        json_files = [f for f in os.listdir('.') if f.endswith('.json')]
        if 'estimation_config.json' in json_files:
            json_files.remove('estimation_config.json')
            json_files.insert(0, 'estimation_config.json')
        return json_files if json_files else ['estimation_config.json']
   
    @staticmethod
    def load_config_file(config_path: str):
        try:
            roles, pricing, scaling, capabilities, loader = load_configuration(config_path)
            st.session_state.update({
                'roles': roles,
                'pricing': pricing,
                'scaling_factors': scaling,
                'capabilities': capabilities,
                'config_loader': loader,
                'blended_rate': get_blended_day_rate(roles),
                'config_loaded': True,
                'current_config_file': config_path
            })
            
            # Initialize all required session state
            if 'capability_included' not in st.session_state:
                st.session_state.capability_included = {}
            if 'capability_risk_levels' not in st.session_state:
                st.session_state.capability_risk_levels = {}
            if 'capability_options' not in st.session_state:
                st.session_state.capability_options = {}
            if 'phase_included' not in st.session_state:
                st.session_state.phase_included = {phase: True for phase in Phase}
            if 'cost_types_included' not in st.session_state:
                st.session_state.cost_types_included = {
                    'delivery': True,
                    'licensing': True,
                    'infrastructure': True,
                    'llm_api': True,
                    'support_maintenance': True
                }
            
            # Load metadata if exists
            if '_metadata' in loader.config:
                metadata = loader.config['_metadata']
                
                if 'selected_capabilities' in metadata:
                    for cap_meta in metadata['selected_capabilities']:
                        cap_id = cap_meta['id']
                        
                        if 'included' in cap_meta:
                            st.session_state.capability_included[cap_id] = cap_meta['included']
                        
                        if 'risk_level' in cap_meta:
                            try:
                                risk_value = cap_meta['risk_level']
                                if 'Low' in risk_value:
                                    st.session_state.capability_risk_levels[cap_id] = RiskLevel.LOW
                                elif 'Average' in risk_value or 'Moderate' in risk_value:
                                    st.session_state.capability_risk_levels[cap_id] = RiskLevel.AVERAGE
                                elif 'High' in risk_value:
                                    st.session_state.capability_risk_levels[cap_id] = RiskLevel.HIGH
                            except:
                                st.session_state.capability_risk_levels[cap_id] = RiskLevel.AVERAGE
            
            # Initialize defaults for all capabilities
            for cap in capabilities:
                if cap.id not in st.session_state.capability_included:
                    st.session_state.capability_included[cap.id] = True
                if cap.id not in st.session_state.capability_risk_levels:
                    st.session_state.capability_risk_levels[cap.id] = RiskLevel.AVERAGE
                # Keep capability_options in sync with risk_levels for backwards compatibility
                st.session_state.capability_options[cap.id] = st.session_state.capability_risk_levels[cap.id]
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def initialize():
        defaults = {
            'current_tab': 0,
            'config_loaded': False,
            'current_config_file': 'estimation_config.json',
            'bedrock_connected': False,
            'show_ai_panel': False,
            'capability_included': {},
            'capability_risk_levels': {},
            'capability_options': {},
            'phase_included': {phase: True for phase in Phase},
            'cost_types_included': {
                'delivery': True,
                'licensing': True,
                'infrastructure': True,
                'llm_api': True,
                'support_maintenance': True
            },
            'global_risk_level': RiskLevel.AVERAGE
        }
        
        if AI_AVAILABLE:
            defaults['bedrock_client'] = BedrockClient()
        
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
        
        if not st.session_state.config_loaded:
            success, error = SessionManager.load_config_file(st.session_state.current_config_file)
            if not success:
                st.error(f"⚠️ Configuration error: {error}")
                st.stop()

# ============================================================================
# CALCULATION ENGINE
# ============================================================================

class CostEngine:
    """Cost calculation engine with risk-based adjustments"""
    
    VARIANCE = {
        RiskLevel.LOW: 0.10,
        RiskLevel.AVERAGE: 0.20,
        RiskLevel.HIGH: 0.35
    }
    
    def __init__(self):
        self.roles = st.session_state.roles
        self.pricing = st.session_state.pricing
        self.scaling = st.session_state.scaling_factors
        self.blended_rate = st.session_state.blended_rate
    
    def get_risk_multiplier(self, risk_level: RiskLevel) -> float:
        return self.pricing.risk_multipliers.get(risk_level.value, 1.0)
    
    def get_maintenance_multiplier(self, risk_level: RiskLevel) -> float:
        multipliers = {
            RiskLevel.LOW: 1.0,
            RiskLevel.AVERAGE: 1.25,
            RiskLevel.HIGH: 1.5
        }
        return multipliers.get(risk_level, 1.0)
    
    def get_variance(self, risk_level: RiskLevel) -> float:
        return self.VARIANCE.get(risk_level, 0.20)
    
    def calc_capability(self, cap: Capability, risk_level: RiskLevel) -> Dict:
        impl = cap.get_option(risk_level)
        risk_multiplier = self.get_risk_multiplier(risk_level)
        maintenance_multiplier = self.get_maintenance_multiplier(risk_level)
        variance = self.get_variance(risk_level)
        
        base_scaled_effort = impl.calculate_effort(self.scaling, 1)
        scaled_effort_days = int(base_scaled_effort * risk_multiplier)
        
        base_delivery_cost = sum(
            days * self.roles[role_name].day_rate_gbp
            for role_name, days in impl.roles.items()
            if role_name in self.roles
        )
        delivery_cost = base_delivery_cost * risk_multiplier
        
        annual_license = impl.annual_license_gbp
        annual_infra = impl.calculate_infra(self.scaling, self.pricing, 1) * 12
        
        return {
            'base_delivery_cost': base_delivery_cost,
            'total_delivery_cost': delivery_cost,
            'total_effort_days': scaled_effort_days,
            'base_effort_days': impl.base_effort_days,
            'scaled_effort_days': scaled_effort_days,
            'annual_license': annual_license,
            'annual_infrastructure': annual_infra,
            'risk_multiplier': risk_multiplier,
            'maintenance_multiplier': maintenance_multiplier,
            'variance': variance,
            'risk_level': risk_level
        }
    
    def calc_phase(self, phase: Phase) -> Dict:
        phase_caps = [
            cap for cap in st.session_state.capabilities
            if cap.phase == phase and st.session_state.capability_included.get(cap.id, True)
        ]
        
        totals = {'delivery': 0, 'license': 0, 'infrastructure': 0, 'effort_days': 0}
        
        for cap in phase_caps:
            risk_level = st.session_state.capability_risk_levels.get(cap.id, RiskLevel.AVERAGE)
            costs = self.calc_capability(cap, risk_level)
            totals['delivery'] += costs['total_delivery_cost']
            totals['license'] += costs['annual_license']
            totals['infrastructure'] += costs['annual_infrastructure']
            totals['effort_days'] += costs['total_effort_days']
        
        phase_overhead_days = self.pricing.phase_overheads.get(phase.value, 20)
        phase_overhead_cost = phase_overhead_days * self.blended_rate
        total_delivery = totals['delivery'] + phase_overhead_cost
        
        avg_maint_mult = 1.0
        if phase_caps:
            maint_mults = [self.get_maintenance_multiplier(
                st.session_state.capability_risk_levels.get(c.id, RiskLevel.AVERAGE)) 
                for c in phase_caps]
            avg_maint_mult = sum(maint_mults) / len(maint_mults)
        
        support_maintenance = total_delivery * self.pricing.support_maintenance_pct * avg_maint_mult
        
        return {
            **totals,
            'phase_overhead_days': phase_overhead_days,
            'phase_overhead_cost': phase_overhead_cost,
            'total_phase_delivery': total_delivery,
            'total_phase_effort_days': totals['effort_days'] + phase_overhead_days,
            'support_maintenance_annual': support_maintenance,
            'maintenance_multiplier': avg_maint_mult,
            'num_capabilities': len(phase_caps)
        }
    
    def calc_llm(self) -> Dict:
        requests = self.scaling.get('requests_per_month', 1)
        prompt_tokens = self.scaling.get('avg_prompt_tokens', 1)
        completion_tokens = self.scaling.get('avg_completion_tokens', 1)
        agent_workflows = self.scaling.get('agent_workflows_per_month', 1)
        docs_ingested = self.scaling.get('documents_per_day', 1)
        
        chunks_per_month = docs_ingested * 5 * 30
        embedding_tokens_m = (chunks_per_month * 512) / 1_000_000
        embedding_monthly = embedding_tokens_m * 0.025
        
        input_tokens_m = (requests * prompt_tokens) / 1_000_000
        output_tokens_m = (requests * completion_tokens) / 1_000_000
        generation_monthly = (
            input_tokens_m * self.pricing.llm_input_default +
            output_tokens_m * self.pricing.llm_output_default
        )
        
        agent_monthly = 0
        if agent_workflows > 0:
            agent_tokens_m = (agent_workflows * 8 * (prompt_tokens + completion_tokens)) / 1_000_000
            avg_cost = (self.pricing.llm_input_default + self.pricing.llm_output_default) / 2
            agent_monthly = agent_tokens_m * avg_cost
        
        reranking_tokens_m = (requests * 0.30 * 200 * 10) / 1_000_000
        reranking_monthly = reranking_tokens_m * self.pricing.llm_input_default
        
        total_monthly = embedding_monthly + generation_monthly + agent_monthly + reranking_monthly
        
        return {
            'embedding_monthly': embedding_monthly,
            'generation_monthly': generation_monthly,
            'agent_monthly': agent_monthly,
            'reranking_monthly': reranking_monthly,
            'total_monthly': total_monthly,
            'annual': total_monthly * 12,
            'annual_cost': total_monthly * 12
        }
    
    def calc_storage(self) -> Dict:
        corpus_gb = self.scaling.get('document_corpus_gb', 1)
        raw_storage_gb = corpus_gb * 1.5
        raw_storage_monthly = raw_storage_gb * self.pricing.storage_gb_month
        vector_storage_gb = corpus_gb * 4
        vector_db_monthly = vector_storage_gb * self.pricing.vector_db_gb_month
        total_storage_monthly = raw_storage_monthly + vector_db_monthly
        
        return {
            'raw_storage_gb': raw_storage_gb,
            'raw_storage_monthly': raw_storage_monthly,
            'vector_storage_gb': vector_storage_gb,
            'vector_db_monthly': vector_db_monthly,
            'total_storage_monthly': total_storage_monthly,
            'total_storage_annual': total_storage_monthly * 12
        }
    
    def calc_compute(self) -> Dict:
        requests = self.scaling.get('requests_per_month', 1)
        active_users = self.scaling.get('active_users', 1)
        baseline_vcpus = (requests / 1_000_000) * 10
        user_vcpus = (active_users / 1000) * 2
        total_vcpus = baseline_vcpus + user_vcpus
        compute_monthly = total_vcpus * 730 * self.pricing.compute_vcpu_hour
        
        return {
            'vcpus_needed': total_vcpus,
            'compute_monthly': compute_monthly,
            'compute_annual': compute_monthly * 12
        }
    
    def calc_total(self) -> Dict:
        phase_costs = {
            phase: self.calc_phase(phase) if st.session_state.phase_included.get(phase, True)
            else self._zero_phase_costs()
            for phase in Phase
        }
        
        llm = self.calc_llm()
        storage = self.calc_storage()
        compute = self.calc_compute()
        
        total_delivery = sum(p['total_phase_delivery'] for p in phase_costs.values())
        total_effort = sum(p['total_phase_effort_days'] for p in phase_costs.values())
        annual_license = sum(p['license'] for p in phase_costs.values())
        annual_infra = sum(p['infrastructure'] for p in phase_costs.values())
        annual_support = sum(p['support_maintenance_annual'] for p in phase_costs.values())
        
        annual_storage = storage['total_storage_annual']
        annual_compute = compute['compute_annual']
        
        filters = st.session_state.cost_types_included
        if not filters.get('delivery', True): 
            total_delivery = 0
        if not filters.get('licensing', True): 
            annual_license = 0
        if not filters.get('infrastructure', True):
            annual_infra = annual_storage = annual_compute = 0
        if not filters.get('llm_api', True): 
            llm['annual'] = 0
        if not filters.get('support_maintenance', True): 
            annual_support = 0
        
        total_annual_infra = annual_infra + annual_storage + annual_compute
        annual_run = annual_license + total_annual_infra + llm['annual'] + annual_support
        total_cost = total_delivery + annual_run
        
        return {
            'phase_costs': phase_costs,
            'llm_costs': llm,
            'storage_costs': storage,
            'compute_costs': compute,
            'total_delivery': total_delivery,
            'total_effort_days': total_effort,
            'annual_license': annual_license,
            'annual_infrastructure': annual_infra,
            'annual_storage': annual_storage,
            'annual_compute': annual_compute,
            'total_annual_infrastructure': total_annual_infra,
            'annual_support': annual_support,
            'annual_llm': llm['annual'],
            'annual_run_cost': annual_run,
            'total_cost': total_cost,
            'included_capabilities': [
                c for c in st.session_state.capabilities
                if st.session_state.capability_included.get(c.id, True)
            ]
        }
    
    @staticmethod
    def _zero_phase_costs() -> Dict:
        return {
            'delivery': 0, 'license': 0, 'infrastructure': 0, 'effort_days': 0,
            'phase_overhead_days': 0, 'phase_overhead_cost': 0,
            'total_phase_delivery': 0,
            'total_phase_effort_days': 0,
            'support_maintenance_annual': 0,
            'maintenance_multiplier': 1.0,
            'num_capabilities': 0
        }

# ============================================================================
# FIXED STATS BAR
# ============================================================================

def add_fixed_quick_stats():
    st.markdown("""
        <style>
        .fixed-stats-banner {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 20px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            z-index: 9999;
            display: flex;
            justify-content: space-around;
            align-items: center;
        }
        .stat-box { text-align: center; padding: 5px 15px; border-right: 1px solid rgba(255, 255, 255, 0.3); }
        .stat-box:last-child { border-right: none; }
        .stat-label { font-size: 11px; opacity: 0.9; text-transform: uppercase; }
        .stat-value { font-size: 20px; font-weight: 700; }
        .stat-range { font-size: 11px; opacity: 0.8; }
        .main .block-container { padding-top: 110px !important; }
        header[data-testid="stHeader"] { display: none; }
        </style>
    """, unsafe_allow_html=True)
    
    try:
        engine = CostEngine()
        totals = engine.calc_total()
        
        risk_counts = {r: 0 for r in RiskLevel}
        for cap in st.session_state.capabilities:
            if st.session_state.capability_included.get(cap.id, True):
                risk = st.session_state.capability_risk_levels.get(cap.id, RiskLevel.AVERAGE)
                risk_counts[risk] += 1
        
        dominant_risk = max(risk_counts, key=risk_counts.get)
        risk_info = RISK_DESCRIPTIONS[dominant_risk]
        
        stats_html = f"""
        <div class="fixed-stats-banner">
            <div class="stat-box">
                <div class="stat-label">Total Program</div>
                <div class="stat-value">£{totals['total_cost']:,.0f}</div>
            </div>
            <div class="stat-box">
                <div class="stat-label">Delivery</div>
                <div class="stat-value">£{totals['total_delivery']:,.0f}</div>
            </div>
            <div class="stat-box">
                <div class="stat-label">Annual Run</div>
                <div class="stat-value">£{totals['annual_run_cost']:,.0f}</div>
            </div>
            <div class="stat-box">
                <div class="stat-label">Effort (Days)</div>
                <div class="stat-value">{totals['total_effort_days']:,.0f}</div>
            </div>
            <div class="stat-box">
                <div class="stat-label">Risk Profile</div>
                <div class="stat-value">{risk_info['emoji']} {dominant_risk.value.split()[0]}</div>
            </div>
        </div>
        """
        st.markdown(stats_html, unsafe_allow_html=True)
    except:
        pass

# ============================================================================
# UI COMPONENTS
# ============================================================================

class UIComponents:
    @staticmethod
    def metric_card(label: str, value: str, subtitle: str = ""):
        if subtitle:
            st.metric(label, value, help=subtitle)
        else:
            st.metric(label, value)
    
    @staticmethod
    def cost_table(data: List[Dict], title: str = ""):
        if title:
            st.markdown(f"**{title}**")
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True, hide_index=True)
    
    @staticmethod
    def donut_chart(labels: List[str], values: List[float], title: str):
        fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=0.3)])
        fig.update_layout(title=title, height=400)
        st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# TAB RENDERERS
# ============================================================================

class TabRenderer:
    def __init__(self):
        self.engine = CostEngine()
        self.ui = UIComponents()
    
    def render_overview(self):
        st.title("🎯 GenAI Risk-Based Estimator")
        st.markdown("---")
        
        st.markdown("### 📊 Risk Level Framework")
        st.info("""
        **How Risk Levels Work:**
        - Risk levels reflect the **uncertainty and complexity** of implementation
        - Higher risk = more effort required for proper delivery and ongoing maintenance
        """)
        
        cols = st.columns(3)
        for idx, (risk, info) in enumerate(RISK_DESCRIPTIONS.items()):
            with cols[idx]:
                st.markdown(f"""
                <div style='border: 2px solid {info["color"]}; border-radius: 10px; padding: 15px; min-height: 350px;'>
                    <h3>{info['emoji']} {info['title']}</h3>
                    <p><strong>Effort Multiplier:</strong> {info['multiplier']}x</p>
                    <p><em>{info['summary']}</em></p>
                    <hr>
                    <p><strong>Typical Scenarios:</strong></p>
                    <ul>
                        {''.join(f'<li>{s}</li>' for s in info['typical_scenarios'][:3])}
                    </ul>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        st.markdown("### 📈 How Multipliers Affect Estimates")
        
        mult_data = [
            {
                'Risk Level': f"{RISK_DESCRIPTIONS[r]['emoji']} {r.value}",
                'Effort Multiplier': f"{RISK_DESCRIPTIONS[r]['multiplier']}x",
                'Maintenance Multiplier': f"{1.0 if r == RiskLevel.LOW else (1.25 if r == RiskLevel.AVERAGE else 1.5)}x",
                'Example: 100 base days': f"{int(100 * RISK_DESCRIPTIONS[r]['multiplier'])} days"
            }
            for r in RiskLevel
        ]
        self.ui.cost_table(mult_data)
        
        st.markdown("---")
        
        st.markdown("### ⚙️ Configuration")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            available_configs = SessionManager.get_available_configs()
            current_config = st.session_state.get('current_config_file', 'estimation_config.json')
            if current_config not in available_configs:
                available_configs.insert(0, current_config)
            
            selected_config = st.selectbox(
                "📁 Select Profile",
                options=available_configs,
                index=available_configs.index(current_config) if current_config in available_configs else 0
            )
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔄 Load", type="primary", use_container_width=True):
                if selected_config != st.session_state.current_config_file:
                    success, error = SessionManager.load_config_file(selected_config)
                    if success:
                        st.success(f"✅ Loaded: {selected_config}")
                        st.rerun()
                    else:
                        st.error(f"❌ Error: {error}")
        
        st.markdown("---")
        
        totals = self.engine.calc_total()
        
        st.markdown("### 💰 Program Summary")
        
        cols = st.columns(4)
        with cols[0]:
            self.ui.metric_card("Total Delivery", f"£{totals['total_delivery']:,.0f}")
        with cols[1]:
            self.ui.metric_card("Annual Run", f"£{totals['annual_run_cost']:,.0f}")
        with cols[2]:
            self.ui.metric_card("Total Program", f"£{totals['total_cost']:,.0f}")
        with cols[3]:
            self.ui.metric_card("Effort (Days)", f"{totals['total_effort_days']:,.0f}")
    
    def render_scope(self):
        st.title("📋 Scope & Risk Configuration")
        
        st.markdown("---")
        
        st.subheader("🎯 Global Risk Level")
        st.markdown("Apply a risk level to all capabilities:")
        
        cols = st.columns(3)
        for idx, risk in enumerate(RiskLevel):
            info = RISK_DESCRIPTIONS[risk]
            with cols[idx]:
                if st.button(
                    f"{info['emoji']} Apply {risk.value.split()[0]} to All",
                    key=f"global_risk_{risk.value}",
                    use_container_width=True
                ):
                    for cap in st.session_state.capabilities:
                        st.session_state.capability_risk_levels[cap.id] = risk
                        st.session_state.capability_options[cap.id] = risk
                    st.success(f"✅ Applied {risk.value} to all capabilities")
                    st.rerun()
        
        st.markdown("---")
        
        st.subheader("💰 Cost Categories")
        cost_types = {
            'delivery': '💼 Delivery Effort',
            'licensing': '📜 Licensing',
            'infrastructure': '☁️ Infrastructure',
            'llm_api': '🧠 LLM API',
            'support_maintenance': '🔧 Support & Maintenance'
        }
        
        col1, col2 = st.columns(2)
        for idx, (key, label) in enumerate(cost_types.items()):
            col = col1 if idx < 3 else col2
            with col:
                current_value = st.session_state.cost_types_included.get(key, True)
                st.session_state.cost_types_included[key] = st.checkbox(
                    label, 
                    value=current_value,
                    key=f"cost_type_{key}"
                )
        
        st.markdown("---")
        
        st.subheader("📅 Phase Inclusion")
        cols = st.columns(3)
        for col, phase in zip(cols, Phase):
            with col:
                current_value = st.session_state.phase_included.get(phase, True)
                st.session_state.phase_included[phase] = st.checkbox(
                    phase.value, 
                    value=current_value,
                    key=f"phase_{phase.value}"
                )
        
        st.markdown("---")
        
        st.subheader("🔧 Capability Risk Assignment")
        
        for phase in Phase:
            phase_caps = [c for c in st.session_state.capabilities if c.phase == phase]
            
            if phase_caps:
                st.markdown(f"**{phase.value}**")
                
                for cap in phase_caps:
                    col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                    
                    with col1:
                        st.markdown(f"**{cap.id}. {cap.name}**")
                        st.caption(f"🛠️ {cap.standard_tooling[:40]}...")
                    
                    with col2:
                        current_risk = st.session_state.capability_risk_levels.get(cap.id, RiskLevel.AVERAGE)
                        new_risk = st.selectbox(
                            "Risk Level",
                            options=list(RiskLevel),
                            index=list(RiskLevel).index(current_risk),
                            format_func=lambda x: f"{RISK_DESCRIPTIONS[x]['emoji']} {x.value.split()[0]}",
                            key=f"risk_select_{cap.id}",
                            label_visibility="collapsed"
                        )
                        st.session_state.capability_risk_levels[cap.id] = new_risk
                        st.session_state.capability_options[cap.id] = new_risk
                    
                    with col3:
                        current_phase_idx = list(Phase).index(cap.phase)
                        new_phase = st.selectbox(
                            "Phase",
                            options=list(Phase),
                            index=current_phase_idx,
                            format_func=lambda x: x.value,
                            key=f"phase_select_{cap.id}",
                            label_visibility="collapsed"
                        )
                        if new_phase != cap.phase:
                            cap.phase = new_phase
                    
                    with col4:
                        current_included = st.session_state.capability_included.get(cap.id, True)
                        st.session_state.capability_included[cap.id] = st.checkbox(
                            "Include",
                            value=current_included,
                            key=f"include_{cap.id}",
                            label_visibility="collapsed"
                        )
                
                st.markdown("---")
    
    def render_agent_estimator(self):
        """Render the Gen AI Agent Estimator Table tab"""
        st.title("📋 Gen AI Agent Estimator Table (V1.0)")
        st.markdown("### Copy-Paste Ready for Excel")
        st.markdown("---")
        
        st.markdown("#### Estimation Factors (Mandays)")
        
        df_data = []
        for item in AGENT_ESTIMATOR_DATA["estimation_factors"]:
            row = {
                "Estimation Factors": item["factor"],
                "V Simple": item.get("v_simple", ""),
                "Simple": item.get("simple", ""),
                "Medium": item.get("medium", ""),
                "Complex": item.get("complex", "")
            }
            df_data.append(row)
        
        df = pd.DataFrame(df_data)
        
        def highlight_totals(row):
            factor = row["Estimation Factors"]
            if "Total" in factor:
                return ['background-color: #e6f3ff; font-weight: bold'] * len(row)
            return [''] * len(row)
        
        styled_df = df.style.apply(highlight_totals, axis=1)
        
        st.dataframe(
            styled_df,
            use_container_width=True,
            hide_index=True,
            height=700
        )
        
        st.markdown("---")
        
        st.markdown("#### ⚠️ Process Dependencies")
        st.warning("The above estimate is indicative for active Gen AI development. Below process dependencies may need to be accounted depending on Data in scope:")
        
        for dep in AGENT_ESTIMATOR_DATA["process_dependencies"]:
            st.markdown(f"- {dep}")
        
        st.markdown("---")
        
        st.markdown("#### 📥 Export Options")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            csv_data = df.to_csv(index=False, sep=',')
            st.download_button(
                label="📥 Download CSV",
                data=csv_data,
                file_name=f"GenAI_Agent_Estimator_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True,
                type="primary"
            )
        
        with col2:
            tsv_data = df.to_csv(index=False, sep='\t')
            st.download_button(
                label="📥 Download TSV (Excel Paste)",
                data=tsv_data,
                file_name=f"GenAI_Agent_Estimator_{datetime.now().strftime('%Y%m%d')}.tsv",
                mime="text/tab-separated-values",
                use_container_width=True
            )
        
        with col3:
            json_data = json.dumps(AGENT_ESTIMATOR_DATA, indent=2)
            st.download_button(
                label="📥 Download JSON",
                data=json_data,
                file_name=f"GenAI_Agent_Estimator_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json",
                use_container_width=True
            )
        
        st.markdown("---")
        
        st.markdown("#### 📋 Tab-Separated Text (Copy & Paste to Excel)")
        
        header = "Estimation Factors\tV Simple\tSimple\tMedium\tComplex"
        rows = [header]
        for item in AGENT_ESTIMATOR_DATA["estimation_factors"]:
            row = f"{item['factor']}\t{item.get('v_simple', '')}\t{item.get('simple', '')}\t{item.get('medium', '')}\t{item.get('complex', '')}"
            rows.append(row)
        
        tsv_text = "\n".join(rows)
        
        st.text_area(
            "Copy this text and paste directly into Excel:",
            value=tsv_text,
            height=400,
            key="tsv_copy_area"
        )
        
        st.info("💡 **Tip:** Select all text in the box above (Ctrl+A), copy (Ctrl+C), then paste into Excel (Ctrl+V)")
        
        st.markdown("---")
        
        st.markdown("#### 📖 Complexity Guidelines")
        
        complexity_guide = {
            "V Simple": "Bot using prebuilt actions, simple prompts, no orchestration",
            "Simple": "Straightforward FAQ agent with predefined KB + orchestration",
            "Medium": "Broader KB, multiple scenarios, KB orchestration only",
            "Complex": "New UI, 3rd party integrations, complex workflows, functional orchestration"
        }
        
        for level, desc in complexity_guide.items():
            st.markdown(f"**{level}:** {desc}")
    
    def render_scaling(self):
        st.title("📊 Scaling Factors")
        
        scaling = st.session_state.scaling_factors
        
        param_groups = [
            ("User & Request Volumes", [
                ("Active Users", 'active_users', 1000),
                ("Requests/Month", 'requests_per_month', 100000)
            ]),
            ("Data Volumes", [
                ("Document Corpus (GB)", 'document_corpus_gb', 100),
                ("Documents/Day", 'documents_per_day', 1000)
            ]),
            ("Token Usage", [
                ("Avg Prompt Tokens", 'avg_prompt_tokens', 100),
                ("Avg Completion Tokens", 'avg_completion_tokens', 50)
            ]),
            ("Agent Workflows", [
                ("Workflows/Month", 'agent_workflows_per_month', 10000)
            ])
        ]
        
        for group_title, params in param_groups:
            st.subheader(group_title)
            for label, attr, step in params:
                values = getattr(scaling, attr)
                values[0] = st.number_input(label, value=values[0], min_value=0, step=step, key=f"{attr}_y1")
            st.divider()
        
        if st.button("💾 Save", type="primary"):
            st.success("✅ Saved!")
            st.rerun()
    
    def render_pricing(self):
        st.title("💰 Pricing Factors")
        
        st.subheader("👔 Role Day Rates")
        role_data = [
            {'Role': name, 'Day Rate': f"£{role.day_rate_gbp:,.0f}"}
            for name, role in st.session_state.roles.items()
        ]
        self.ui.cost_table(role_data)
        
        st.info(f"💡 Blended rate: £{st.session_state.blended_rate:,.0f}/day")
        
        st.divider()
        
        st.subheader("🎯 Risk Level Multipliers")
        
        pricing = st.session_state.pricing
        
        for risk in RiskLevel:
            info = RISK_DESCRIPTIONS[risk]
            st.markdown(f"**{info['emoji']} {risk.value}**")
            
            col1, col2 = st.columns(2)
            with col1:
                current_mult = pricing.risk_multipliers.get(risk.value, info['multiplier'])
                new_mult = st.number_input(
                    "Effort Multiplier",
                    value=float(current_mult),
                    min_value=0.5,
                    max_value=5.0,
                    step=0.1,
                    key=f"risk_mult_{risk.value}"
                )
                pricing.risk_multipliers[risk.value] = new_mult
            
            with col2:
                maint_mult = 1.0 if risk == RiskLevel.LOW else (1.25 if risk == RiskLevel.AVERAGE else 1.5)
                st.text_input("Maintenance Mult", value=f"{maint_mult}x", disabled=True, key=f"maint_{risk.value}")
        
        st.divider()
        
        st.subheader("☁️ Infrastructure Costs")
        col1, col2 = st.columns(2)
        with col1:
            pricing.compute_vcpu_hour = st.number_input("Compute (vCPU-hour)", value=float(pricing.compute_vcpu_hour), step=0.01, format="%.3f")
            pricing.storage_gb_month = st.number_input("Storage (GB/month)", value=float(pricing.storage_gb_month), step=0.01, format="%.3f")
        with col2:
            pricing.vector_db_gb_month = st.number_input("Vector DB (GB/month)", value=float(pricing.vector_db_gb_month), step=0.01)
        
        st.divider()
        
        st.subheader("🧠 LLM API Costs (per 1M tokens)")
        col1, col2 = st.columns(2)
        with col1:
            pricing.llm_input_default = st.number_input("Input", value=float(pricing.llm_input_default), step=0.1)
        with col2:
            pricing.llm_output_default = st.number_input("Output", value=float(pricing.llm_output_default), step=0.1)
        
        if st.button("💾 Save", type="primary"):
            st.success("✅ Saved!")
            st.rerun()
    
    def render_capability(self, cap: Capability):
        col1, col2 = st.columns([4, 1])
        with col1:
            st.title(f"#{cap.id}: {cap.name}")
        with col2:
            current_included = st.session_state.capability_included.get(cap.id, True)
            st.session_state.capability_included[cap.id] = st.checkbox(
                "Include", 
                value=current_included,
                key=f"cap_include_{cap.id}"
            )
        
        current_risk = st.session_state.capability_risk_levels.get(cap.id, RiskLevel.AVERAGE)
        info = RISK_DESCRIPTIONS[current_risk]
        
        cols = st.columns(4)
        with cols[0]: st.info(f"**Phase**: {cap.phase.value}")
        with cols[1]: st.info(f"**Domain**: {cap.domain}")
        with cols[2]: st.info(f"**Risk**: {info['emoji']} {current_risk.value.split()[0]}")
        with cols[3]: st.info(f"**Multiplier**: {info['multiplier']}x")
        
        st.markdown("### Description")
        st.markdown(cap.description)
        
        st.markdown("### 🛠️ Standard Tooling (All Risk Levels)")
        st.success(f"**{cap.standard_tooling}**")
        st.caption("The same OSS tools are used regardless of risk level - only implementation rigor differs.")
        
        st.markdown("### Key Features")
        for feature in cap.key_features:
            st.markdown(f"- {feature}")
        
        st.divider()
        
        st.markdown("### 🎯 Risk Level Comparison")
        
        cols = st.columns(3)
        current_selection = st.session_state.capability_risk_levels.get(cap.id, RiskLevel.AVERAGE)
        
        for col, risk in zip(cols, RiskLevel):
            with col:
                risk_info = RISK_DESCRIPTIONS[risk]
                impl = cap.get_option(risk)
                costs = self.engine.calc_capability(cap, risk)
                
                is_selected = (risk == current_selection)
                border_color = risk_info["color"] if is_selected else "#dee2e6"
                
                st.markdown(f"""
                <div style='border: 3px solid {border_color}; border-radius: 10px; padding: 15px;'>
                    <h3>{risk_info['emoji']} {risk.value}</h3>
                    <p><strong>Multiplier:</strong> {risk_info['multiplier']}x</p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(
                    f"{'✅ Selected' if is_selected else '⭕ Select'}",
                    key=f"select_{cap.id}_{risk.value}",
                    type="primary" if is_selected else "secondary",
                    use_container_width=True
                ):
                    st.session_state.capability_risk_levels[cap.id] = risk
                    st.session_state.capability_options[cap.id] = risk
                    st.rerun()
                
                st.metric("Delivery Cost", f"£{costs['total_delivery_cost']:,.0f}")
                st.metric("Effort Days", f"{costs['total_effort_days']:.0f}")
                st.metric("Annual Infra", f"£{costs['annual_infrastructure']:,.0f}")
                
                if impl.assumptions:
                    with st.expander("📋 Assumptions"):
                        for assumption in impl.assumptions[:5]:
                            st.markdown(f"- {assumption}")
                
                if risk == RiskLevel.HIGH and impl.risk_factors:
                    with st.expander("⚠️ Risk Factors"):
                        for rf in impl.risk_factors[:5]:
                            st.markdown(f"- {rf}")
        
        st.divider()
        
        if cap.global_assumptions:
            st.markdown("### 📋 Global Assumptions (All Risk Levels)")
            for assumption in cap.global_assumptions:
                st.markdown(f"- {assumption}")
            st.divider()
        
        st.markdown(f"### 📐 Detailed Estimation ({current_selection.value})")
        
        current_impl = cap.get_option(current_selection)
        current_costs = self.engine.calc_capability(cap, current_selection)
        
        with st.expander("🔍 View Calculation Details", expanded=False):
            st.markdown(f"""
            #### Base Configuration
            - **Base effort days**: {current_impl.base_effort_days} days
            - **Complexity**: {current_impl.complexity.value}
            - **Risk Multiplier**: {current_costs['risk_multiplier']:.1f}x
            - **Maintenance Multiplier**: {current_costs['maintenance_multiplier']:.2f}x
            
            #### Effort Calculation
            - **Base effort**: {current_impl.base_effort_days} days
            - **After risk adjustment**: {current_impl.base_effort_days} × {current_costs['risk_multiplier']:.1f} = {current_costs['scaled_effort_days']:.0f} days
            
            #### Cost Breakdown
            - **Delivery Cost**: £{current_costs['total_delivery_cost']:,.0f}
            - **Annual License**: £{current_costs['annual_license']:,.0f}
            - **Annual Infrastructure**: £{current_costs['annual_infrastructure']:,.0f}
            """)
            
            st.markdown("#### Role Allocation")
            role_data = []
            for role_name, days in current_impl.roles.items():
                if role_name in self.engine.roles:
                    rate = self.engine.roles[role_name].day_rate_gbp
                    adjusted_days = int(days * current_costs['risk_multiplier'])
                    role_data.append({
                        'Role': role_name,
                        'Base Days': days,
                        'Adjusted Days': adjusted_days,
                        'Day Rate': f"£{rate:,.0f}",
                        'Cost': f"£{adjusted_days * rate:,.0f}"
                    })
            
            if role_data:
                self.ui.cost_table(role_data)
    
    def render_phase_summary(self, phase: Phase):
        st.title(f"📦 {phase.value} Summary")
        
        if not st.session_state.phase_included.get(phase, True):
            st.warning(f"⚠️ {phase.value} excluded.")
            return
        
        costs = self.engine.calc_phase(phase)
        
        st.markdown("### Summary")
        cols = st.columns(4)
        with cols[0]:
            self.ui.metric_card("Capabilities", f"{costs['num_capabilities']}")
        with cols[1]:
            self.ui.metric_card("Effort (Days)", f"{costs['total_phase_effort_days']:.0f}")
        with cols[2]:
            self.ui.metric_card("Delivery", f"£{costs['total_phase_delivery']:,.0f}")
        with cols[3]:
            annual_run = costs['license'] + costs['infrastructure']
            st.metric("Annual Run (Fixed)", f"£{annual_run:,.0f}")
        
        st.divider()
        
        st.markdown("### Capabilities by Risk Level")
        
        phase_caps = [
            c for c in st.session_state.capabilities
            if c.phase == phase and st.session_state.capability_included.get(c.id, True)
        ]
        
        cap_data = []
        for cap in phase_caps:
            risk = st.session_state.capability_risk_levels.get(cap.id, RiskLevel.AVERAGE)
            risk_info = RISK_DESCRIPTIONS[risk]
            cap_costs = self.engine.calc_capability(cap, risk)
            cap_data.append({
                'ID': cap.id,
                'Name': cap.name,
                'Risk': f"{risk_info['emoji']} {risk.value.split()[0]}",
                'Effort': f"{cap_costs['total_effort_days']:.0f}",
                'Delivery': f"£{cap_costs['total_delivery_cost']:,.0f}",
                'Tooling': cap.standard_tooling[:25] + "..."
            })
        
        if cap_data:
            self.ui.cost_table(cap_data)
        else:
            st.warning("No capabilities included.")
        
        st.divider()
        
        st.markdown("### 📋 Phase Assumptions")
        phase_assumptions = [
            f"Phase overhead of {costs['phase_overhead_days']} days for coordination and governance",
            f"Average maintenance multiplier of {costs['maintenance_multiplier']:.2f}x applied to support costs",
            "Infrastructure costs are fixed estimates",
            "License costs are fixed annual amounts"
        ]
        for assumption in phase_assumptions:
            st.markdown(f"- {assumption}")
    
    def render_totals(self):
        st.title("💰 Total Program Costs")
        
        totals = self.engine.calc_total()
        
        st.markdown("### 🎯 Risk Profile Summary")
        
        risk_counts = {r: 0 for r in RiskLevel}
        for cap in totals['included_capabilities']:
            risk = st.session_state.capability_risk_levels.get(cap.id, RiskLevel.AVERAGE)
            risk_counts[risk] += 1
        
        cols = st.columns(3)
        for col, risk in zip(cols, RiskLevel):
            info = RISK_DESCRIPTIONS[risk]
            with col:
                st.metric(f"{info['emoji']} {risk.value.split()[0]} Risk", f"{risk_counts[risk]} capabilities")
        
        st.divider()
        
        st.markdown("### Executive Summary")
        
        cols = st.columns(4)
        with cols[0]:
            self.ui.metric_card("Total Delivery", f"£{totals['total_delivery']:,.0f}")
        with cols[1]:
            self.ui.metric_card("Total Effort", f"{totals['total_effort_days']:,.0f} days")
        with cols[2]:
            self.ui.metric_card("Annual Run", f"£{totals['annual_run_cost']:,.0f}")
        with cols[3]:
            self.ui.metric_card("Capabilities", f"{len(totals['included_capabilities'])}")
        
        st.divider()
        
        st.markdown("### Detailed Cost Breakdown")
        breakdown = [
            {'Category': '**ONE-TIME DELIVERY**', 'Cost (£)': ''},
            {'Category': 'Delivery Effort', 'Cost (£)': f"£{totals['total_delivery']:,.0f}"},
            {'Category': '', 'Cost (£)': ''},
            {'Category': '**ANNUAL RUN COSTS**', 'Cost (£)': ''},
            {'Category': 'Licensing', 'Cost (£)': f"£{totals['annual_license']:,.0f}"},
            {'Category': 'Infrastructure', 'Cost (£)': f"£{totals['total_annual_infrastructure']:,.0f}"},
            {'Category': 'LLM API', 'Cost (£)': f"£{totals['annual_llm']:,.0f}"},
            {'Category': 'Support & Maintenance', 'Cost (£)': f"£{totals['annual_support']:,.0f}"},
            {'Category': '', 'Cost (£)': ''},
            {'Category': '**TOTALS**', 'Cost (£)': ''},
            {'Category': 'Total Delivery', 'Cost (£)': f"£{totals['total_delivery']:,.0f}"},
            {'Category': 'Total Annual Run', 'Cost (£)': f"£{totals['annual_run_cost']:,.0f}"},
            {'Category': '**TOTAL PROGRAM**', 'Cost (£)': f"**£{totals['total_cost']:,.0f}**"},
        ]
        self.ui.cost_table(breakdown)
        
        st.divider()
        
        st.markdown("### 📋 Key Assumptions")
        
        assumptions = [
            "**Risk Multipliers**: Low=1.0x, Average=1.5x, High=2.0x applied to base effort",
            "**Maintenance Multipliers**: Low=1.0x, Average=1.25x, High=1.5x applied to support costs",
            "**Infrastructure costs** are fixed estimates based on scaling parameters",
            "**LLM API costs** are usage-based projections",
            "**Support & Maintenance** is 15% of delivery cost, adjusted by maintenance multiplier",
            "All risk levels use the **same OSS tooling stack**"
        ]
        
        for assumption in assumptions:
            st.markdown(f"- {assumption}")
        
        st.divider()
        
        self.ui.donut_chart(
            ['Delivery', 'Licensing', 'Infrastructure', 'LLM API', 'Support'],
            [totals['total_delivery'], totals['annual_license'], totals['total_annual_infrastructure'], 
             totals['annual_llm'], totals['annual_support']],
            'Total Program Cost Breakdown'
        )

# ============================================================================
# NAVIGATION
# ============================================================================

class Navigation:
    @staticmethod
    def render_sidebar():
        with st.sidebar:
            # Display logos at the top of sidebar using st.image()
            display_sidebar_logos()
            
            st.title("📑 Navigation")
            
            st.markdown("### Setup")
            # REORDERED: Scope is now second (index 1)
            nav_buttons = [
                ("0️⃣ Overview", 0),
                ("1️⃣ Scope & Risk", 1),      # Moved to second position
                ("2️⃣ Scaling", 2),
                ("3️⃣ Pricing", 3),
                ("📋 Agent Estimator", 4)
            ]
            
            for label, idx in nav_buttons:
                if st.button(label, use_container_width=True, 
                           type="primary" if st.session_state.current_tab == idx else "secondary",
                           key=f"nav_{idx}"):
                    st.session_state.current_tab = idx
                    st.rerun()
            
            st.divider()
            
            tab_offset = 5
            for phase in Phase:
                st.markdown(f"### {phase.value}")
                phase_caps = [c for c in st.session_state.capabilities if c.phase == phase]
                
                for cap in phase_caps:
                    tab_idx = tab_offset + cap.id - 1
                    is_included = st.session_state.capability_included.get(cap.id, True)
                    risk = st.session_state.capability_risk_levels.get(cap.id, RiskLevel.AVERAGE)
                    info = RISK_DESCRIPTIONS[risk]
                    icon = info['emoji'] if is_included else "❌"
                    
                    if st.button(f"{icon} {cap.id}. {cap.name[:12]}...", use_container_width=True,
                               type="primary" if st.session_state.current_tab == tab_idx else "secondary",
                               key=f"nav_cap_{cap.id}"):
                        st.session_state.current_tab = tab_idx
                        st.rerun()
                
                st.divider()
            
            st.markdown("### Summaries")
            summary_offset = tab_offset + len(st.session_state.capabilities)
            
            summary_tabs = [
                (f"📦 {phase.value}", summary_offset + i)
                for i, phase in enumerate(Phase)
            ]
            summary_tabs.append(("💰 Totals", summary_offset + 3))
            
            for label, idx in summary_tabs:
                if st.button(label, use_container_width=True,
                           type="primary" if st.session_state.current_tab == idx else "secondary",
                           key=f"nav_summary_{idx}"):
                    st.session_state.current_tab = idx
                    st.rerun()
            
            st.divider()
            Navigation._render_export()
    
    @staticmethod
    def _render_export():
        st.markdown("### 📥 Export")
        
        formats = ["CSV", "JSON"]
        if EXCEL_AVAILABLE:
            formats.insert(0, "Excel")
        
        format_choice = st.selectbox("Format", formats, label_visibility="collapsed")
        
        try:
            engine = CostEngine()
            totals = engine.calc_total()
            
            if format_choice == "Excel" and EXCEL_AVAILABLE:
                if st.button("📥 Download", use_container_width=True, type="primary"):
                    try:
                        excel_buffer = generate_excel_export(st.session_state, totals)
                        st.download_button(
                            "⬇️ Download Excel",
                            data=excel_buffer,
                            file_name=f"GenAI_Estimation_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            use_container_width=True
                        )
                    except Exception as e:
                        st.error(f"Export error: {str(e)}")
            
            elif format_choice == "CSV":
                summary_df = pd.DataFrame({
                    'Metric': ['Total Delivery', 'Annual Run', 'Total Program'],
                    'Value (£)': [totals['total_delivery'], totals['annual_run_cost'], totals['total_cost']]
                })
                st.download_button(
                    "📥 Download CSV",
                    data=summary_df.to_csv(index=False),
                    file_name=f"GenAI_Summary_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    use_container_width=True,
                    type="primary"
                )
            
            elif format_choice == "JSON":
                config = {
                    'timestamp': datetime.now().isoformat(),
                    'totals': {
                        'total_delivery': totals['total_delivery'],
                        'annual_run_cost': totals['annual_run_cost'],
                        'total_program_cost': totals['total_cost']
                    },
                    'capabilities': [
                        {
                            'id': cap.id,
                            'name': cap.name,
                            'risk_level': st.session_state.capability_risk_levels.get(cap.id, RiskLevel.AVERAGE).value,
                            'included': st.session_state.capability_included.get(cap.id, True)
                        }
                        for cap in st.session_state.capabilities
                    ]
                }
                st.download_button(
                    "📥 Download JSON",
                    data=json.dumps(config, indent=2),
                    file_name=f"GenAI_Export_{datetime.now().strftime('%Y%m%d')}.json",
                    mime="application/json",
                    use_container_width=True,
                    type="primary"
                )
        except Exception as e:
            st.error(f"Export error: {str(e)}")
    
    @staticmethod
    def render_nav_buttons():
        max_tab = 5 + len(st.session_state.capabilities) + 3
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            if st.session_state.current_tab > 0:
                if st.button("⬅️ Previous", use_container_width=True):
                    st.session_state.current_tab -= 1
                    st.rerun()
        
        with col2:
            st.markdown(f"<center>Tab {st.session_state.current_tab + 1} / {max_tab + 1}</center>", unsafe_allow_html=True)
        
        with col3:
            if st.session_state.current_tab < max_tab:
                if st.button("Next ➡️", use_container_width=True):
                    st.session_state.current_tab += 1
                    st.rerun()

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    SessionManager.initialize()
    add_fixed_quick_stats()
    
    Navigation.render_sidebar()
    
    renderer = TabRenderer()
    tab = st.session_state.current_tab
    
    num_caps = len(st.session_state.capabilities)
    cap_start = 5
    cap_end = cap_start + num_caps - 1
    summary_start = cap_end + 1
    
    # REORDERED tab rendering to match new navigation order
    if tab == 0:
        renderer.render_overview()
    elif tab == 1:
        renderer.render_scope()          # Now second
    elif tab == 2:
        renderer.render_scaling()        # Now third
    elif tab == 3:
        renderer.render_pricing()        # Now fourth
    elif tab == 4:
        renderer.render_agent_estimator()
    elif cap_start <= tab <= cap_end:
        cap_id = tab - cap_start + 1
        cap = next((c for c in st.session_state.capabilities if c.id == cap_id), None)
        if cap:
            renderer.render_capability(cap)
    elif tab == summary_start:
        renderer.render_phase_summary(Phase.PHASE_1)
    elif tab == summary_start + 1:
        renderer.render_phase_summary(Phase.PHASE_2)
    elif tab == summary_start + 2:
        renderer.render_phase_summary(Phase.PHASE_3)
    elif tab == summary_start + 3:
        renderer.render_totals()
    else:
        st.error("Invalid tab")
    
    st.divider()
    Navigation.render_nav_buttons()
    
    st.markdown("---")
    st.markdown("<center><small>GenAI Risk-Based Estimation Tool v4.1 | 2025</small></center>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()