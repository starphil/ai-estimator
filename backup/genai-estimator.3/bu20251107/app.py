"""
GenAI Foundational Components - Streamlit Estimation Tool (Refactored)
=====================================================================
JSON-driven, flexible estimation interface with dynamic configuration.

Author: GenAI Architecture Team
Version: 2.0
Last Updated: 2025
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import io

# Import estimation profile module
from estimation_profile import (
    load_configuration,
    create_calculator,
    get_all_capabilities,
    get_config_loader,
    get_blended_day_rate,
    Capability,
    ImplementationOption,
    Phase,
    Complexity,
    Role,
    ScalingFactors,
    PricingRules,
    ImplementationDetails
)

# Import Excel generator (you'll need to update this too)
# from excel_generator import generate_excel_export


def add_custom_css():
    """Add custom CSS for fixed Quick Stats panel"""
    st.markdown("""
        <style>
        /* Fixed Quick Stats Panel */
        .quick-stats-panel {
            position: fixed;
            top: 80px;
            right: 20px;
            width: 280px;
            background-color: white;
            border: 2px solid #4472C4;
            border-radius: 10px;
            padding: 15px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            z-index: 999;
            max-height: calc(100vh - 100px);
            overflow-y: auto;
        }
        
        .quick-stats-panel h3 {
            margin-top: 0;
            color: #4472C4;
            font-size: 18px;
            border-bottom: 2px solid #4472C4;
            padding-bottom: 8px;
            margin-bottom: 12px;
        }
        
        .stat-item {
            margin-bottom: 12px;
            padding: 8px;
            background-color: #f8f9fa;
            border-radius: 5px;
        }
        
        .stat-label {
            font-size: 11px;
            color: #666;
            text-transform: uppercase;
            font-weight: 600;
            margin-bottom: 4px;
        }
        
        .stat-value {
            font-size: 20px;
            font-weight: bold;
            color: #1f1f1f;
        }
        
        .stat-help {
            font-size: 10px;
            color: #888;
            margin-top: 2px;
        }
        
        /* Adjust main content to not overlap with panel */
        .main .block-container {
            padding-right: 320px;
        }
        
        /* Responsive: hide on small screens */
        @media (max-width: 1400px) {
            .quick-stats-panel {
                display: none;
            }
            .main .block-container {
                padding-right: 1rem;
            }
        }
        
        /* Dark theme support */
        @media (prefers-color-scheme: dark) {
            .quick-stats-panel {
                background-color: #262730;
                border-color: #4472C4;
            }
            .stat-item {
                background-color: #1e1e1e;
            }
            .stat-value {
                color: #fafafa;
            }
        }
        </style>
    """, unsafe_allow_html=True)


def render_quick_stats_panel():
    """Render fixed Quick Stats panel in HTML"""
    try:
        total_costs = calculate_total_costs()
        
        html = f"""
        <div class="quick-stats-panel">
            <h3>📊 Quick Stats</h3>
            
            <div class="stat-item">
                <div class="stat-label">Total Program Cost</div>
                <div class="stat-value">£{total_costs['total_cost']:,.0f}</div>
                <div class="stat-help">Delivery + Year 1 operations</div>
            </div>
            
            <div class="stat-item">
                <div class="stat-label">Delivery Cost</div>
                <div class="stat-value">£{total_costs['total_delivery']:,.0f}</div>
                <div class="stat-help">One-time development</div>
            </div>
            
            <div class="stat-item">
                <div class="stat-label">Annual Run Cost</div>
                <div class="stat-value">£{total_costs['annual_run_cost']:,.0f}</div>
                <div class="stat-help">Yearly operating costs</div>
            </div>
            
            <div class="stat-item">
                <div class="stat-label">Total Effort</div>
                <div class="stat-value">{total_costs['total_effort_days']:,.0f} days</div>
                <div class="stat-help">Person-days across phases</div>
            </div>
            
            <div class="stat-item">
                <div class="stat-label">Capabilities</div>
                <div class="stat-value">{len(total_costs['included_capabilities'])} / 17</div>
                <div class="stat-help">Included in estimate</div>
            </div>
        </div>
        """
        
        st.markdown(html, unsafe_allow_html=True)
    except Exception as e:
        st.markdown("""
        <div class="quick-stats-panel">
            <h3>📊 Quick Stats</h3>
            <div class="stat-item">
                <div class="stat-help">Calculating...</div>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="GenAI Foundational Components Estimator",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def initialize_session_state():
    """
    Initialize all session state variables.
    This ensures data persists across page interactions.
    """
    
    # Navigation state
    if 'current_tab' not in st.session_state:
        st.session_state.current_tab = 0
    
    # Load configuration from JSON
    if 'config_loader' not in st.session_state:
        try:
            roles, pricing, scaling, capabilities, loader = load_configuration()
            st.session_state.roles = roles
            st.session_state.pricing = pricing
            st.session_state.scaling_factors = scaling
            st.session_state.capabilities = capabilities
            st.session_state.config_loader = loader
            
            # Calculate blended rate once
            st.session_state.blended_rate = get_blended_day_rate(roles)
            
        except FileNotFoundError as e:
            st.error(f"⚠️ Configuration file not found: {e}")
            st.stop()
        except Exception as e:
            st.error(f"⚠️ Error loading configuration: {e}")
            st.stop()
    
    # Capability inclusion flags (all enabled by default)
    if 'capability_included' not in st.session_state:
        st.session_state.capability_included = {
            cap.id: True for cap in st.session_state.capabilities
        }
    
    # Selected implementation options (all balanced by default)
    if 'capability_options' not in st.session_state:
        st.session_state.capability_options = {
            cap.id: ImplementationOption.BALANCED for cap in st.session_state.capabilities
        }
    
    # Phase inclusion flags (all enabled by default)
    if 'phase_included' not in st.session_state:
        st.session_state.phase_included = {
            Phase.PHASE_1: True,
            Phase.PHASE_2: True,
            Phase.PHASE_3: True
        }
    
    # Cost type inclusion flags
    if 'cost_types_included' not in st.session_state:
        st.session_state.cost_types_included = {
            'delivery': True,
            'licensing': True,
            'infrastructure': True,
            'llm_api': True,
            'support_maintenance': True
        }

# After initialize_session_state() in main():


# ============================================================================
# NAVIGATION FUNCTIONS
# ============================================================================

def navigate_to_tab(tab_index: int):
    """Navigate to a specific tab by index"""
    st.session_state.current_tab = tab_index
    st.rerun()

def add_branding():
    """Add logo, organization branding, and contact information to sidebar"""

    
    with st.sidebar:
        # Logo
        col1, col2, col3 = st.columns([0.5, 4, 0.5])
        with col2:
            st.image("logo.png", use_column_width=True)
        
        # Organization name
        st.markdown("""
            <div style='text-align: center; padding: 10px 0 20px 0;'>
                <h2 style='
                    color: #2C3E50;
                    font-size: 20px;
                    font-weight: 600;
                    margin: 0 0 5px 0;
                    letter-spacing: 0.5px;
                '>Center for Advanced AI</h2>
                <p style='
                    color: #7F8C8D;
                    font-size: 12px;
                    margin: 0;
                    font-style: italic;
                '>GenAI Platform Estimation Tool</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # ✅ Contact section - minimal design
        st.markdown("##### 📞 Support & Contact")
        
        st.markdown("""
            <div style='font-size: 11px; line-height: 1.6; color: #4A5568;'>
                <p style='margin: 8px 0;'>
                    <strong>Email:</strong><br/>
                    <a href='mailto:UKIA_DataAI_PR3_AILLMArch@accenture.com' 
                       style='color: #4472C4; text-decoration: none; word-break: break-word;'>
                        UKIA_DataAI_PR3_AILLMArch@accenture.com
                    </a>
                </p>
                <p style='margin: 8px 0;'>
                    <strong>Teams Channel:</strong><br/>
                    UKIA DAI PR3-LLM Architecture
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")

def next_tab():
    """Navigate to next tab"""
    if st.session_state.current_tab < 24:  # 25 tabs total (0-24)
        st.session_state.current_tab += 1
        st.rerun()


def previous_tab():
    """Navigate to previous tab"""
    if st.session_state.current_tab > 0:
        st.session_state.current_tab -= 1
        st.rerun()


# ============================================================================
# CALCULATION FUNCTIONS
# ============================================================================

def calculate_capability_costs(
    capability: Capability,
    option: ImplementationOption,
    pricing: PricingRules,
    roles: Dict[str, Role],
    scaling: ScalingFactors,
    year: int = 1
) -> Dict[str, float]:
    """
    Calculate all costs for a single capability.
    
    Args:
        capability: Capability object
        option: Selected implementation option
        pricing: PricingRules object
        roles: Dictionary of Role objects
        scaling: ScalingFactors object
        year: Year for scaling (1-3)
    
    Returns:
        Dictionary with cost breakdown
    """
    impl = capability.get_option(option)
    
    # Base delivery effort cost (scaled)
    base_effort_days = impl.calculate_effort(scaling, year)
    delivery_cost = impl.total_effort_cost_gbp(roles)
    
    # Get blended rate for overheads
    blended_rate = get_blended_day_rate(roles)
    
    # Platform overheads (based on complexity)
    complexity_mult = pricing.complexity_multipliers.get(impl.complexity.value, 2.0)
    integration_testing_days = int(1 * complexity_mult)
    platform_integration_days = int(2 * complexity_mult)
    production_acceptance_days = 3
    
    # Calculate overhead costs
    integration_testing_cost = integration_testing_days * blended_rate
    platform_integration_cost = platform_integration_days * blended_rate
    production_acceptance_cost = production_acceptance_days * blended_rate
    
    total_overhead_cost = (
        integration_testing_cost +
        platform_integration_cost +
        production_acceptance_cost
    )
    
    # Total delivery cost
    total_delivery_cost = delivery_cost + total_overhead_cost
    
    # Annual recurring costs (scaled)
    annual_license = impl.annual_license_gbp
    annual_infrastructure = impl.calculate_infra(scaling, year) * 12
    
    # Total effort days
    total_effort_days = (
        base_effort_days +
        integration_testing_days +
        platform_integration_days +
        production_acceptance_days
    )
    
    return {
        'base_delivery_cost': delivery_cost,
        'integration_testing_cost': integration_testing_cost,
        'platform_integration_cost': platform_integration_cost,
        'production_acceptance_cost': production_acceptance_cost,
        'total_overhead_cost': total_overhead_cost,
        'total_delivery_cost': total_delivery_cost,
        'annual_license': annual_license,
        'annual_infrastructure': annual_infrastructure,
        'effort_days': base_effort_days,
        'integration_testing_days': integration_testing_days,
        'platform_integration_days': platform_integration_days,
        'production_acceptance_days': production_acceptance_days,
        'total_effort_days': total_effort_days
    }


def calculate_phase_costs(
    phase: Phase,
    capabilities: List[Capability],
    capability_included: Dict[int, bool],
    capability_options: Dict[int, ImplementationOption],
    pricing: PricingRules,
    roles: Dict[str, Role],
    scaling: ScalingFactors,
    year: int = 1
) -> Dict[str, float]:
    """
    Calculate total costs for a phase including phase-level overheads.
    
    Args:
        phase: Phase enum
        capabilities: List of all capabilities
        capability_included: Dict of capability inclusion flags
        capability_options: Dict of selected options per capability
        pricing: PricingRules object
        roles: Dictionary of Role objects
        scaling: ScalingFactors object
        year: Year for scaling (1-3)
    
    Returns:
        Dictionary with phase cost breakdown
    """
    # Filter capabilities for this phase
    phase_capabilities = [
        cap for cap in capabilities
        if cap.phase == phase and capability_included.get(cap.id, True)
    ]
    
    # Calculate capability costs
    total_delivery = 0
    total_license = 0
    total_infrastructure = 0
    total_effort_days = 0
    
    for cap in phase_capabilities:
        option = capability_options.get(cap.id, ImplementationOption.BALANCED)
        costs = calculate_capability_costs(cap, option, pricing, roles, scaling, year)
        
        total_delivery += costs['total_delivery_cost']
        total_license += costs['annual_license']
        total_infrastructure += costs['annual_infrastructure']
        total_effort_days += costs['total_effort_days']
    
    # Get blended rate for phase overheads
    blended_rate = get_blended_day_rate(roles)
    
    # Phase-level overheads (from pricing config)
    infrastructure_setup_days = 0
    infrastructure_setup_cost = 0
    if phase == Phase.PHASE_1:
        infrastructure_setup_days = getattr(pricing, 'infrastructure_setup_days', 15)
        infrastructure_setup_cost = infrastructure_setup_days * blended_rate
    
    llm_provisioning_days = getattr(pricing, 'llm_provisioning_days', 2)
    llm_provisioning_cost = llm_provisioning_days * blended_rate
    
    # Performance testing (varies by phase)
    perf_testing_days = pricing.phase_overheads.get(phase.value, 15)
    perf_testing_cost = perf_testing_days * blended_rate
    
    security_assessment_days = getattr(pricing, 'security_assessment_days', 5)
    security_assessment_cost = security_assessment_days * blended_rate
    
    compliance_days = 0
    compliance_cost = 0
    if phase == Phase.PHASE_1:
        compliance_days = getattr(pricing, 'compliance_documentation_days', 3)
        compliance_cost = compliance_days * blended_rate
    
    # Total phase overheads
    phase_overhead_days = (
        infrastructure_setup_days +
        llm_provisioning_days +
        perf_testing_days +
        security_assessment_days +
        compliance_days
    )
    
    phase_overhead_cost = (
        infrastructure_setup_cost +
        llm_provisioning_cost +
        perf_testing_cost +
        security_assessment_cost +
        compliance_cost
    )
    
    # Total phase delivery cost
    total_phase_delivery = total_delivery + phase_overhead_cost
    
    # Total effort days including overheads
    total_phase_effort_days = total_effort_days + phase_overhead_days
    
    # Support & maintenance (percentage of delivery, starts after phase completion)
    support_maintenance_annual = total_phase_delivery * pricing.support_maintenance_pct
    
    return {
        'capabilities_delivery': total_delivery,
        'infrastructure_setup_cost': infrastructure_setup_cost,
        'infrastructure_setup_days': infrastructure_setup_days,
        'llm_provisioning_cost': llm_provisioning_cost,
        'llm_provisioning_days': llm_provisioning_days,
        'perf_testing_cost': perf_testing_cost,
        'perf_testing_days': perf_testing_days,
        'security_assessment_cost': security_assessment_cost,
        'security_assessment_days': security_assessment_days,
        'compliance_cost': compliance_cost,
        'compliance_days': compliance_days,
        'phase_overhead_cost': phase_overhead_cost,
        'phase_overhead_days': phase_overhead_days,
        'total_phase_delivery': total_phase_delivery,
        'total_phase_effort_days': total_phase_effort_days,
        'annual_license': total_license,
        'annual_infrastructure': total_infrastructure,
        'support_maintenance_annual': support_maintenance_annual,
        'num_capabilities': len(phase_capabilities)
    }


def calculate_llm_costs(
    scaling: ScalingFactors,
    pricing: PricingRules,
    year: int = 1
) -> Dict[str, float]:
    """
    Calculate LLM API costs for a given year.
    
    Args:
        scaling: ScalingFactors object
        pricing: PricingRules object
        year: Year number (1, 2, or 3)
    
    Returns:
        Dictionary with cost breakdown
    """
    # Get year-specific parameters
    requests = scaling.get('requests_per_month', year)
    prompt_tokens = scaling.get('avg_prompt_tokens', year)
    completion_tokens = scaling.get('avg_completion_tokens', year)
    agent_workflows = scaling.get('agent_workflows_per_month', year)
    docs_ingested = scaling.get('documents_per_day', year)
    
    # Calculate embedding costs (documents ingested)
    embedding_tokens_millions = (docs_ingested * 30 * prompt_tokens) / 1_000_000
    embedding_cost_monthly = embedding_tokens_millions * 0.1  # Vertex AI embedding cost
    
    # Calculate generation costs (user requests)
    input_tokens_millions = (requests * prompt_tokens) / 1_000_000
    output_tokens_millions = (requests * completion_tokens) / 1_000_000
    
    generation_cost_monthly = (
        input_tokens_millions * pricing.llm_input_default +
        output_tokens_millions * pricing.llm_output_default
    )
    
    # Calculate agent workflow costs (5 LLM calls per workflow average)
    agent_cost_monthly = 0
    if agent_workflows > 0:
        agent_tokens_millions = (agent_workflows * 5 * (prompt_tokens + completion_tokens)) / 1_000_000
        avg_token_cost = (pricing.llm_input_default + pricing.llm_output_default) / 2
        agent_cost_monthly = agent_tokens_millions * avg_token_cost
    
    # Calculate total
    total_monthly = embedding_cost_monthly + generation_cost_monthly + agent_cost_monthly
    
    return {
        'embedding_cost_monthly': embedding_cost_monthly,
        'generation_cost_monthly': generation_cost_monthly,
        'agent_cost_monthly': agent_cost_monthly,
        'total_monthly': total_monthly,
        'annual_cost': total_monthly * 12
    }


def calculate_total_costs() -> Dict[str, any]:
    """
    Calculate total program costs for Year 1 (steady state).
    
    Returns:
        Dictionary with complete cost breakdown
    """
    # Get included capabilities
    included_capabilities = [
        cap for cap in st.session_state.capabilities
        if st.session_state.capability_included.get(cap.id, True)
    ]
    
    # Calculate costs by phase
    phase_costs = {}
    for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]:
        if st.session_state.phase_included.get(phase, True):
            phase_costs[phase] = calculate_phase_costs(
                phase,
                st.session_state.capabilities,
                st.session_state.capability_included,
                st.session_state.capability_options,
                st.session_state.pricing,
                st.session_state.roles,
                st.session_state.scaling_factors,
                year=1
            )
        else:
            # Phase excluded - zero costs
            phase_costs[phase] = {
                'capabilities_delivery': 0,
                'phase_overhead_cost': 0,
                'total_phase_delivery': 0,
                'total_phase_effort_days': 0,
                'annual_license': 0,
                'annual_infrastructure': 0,
                'support_maintenance_annual': 0,
                'num_capabilities': 0
            }
    
    # Calculate LLM costs for Year 1 (steady state)
    llm_costs = calculate_llm_costs(
        st.session_state.scaling_factors,
        st.session_state.pricing,
        year=1
    )
    
    # Total delivery costs (one-time)
    total_delivery = sum(
        phase_costs[phase]['total_phase_delivery']
        for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]
    )
    
    # Total effort days
    total_effort_days = sum(
        phase_costs[phase]['total_phase_effort_days']
        for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]
    )
    
    # Annual recurring costs (steady state - all phases operational)
    annual_license = sum(phase_costs[phase]['annual_license'] for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3])
    annual_infrastructure = sum(phase_costs[phase]['annual_infrastructure'] for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3])
    annual_support = sum(phase_costs[phase]['support_maintenance_annual'] for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3])
    
    # Apply cost type filters
    if not st.session_state.cost_types_included.get('delivery', True):
        total_delivery = 0
    if not st.session_state.cost_types_included.get('licensing', True):
        annual_license = 0
    if not st.session_state.cost_types_included.get('infrastructure', True):
        annual_infrastructure = 0
    if not st.session_state.cost_types_included.get('llm_api', True):
        llm_costs['annual_cost'] = 0
    if not st.session_state.cost_types_included.get('support_maintenance', True):
        annual_support = 0
    
    # Total annual run cost
    annual_run_cost = (
        annual_license +
        annual_infrastructure +
        llm_costs['annual_cost'] +
        annual_support
    )
    
    # Total cost (delivery + first year operations)
    total_cost = total_delivery + annual_run_cost
    
    return {
        'phase_costs': phase_costs,
        'llm_costs': llm_costs,
        'total_delivery': total_delivery,
        'total_effort_days': total_effort_days,
        'annual_license': annual_license,
        'annual_infrastructure': annual_infrastructure,
        'annual_support': annual_support,
        'annual_llm': llm_costs['annual_cost'],
        'annual_run_cost': annual_run_cost,
        'total_cost': total_cost,
        'included_capabilities': included_capabilities
    }


# ============================================================================
# TAB RENDERING FUNCTIONS
# ============================================================================

def render_tab_0_program_description():
    """Tab 0: Program Description"""
    st.title("🤖 GenAI Foundational Components - Estimation Tool")
    
    st.markdown("""
    ## Overview
    
    This tool helps estimate the cost and effort for implementing a comprehensive GenAI platform 
    with foundational capabilities across 3 phases.
    
    ### What's Included
    
    - **Multiple Foundational Capabilities** across orchestration, data, retrieval, and governance
    - **3 Implementation Options** per capability (Cheapest, Balanced, Best-in-Class)
    - **3 Phases** spanning 18 months
    - **Scalable Infrastructure** sizing based on your usage parameters
    - **LLM API Cost** calculations based on token usage
    - **Complete Cost Breakdown** including delivery, licensing, infrastructure, and support
    
    ### How to Use This Tool
    
    1. **Configure Scaling Factors** (Tab 1) - Set expected user volumes, data sizes, and request rates
    2. **Review Pricing Factors** (Tab 2) - Adjust day rates and unit costs if needed
    3. **Define Scope** (Tab 3) - Select which cost types and phases to include
    4. **Review Capabilities** (Tabs 4+) - Select implementation option for each capability
    5. **View Summaries** - Review phase-level and total cost breakdowns
    6. **Export to Excel** - Download complete estimation model
    
    ### Key Features
    
    - ✅ **JSON-Driven Configuration** - Easily add/edit capabilities
    - ✅ **Interactive Configuration** - Adjust all parameters in real-time
    - ✅ **Flexible Scoping** - Include/exclude capabilities and cost types
    - ✅ **Multiple Options** - Choose between cost-optimized, balanced, or best-in-class implementations
    - ✅ **Excel Export** - Full estimation model with formulas for offline analysis
    - ✅ **Technology Alignment** - Track approved technologies and gaps
    
    """)
    
    st.divider()
    
    # Quick stats
    st.markdown("### Quick Statistics")
    
    total_costs = calculate_total_costs()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Delivery Cost",
            f"£{total_costs['total_delivery']:,.0f}",
            help="One-time development and deployment costs"
        )
    
    with col2:
        st.metric(
            "Annual Run Cost",
            f"£{total_costs['annual_run_cost']:,.0f}",
            help="Annual operating costs (steady state)"
        )
    
    with col3:
        st.metric(
            "Total Program Cost",
            f"£{total_costs['total_cost']:,.0f}",
            help="Delivery + Year 1 operations"
        )
    
    with col4:
        st.metric(
            "Included Capabilities",
            f"{len(total_costs['included_capabilities'])} / {len(st.session_state.capabilities)}",
            help="Number of capabilities included in estimate"
        )
    
    st.divider()
    
    # Capability overview
    st.markdown("### Capability Overview")
    
    phases_data = []
    for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]:
        phase_caps = [c for c in st.session_state.capabilities if c.phase == phase]
        included_caps = [c for c in phase_caps if st.session_state.capability_included.get(c.id, True)]
        
        phases_data.append({
            'Phase': phase.value,
            'Total Capabilities': len(phase_caps),
            'Included': len(included_caps),
            'Domains': ', '.join(set(c.domain for c in phase_caps))
        })
    
    phases_df = pd.DataFrame(phases_data)
    st.dataframe(phases_df, use_container_width=True, hide_index=True)
    
    st.divider()
    
    # Getting Started
    st.markdown("### Getting Started")
    
    st.info("""
    **👉 Next Steps:**
    
    1. Navigate to **Tab 1 (Scaling Factors)** to configure your usage parameters
    2. Review capabilities and select your preferred implementation options
    3. Use the sidebar to navigate between tabs
    4. Export to Excel when ready for offline review
    """)


def render_tab_1_scaling_factors():
    """Tab 1: Scaling Factors (Input Parameters)"""
    st.title("📊 Scaling Factors")
    
    st.markdown("""
    These parameters drive infrastructure sizing, API costs, and complexity.
    Adjust based on your expected usage patterns.
    """)
    
    # Get current scaling factors
    scaling = st.session_state.scaling_factors
    
    # User and Request Volumes
    st.subheader("👥 User and Request Volumes")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Year 1**")
        scaling.active_users[0] = st.number_input(
            "Active Users",
            value=scaling.active_users[0],
            min_value=0,
            step=1000,
            key="users_y1",
            help="Concurrent platform users"
        )
        scaling.requests_per_month[0] = st.number_input(
            "Requests/Month",
            value=scaling.requests_per_month[0],
            min_value=0,
            step=100000,
            key="requests_y1",
            help="API calls to GenAI services"
        )
    
    with col2:
        st.markdown("**Year 2**")
        scaling.active_users[1] = st.number_input(
            "Active Users",
            value=scaling.active_users[1],
            min_value=0,
            step=1000,
            key="users_y2"
        )
        scaling.requests_per_month[1] = st.number_input(
            "Requests/Month",
            value=scaling.requests_per_month[1],
            min_value=0,
            step=100000,
            key="requests_y2"
        )
    
    with col3:
        st.markdown("**Year 3**")
        scaling.active_users[2] = st.number_input(
            "Active Users",
            value=scaling.active_users[2],
            min_value=0,
            step=1000,
            key="users_y3"
        )
        scaling.requests_per_month[2] = st.number_input(
            "Requests/Month",
            value=scaling.requests_per_month[2],
            min_value=0,
            step=100000,
            key="requests_y3"
        )
    
    st.divider()
    
    # Data Volumes
    st.subheader("📁 Data Volumes")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Year 1**")
        scaling.document_corpus_gb[0] = st.number_input(
            "Document Corpus (GB)",
            value=scaling.document_corpus_gb[0],
            min_value=0,
            step=100,
            key="corpus_y1",
            help="Total indexed content"
        )
        scaling.documents_per_day[0] = st.number_input(
            "Documents Ingested/Day",
            value=scaling.documents_per_day[0],
            min_value=0,
            step=1000,
            key="ingested_y1",
            help="New content processing rate"
        )
    
    with col2:
        st.markdown("**Year 2**")
        scaling.document_corpus_gb[1] = st.number_input(
            "Document Corpus (GB)",
            value=scaling.document_corpus_gb[1],
            min_value=0,
            step=100,
            key="corpus_y2"
        )
        scaling.documents_per_day[1] = st.number_input(
            "Documents Ingested/Day",
            value=scaling.documents_per_day[1],
            min_value=0,
            step=1000,
            key="ingested_y2"
        )
    
    with col3:
        st.markdown("**Year 3**")
        scaling.document_corpus_gb[2] = st.number_input(
            "Document Corpus (GB)",
            value=scaling.document_corpus_gb[2],
            min_value=0,
            step=100,
            key="corpus_y3"
        )
        scaling.documents_per_day[2] = st.number_input(
            "Documents Ingested/Day",
            value=scaling.documents_per_day[2],
            min_value=0,
            step=1000,
            key="ingested_y3"
        )
    
    st.divider()
    
    # Token Usage
    st.subheader("🎯 Token Usage")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Year 1**")
        scaling.avg_prompt_tokens[0] = st.number_input(
            "Avg Prompt Tokens",
            value=scaling.avg_prompt_tokens[0],
            min_value=0,
            step=100,
            key="prompt_y1",
            help="Context window usage"
        )
        scaling.avg_completion_tokens[0] = st.number_input(
            "Avg Completion Tokens",
            value=scaling.avg_completion_tokens[0],
            min_value=0,
            step=50,
            key="completion_y1",
            help="Generated response length"
        )
    
    with col2:
        st.markdown("**Year 2**")
        scaling.avg_prompt_tokens[1] = st.number_input(
            "Avg Prompt Tokens",
            value=scaling.avg_prompt_tokens[1],
            min_value=0,
            step=100,
            key="prompt_y2"
        )
        scaling.avg_completion_tokens[1] = st.number_input(
            "Avg Completion Tokens",
            value=scaling.avg_completion_tokens[1],
            min_value=0,
            step=50,
            key="completion_y2"
        )
    
    with col3:
        st.markdown("**Year 3**")
        scaling.avg_prompt_tokens[2] = st.number_input(
            "Avg Prompt Tokens",
            value=scaling.avg_prompt_tokens[2],
            min_value=0,
            step=100,
            key="prompt_y3"
        )
        scaling.avg_completion_tokens[2] = st.number_input(
            "Avg Completion Tokens",
            value=scaling.avg_completion_tokens[2],
            min_value=0,
            step=50,
            key="completion_y3"
        )
    
    st.divider()
    
    # Agent Workflows
    st.subheader("🤖 Agent Workflows")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Year 1**")
        scaling.agent_workflows_per_month[0] = st.number_input(
            "Agent Workflows/Month",
            value=scaling.agent_workflows_per_month[0],
            min_value=0,
            step=10000,
            key="agent_y1",
            help="Autonomous task executions"
        )
    
    with col2:
        st.markdown("**Year 2**")
        scaling.agent_workflows_per_month[1] = st.number_input(
            "Agent Workflows/Month",
            value=scaling.agent_workflows_per_month[1],
            min_value=0,
            step=10000,
            key="agent_y2"
        )
    
    with col3:
        st.markdown("**Year 3**")
        scaling.agent_workflows_per_month[2] = st.number_input(
            "Agent Workflows/Month",
            value=scaling.agent_workflows_per_month[2],
            min_value=0,
            step=10000,
            key="agent_y3"
        )
    
    # Save button
    if st.button("💾 Save Scaling Factors", type="primary"):
        st.success("✅ Scaling factors saved successfully!")
        st.rerun()


def render_tab_2_pricing_factors():
    """Tab 2: Pricing Factors"""
    st.title("💰 Pricing Factors")
    
    st.markdown("""
    Configure unit costs and day rates used in calculations.
    """)
    
    # Role Rates
    st.subheader("👔 Role Day Rates")
    
    st.markdown("Standard UK market rates for GenAI/ML roles:")
    
    # Display roles in a table
    roles_data = []
    for role_name, role in st.session_state.roles.items():
        roles_data.append({
            'Role': role_name,
            'Day Rate (£)': f"£{role.day_rate_gbp:,.0f}",
            'Annual Rate (£)': f"£{role.annual_rate_gbp:,.0f}",
            'Description': role.description
        })
    
    roles_df = pd.DataFrame(roles_data)
    st.dataframe(roles_df, use_container_width=True, hide_index=True)
    
    st.info(f"💡 Blended rate used for overhead calculations: £{st.session_state.blended_rate:,.0f}/day")
    
    st.divider()
    
    # Infrastructure Pricing
    st.subheader("☁️ Infrastructure Unit Costs (Monthly)")
    
    pricing = st.session_state.pricing
    
    col1, col2 = st.columns(2)
    
    with col1:
        pricing.compute_vcpu_hour = st.number_input(
            "Compute (vCPU-hour)",
            value=float(pricing.compute_vcpu_hour),
            min_value=0.0,
            step=0.01,
            format="%.3f",
            help="Cost per vCPU hour"
        )
        pricing.storage_gb_month = st.number_input(
            "Storage (GB/month)",
            value=float(pricing.storage_gb_month),
            min_value=0.0,
            step=0.01,
            format="%.3f",
            help="Cost per GB storage per month"
        )
    
    with col2:
        pricing.vector_db_gb_month = st.number_input(
            "Vector DB (GB/month)",
            value=float(pricing.vector_db_gb_month),
            min_value=0.0,
            step=0.01,
            format="%.2f",
            help="Cost per GB vector storage per month"
        )
    
    st.divider()
    
    # LLM Pricing
    st.subheader("🧠 LLM API Costs (per 1M tokens, GBP)")
    
    col1, col2 = st.columns(2)
    
    with col1:
        pricing.llm_input_default = st.number_input(
            "Default Input (Sonnet)", 
            value=float(pricing.llm_input_default), 
            min_value=0.0, 
            step=0.1, 
            key="default_in"
        )
    
    with col2:
        pricing.llm_output_default = st.number_input(
            "Default Output (Sonnet)", 
            value=float(pricing.llm_output_default), 
            min_value=0.0, 
            step=0.1, 
            key="default_out"
        )
    
    st.divider()
    
    # Support & Maintenance
    st.subheader("🔧 Support & Maintenance")
    
    pricing.support_maintenance_pct = st.slider(
        "Support & Maintenance (% of delivery cost)",
        0.0, 
        0.5, 
        float(pricing.support_maintenance_pct), 
        0.05,
        help="Annual support cost as percentage of delivery cost"
    )
    
    # Save button
    if st.button("💾 Save Pricing Factors", type="primary"):
        # Recalculate blended rate
        st.session_state.blended_rate = get_blended_day_rate(st.session_state.roles)
        st.success("✅ Pricing factors saved successfully!")
        st.rerun()


def render_tab_3_scope():
    """Tab 3: Scope - Cost Types"""
    st.title("📋 Scope - Cost Types")
    
    st.markdown("""
    Select which cost categories to include in your estimate.
    """)
    
    # Cost type checkboxes
    st.subheader("Cost Categories")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.session_state.cost_types_included['delivery'] = st.checkbox(
            "💼 Delivery Effort",
            value=st.session_state.cost_types_included['delivery'],
            help="One-time development and deployment costs"
        )
        
        st.session_state.cost_types_included['licensing'] = st.checkbox(
            "📜 Licensing",
            value=st.session_state.cost_types_included['licensing'],
            help="Annual software licenses"
        )
        
        st.session_state.cost_types_included['infrastructure'] = st.checkbox(
            "☁️ Infrastructure",
            value=st.session_state.cost_types_included['infrastructure'],
            help="Cloud hosting costs (compute, storage, networking)"
        )
    
    with col2:
        st.session_state.cost_types_included['llm_api'] = st.checkbox(
            "🧠 LLM API Costs",
            value=st.session_state.cost_types_included['llm_api'],
            help="Token consumption costs"
        )
        
        st.session_state.cost_types_included['support_maintenance'] = st.checkbox(
            "🔧 Support & Maintenance",
            value=st.session_state.cost_types_included['support_maintenance'],
            help="Percentage of delivery cost annually"
        )
    
    st.divider()
    
    # Phase inclusion
    st.subheader("Phases")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.session_state.phase_included[Phase.PHASE_1] = st.checkbox(
            "Phase 1: Core (Months 1-6)",
            value=st.session_state.phase_included[Phase.PHASE_1],
            help="Core capabilities"
        )
    
    with col2:
        st.session_state.phase_included[Phase.PHASE_2] = st.checkbox(
            "Phase 2: Advanced (Months 7-12)",
            value=st.session_state.phase_included[Phase.PHASE_2],
            help="Advanced capabilities"
        )
    
    with col3:
        st.session_state.phase_included[Phase.PHASE_3] = st.checkbox(
            "Phase 3: Next-Gen (Months 13-18)",
            value=st.session_state.phase_included[Phase.PHASE_3],
            help="Next-generation capabilities"
        )
    
    st.divider()
    
    # Capability inclusion summary
    st.subheader("Capabilities")
    
    st.markdown("Select individual capabilities in their respective tabs")
    
    # Show summary by phase
    for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]:
        if st.session_state.phase_included[phase]:
            phase_caps = [
                cap for cap in st.session_state.capabilities
                if cap.phase == phase
            ]
            included_count = sum(
                1 for cap in phase_caps
                if st.session_state.capability_included.get(cap.id, True)
            )
            
            with st.expander(f"**{phase.value}**: {included_count}/{len(phase_caps)} capabilities included"):
                for cap in phase_caps:
                    is_included = st.session_state.capability_included.get(cap.id, True)
                    status = "✅" if is_included else "❌"
                    st.markdown(f"{status} **{cap.name}** - {cap.domain}")
    
    # Quick actions
    st.divider()
    st.subheader("Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("✅ Include All", use_container_width=True):
            for cap in st.session_state.capabilities:
                st.session_state.capability_included[cap.id] = True
            for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]:
                st.session_state.phase_included[phase] = True
            for cost_type in st.session_state.cost_types_included.keys():
                st.session_state.cost_types_included[cost_type] = True
            st.success("All items included!")
            st.rerun()
    
    with col2:
        if st.button("❌ Exclude All Capabilities", use_container_width=True):
            for cap in st.session_state.capabilities:
                st.session_state.capability_included[cap.id] = False
            st.warning("All capabilities excluded!")
            st.rerun()
    
    with col3:
        if st.button("🔄 Reset to Default", use_container_width=True):
            for cap in st.session_state.capabilities:
                st.session_state.capability_included[cap.id] = True
            for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]:
                st.session_state.phase_included[phase] = True
            for cost_type in st.session_state.cost_types_included.keys():
                st.session_state.cost_types_included[cost_type] = True
            st.success("Reset to defaults!")
            st.rerun()


def render_capability_tab(capability: Capability):
    """
    Render a capability detail tab with implementation options.
    
    Args:
        capability: Capability object to render
    """
    # Header with include/exclude checkbox
    col1, col2 = st.columns([4, 1])
    
    with col1:
        st.title(f"#{capability.id}: {capability.name}")
    
    with col2:
        is_included = st.checkbox(
            "Include in Estimate",
            value=st.session_state.capability_included.get(capability.id, True),
            key=f"include_cap_{capability.id}"
        )
        st.session_state.capability_included[capability.id] = is_included
    
    # Capability metadata
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info(f"**Phase**: {capability.phase.value}")
    with col2:
        st.info(f"**Domain**: {capability.domain}")
    with col3:
        selected_option = st.session_state.capability_options.get(capability.id, ImplementationOption.BALANCED)
        st.info(f"**Selected**: {selected_option.value}")
    
    # Description
    st.markdown("### Description")
    st.markdown(capability.description)
    
    # Key Features
    st.markdown("### Key Features")
    for feature in capability.key_features:
        st.markdown(f"- {feature}")
    
    st.divider()
    
    # Implementation Options
    st.markdown("### Implementation Options")
    
    # Option selector
    option_choice = st.radio(
        "Select Implementation Approach:",
        [ImplementationOption.CHEAPEST, ImplementationOption.BALANCED, ImplementationOption.BEST_IN_CLASS],
        format_func=lambda x: x.value,
        horizontal=True,
        key=f"option_radio_{capability.id}",
        index=[ImplementationOption.CHEAPEST, ImplementationOption.BALANCED, ImplementationOption.BEST_IN_CLASS].index(
            st.session_state.capability_options.get(capability.id, ImplementationOption.BALANCED)
        )
    )
    
    # Save selected option
    st.session_state.capability_options[capability.id] = option_choice
    
    # Display all three options in tabs
    tab_a, tab_b, tab_c = st.tabs([
        f"💰 {ImplementationOption.CHEAPEST.value}",
        f"⚖️ {ImplementationOption.BALANCED.value}",
        f"⭐ {ImplementationOption.BEST_IN_CLASS.value}"
    ])
    
    # Render each option
    with tab_a:
        render_implementation_option(capability, capability.get_option(ImplementationOption.CHEAPEST), option_choice == ImplementationOption.CHEAPEST)
    
    with tab_b:
        render_implementation_option(capability, capability.get_option(ImplementationOption.BALANCED), option_choice == ImplementationOption.BALANCED)
    
    with tab_c:
        render_implementation_option(capability, capability.get_option(ImplementationOption.BEST_IN_CLASS), option_choice == ImplementationOption.BEST_IN_CLASS)
    
    st.divider()
    
    # Technology Alignment
    st.markdown("### Technology Alignment")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if capability.tech_gaps:
            st.error("**❌ Technology Gaps**")
            for gap in capability.tech_gaps:
                st.markdown(f"- {gap}")
            
            if capability.oss_recommendations:
                st.info("**💡 OSS Recommendations**")
                for oss in capability.oss_recommendations:
                    st.markdown(f"- {oss}")
        else:
            st.success("**✅ No technology gaps identified**")
    
    with col2:
        if capability.scaling_notes:
            st.markdown("**📈 Scaling Impact**")
            st.info(capability.scaling_notes)
    
    # Cost Summary for Selected Option
    st.divider()
    st.markdown("### Cost Summary (Selected Option)")
    
    costs = calculate_capability_costs(
        capability,
        option_choice,
        st.session_state.pricing,
        st.session_state.roles,
        st.session_state.scaling_factors,
        year=1
    )
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Delivery Cost", f"£{costs['total_delivery_cost']:,.0f}")
    with col2:
        st.metric("Annual License", f"£{costs['annual_license']:,.0f}")
    with col3:
        st.metric("Annual Infrastructure", f"£{costs['annual_infrastructure']:,.0f}")
    with col4:
        st.metric("Total Effort Days", f"{costs['total_effort_days']:.0f}")


def render_implementation_option(
    capability: Capability,
    impl: ImplementationDetails,
    is_selected: bool
):
    """
    Render details for one implementation option.
    
    Args:
        capability: Parent capability
        impl: ImplementationDetails object
        is_selected: Whether this option is currently selected
    """
    if is_selected:
        st.success("✅ **SELECTED OPTION**")
    
    # Tools and Deployment
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Tools**")
        st.code(impl.tools, language=None)
    
    with col2:
        st.markdown("**Deployment**")
        st.code(impl.deployment, language=None)
    
    # Effort Breakdown
    st.markdown("**Effort Breakdown**")
    
    # Create effort table
    effort_data = []
    for role_name, days in impl.roles.items():
        if role_name in st.session_state.roles:
            role = st.session_state.roles[role_name]
            cost = days * role.day_rate_gbp
            effort_data.append({
                'Role': role_name,
                'Days': days,
                'Day Rate (£)': f"£{role.day_rate_gbp:,.0f}",
                'Cost (£)': f"£{cost:,.0f}"
            })
    
    # Add overheads
    blended_rate = st.session_state.blended_rate
    complexity_mult = st.session_state.pricing.complexity_multipliers.get(impl.complexity.value, 2.0)
    
    integration_testing_days = int(1 * complexity_mult)
    platform_integration_days = int(2 * complexity_mult)
    production_acceptance_days = 3
    
    effort_data.append({
        'Role': '--- Overheads ---',
        'Days': '',
        'Day Rate (£)': '',
        'Cost (£)': ''
    })
    
    effort_data.append({
        'Role': 'Integration Testing',
        'Days': integration_testing_days,
        'Day Rate (£)': f"£{blended_rate:,.0f}",
        'Cost (£)': f"£{integration_testing_days * blended_rate:,.0f}"
    })
    
    effort_data.append({
        'Role': 'Platform Integration',
        'Days': platform_integration_days,
        'Day Rate (£)': f"£{blended_rate:,.0f}",
        'Cost (£)': f"£{platform_integration_days * blended_rate:,.0f}"
    })
    
    effort_data.append({
        'Role': 'Production Acceptance',
        'Days': production_acceptance_days,
        'Day Rate (£)': f"£{blended_rate:,.0f}",
        'Cost (£)': f"£{production_acceptance_days * blended_rate:,.0f}"
    })
    
    # Total
    total_days = impl.base_effort_days + integration_testing_days + platform_integration_days + production_acceptance_days
    total_cost = impl.total_effort_cost_gbp(st.session_state.roles) + (integration_testing_days + platform_integration_days + production_acceptance_days) * blended_rate
    
    effort_data.append({
        'Role': '**TOTAL**',
        'Days': f"**{total_days}**",
        'Day Rate (£)': '',
        'Cost (£)': f"**£{total_cost:,.0f}**"
    })
    
    effort_df = pd.DataFrame(effort_data)
    st.dataframe(effort_df, use_container_width=True, hide_index=True)
    
    # Annual Recurring Costs
    st.markdown("**Annual Recurring Costs**")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Annual License", f"£{impl.annual_license_gbp:,.0f}")
    with col2:
        st.metric("Monthly Infrastructure", f"£{impl.base_monthly_infra_gbp:,.0f}")
    with col3:
        st.metric("Annual Infrastructure", f"£{impl.annual_infra_gbp:,.0f}")
    
    # Pros and Cons
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**✅ Pros**")
        for pro in impl.pros:
            st.markdown(f"- {pro}")
    
    with col2:
        st.markdown("**❌ Cons**")
        for con in impl.cons:
            st.markdown(f"- {con}")


def render_phase_summary_tab(phase: Phase):
    """
    Render phase summary tab with aggregated costs.
    
    Args:
        phase: Phase enum
    """
    st.title(f"📦 {phase.value} Summary")
    
    # Check if phase is included
    if not st.session_state.phase_included.get(phase, True):
        st.warning(f"⚠️ {phase.value} is excluded from the estimate.")
        st.info("Enable this phase in Tab 3 (Scope) to see details.")
        return
    
    # Get phase capabilities
    phase_capabilities = [
        cap for cap in st.session_state.capabilities
        if cap.phase == phase
    ]
    
    # Calculate phase costs
    phase_costs = calculate_phase_costs(
        phase,
        st.session_state.capabilities,
        st.session_state.capability_included,
        st.session_state.capability_options,
        st.session_state.pricing,
        st.session_state.roles,
        st.session_state.scaling_factors,
        year=1
    )
    
    # Phase Overview
    st.markdown("### Phase Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Capabilities",
            f"{phase_costs['num_capabilities']} / {len(phase_capabilities)}",
            help="Included capabilities in this phase"
        )
    
    with col2:
        st.metric(
            "Total Effort Days",
            f"{phase_costs['total_phase_effort_days']:.0f}",
            help="Including all overheads"
        )
    
    with col3:
        st.metric(
            "Delivery Cost",
            f"£{phase_costs['total_phase_delivery']:,.0f}",
            help="One-time development cost"
        )
    
    with col4:
        st.metric(
            "Annual Run Cost",
            f"£{phase_costs['annual_license'] + phase_costs['annual_infrastructure']:,.0f}",
            help="Licensing + Infrastructure"
        )
    
    st.divider()
    
    # Capabilities in this Phase
    st.markdown("### Capabilities in this Phase")
    
    cap_data = []
    for cap in phase_capabilities:
        is_included = st.session_state.capability_included.get(cap.id, True)
        if is_included:
            option = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
            costs = calculate_capability_costs(
                cap, 
                option, 
                st.session_state.pricing, 
                st.session_state.roles,
                st.session_state.scaling_factors,
                year=1
            )
            
            cap_data.append({
                'ID': cap.id,
                'Capability': cap.name,
                'Domain': cap.domain,
                'Option': option.value,
                'Effort Days': f"{costs['total_effort_days']:.0f}",
                'Delivery Cost (£)': f"£{costs['total_delivery_cost']:,.0f}",
                'Annual License (£)': f"£{costs['annual_license']:,.0f}",
                'Annual Infra (£)': f"£{costs['annual_infrastructure']:,.0f}"
            })
    
    if cap_data:
        cap_df = pd.DataFrame(cap_data)
        st.dataframe(cap_df, use_container_width=True, hide_index=True)
    else:
        st.warning("No capabilities included in this phase.")
    
    st.divider()
    
    # Cost Breakdown
    st.markdown("### Cost Breakdown")
    
    # Delivery costs
    st.markdown("**Delivery Costs (One-Time)**")
    
    delivery_breakdown = {
        'Component': [
            'Capabilities Development',
            'Infrastructure Setup',
            'LLM Provisioning',
            'Performance Testing',
            'Security Assessment',
            'Compliance Documentation',
            'TOTAL DELIVERY'
        ],
        'Days': [
            phase_costs['total_phase_effort_days'] - phase_costs['phase_overhead_days'],
            phase_costs.get('infrastructure_setup_days', 0),
            phase_costs.get('llm_provisioning_days', 0),
            phase_costs.get('perf_testing_days', 0),
            phase_costs.get('security_assessment_days', 0),
            phase_costs.get('compliance_days', 0),
            phase_costs['total_phase_effort_days']
        ],
        'Cost (£)': [
            f"£{phase_costs['capabilities_delivery']:,.0f}",
            f"£{phase_costs.get('infrastructure_setup_cost', 0):,.0f}",
            f"£{phase_costs.get('llm_provisioning_cost', 0):,.0f}",
            f"£{phase_costs.get('perf_testing_cost', 0):,.0f}",
            f"£{phase_costs.get('security_assessment_cost', 0):,.0f}",
            f"£{phase_costs.get('compliance_cost', 0):,.0f}",
            f"**£{phase_costs['total_phase_delivery']:,.0f}**"
        ]
    }
    
    delivery_df = pd.DataFrame(delivery_breakdown)
    st.dataframe(delivery_df, use_container_width=True, hide_index=True)
    
    # Annual recurring costs
    st.markdown("**Annual Recurring Costs**")
    
    recurring_breakdown = {
        'Component': [
            'Licensing',
            'Infrastructure',
            'Support & Maintenance',
            'TOTAL ANNUAL'
        ],
        'Cost (£)': [
            f"£{phase_costs['annual_license']:,.0f}",
            f"£{phase_costs['annual_infrastructure']:,.0f}",
            f"£{phase_costs['support_maintenance_annual']:,.0f}",
            f"**£{phase_costs['annual_license'] + phase_costs['annual_infrastructure'] + phase_costs['support_maintenance_annual']:,.0f}**"
        ]
    }
    
    recurring_df = pd.DataFrame(recurring_breakdown)
    st.dataframe(recurring_df, use_container_width=True, hide_index=True)
    
    # Visualization
    st.divider()
    st.markdown("### Cost Visualization")
    
    # Pie chart of delivery costs
    if phase_costs['total_phase_delivery'] > 0:
        fig = go.Figure(data=[go.Pie(
            labels=['Capabilities', 'Infrastructure Setup', 'LLM Provisioning', 'Performance Testing', 'Security', 'Compliance'],
            values=[
                phase_costs['capabilities_delivery'],
                phase_costs.get('infrastructure_setup_cost', 0),
                phase_costs.get('llm_provisioning_cost', 0),
                phase_costs.get('perf_testing_cost', 0),
                phase_costs.get('security_assessment_cost', 0),
                phase_costs.get('compliance_cost', 0)
            ],
            hole=0.3
        )])
        
        fig.update_layout(
            title=f"{phase.value} Delivery Cost Breakdown",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)


def render_tab_totals():
    """Total Costs Summary Tab"""
    st.title("💰 Total Program Costs")
    
    # Calculate all costs
    total_costs = calculate_total_costs()
    
    # Executive Summary
    st.markdown("### Executive Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Delivery",
            f"£{total_costs['total_delivery']:,.0f}",
            help="One-time development costs"
        )
    
    with col2:
        st.metric(
            "Total Effort",
            f"{total_costs['total_effort_days']:,.0f} days",
            help="Total person-days across all phases"
        )
    
    with col3:
        st.metric(
            "Annual Run Cost",
            f"£{total_costs['annual_run_cost']:,.0f}",
            help="Steady-state operating costs per year"
        )
    
    with col4:
        st.metric(
            "Capabilities",
            f"{len(total_costs['included_capabilities'])} / {len(st.session_state.capabilities)}",
            help="Included in estimate"
        )
    
    st.divider()
    
    # Cost Breakdown
    st.markdown("### Cost Breakdown")
    
    breakdown_data = {
        'Cost Category': [
            'One-Time Delivery',
            '',
            'Annual Run Costs:',
            '  Licensing',
            '  Infrastructure',
            '  LLM API',
            '  Support & Maintenance',
            '',
            '**TOTAL DELIVERY**',
            '**TOTAL ANNUAL RUN**',
            '**TOTAL PROGRAM (Delivery + Year 1)**'
        ],
        'Cost (£)': [
            f"£{total_costs['total_delivery']:,.0f}",
            '',
            '',
            f"£{total_costs['annual_license']:,.0f}",
            f"£{total_costs['annual_infrastructure']:,.0f}",
            f"£{total_costs['annual_llm']:,.0f}",
            f"£{total_costs['annual_support']:,.0f}",
            '',
            f"**£{total_costs['total_delivery']:,.0f}**",
            f"**£{total_costs['annual_run_cost']:,.0f}**",
            f"**£{total_costs['total_cost']:,.0f}**"
        ]
    }
    
    breakdown_df = pd.DataFrame(breakdown_data)
    st.dataframe(breakdown_df, use_container_width=True, hide_index=True)
    
    st.divider()
    
    # Visualizations
    st.markdown("### Cost Visualizations")
    
    # Pie chart of cost breakdown
    fig = go.Figure(data=[go.Pie(
        labels=['Delivery', 'Licensing', 'Infrastructure', 'LLM API', 'Support & Maintenance'],
        values=[
            total_costs['total_delivery'], 
            total_costs['annual_license'], 
            total_costs['annual_infrastructure'], 
            total_costs['annual_llm'], 
            total_costs['annual_support']
        ],
        hole=0.3
    )])
    
    fig.update_layout(
        title='Total Program Cost Breakdown',
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # Phase breakdown
    st.markdown("### Cost by Phase")
    
    phase_data = []
    for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]:
        phase_costs = total_costs['phase_costs'][phase]
        phase_data.append({
            'Phase': phase.value,
            'Delivery (£)': f"£{phase_costs['total_phase_delivery']:,.0f}",
            'Annual License (£)': f"£{phase_costs['annual_license']:,.0f}",
            'Annual Infrastructure (£)': f"£{phase_costs['annual_infrastructure']:,.0f}",
            'Annual Support (£)': f"£{phase_costs['support_maintenance_annual']:,.0f}",
            'Capabilities': phase_costs['num_capabilities']
        })
    
    phase_df = pd.DataFrame(phase_data)
    st.dataframe(phase_df, use_container_width=True, hide_index=True)
    
    st.divider()
    
    # LLM Cost Breakdown
    st.markdown("### LLM API Cost Breakdown")
    
    llm_breakdown_data = {
        'Component': ['Embeddings', 'Generation', 'Agent Workflows', '**TOTAL**'],
        'Monthly (£)': [
            f"£{total_costs['llm_costs']['embedding_cost_monthly']:,.0f}",
            f"£{total_costs['llm_costs']['generation_cost_monthly']:,.0f}",
            f"£{total_costs['llm_costs']['agent_cost_monthly']:,.0f}",
            f"**£{total_costs['llm_costs']['total_monthly']:,.0f}**"
        ],
        'Annual (£)': [
            f"£{total_costs['llm_costs']['embedding_cost_monthly'] * 12:,.0f}",
            f"£{total_costs['llm_costs']['generation_cost_monthly'] * 12:,.0f}",
            f"£{total_costs['llm_costs']['agent_cost_monthly'] * 12:,.0f}",
            f"**£{total_costs['llm_costs']['annual_cost']:,.0f}**"
        ]
    }
    
    llm_df = pd.DataFrame(llm_breakdown_data)
    st.dataframe(llm_df, use_container_width=True, hide_index=True)
    
    st.divider()
    
    # Key Assumptions
    st.markdown("### Key Assumptions")
    
    st.markdown("""
    - Costs shown for **steady state** (all phases operational)
    - Scaling factors based on Year 1 parameters
    - Implementation options selected per capability
    - Support & maintenance at configured percentage of delivery cost
    - LLM pricing remains stable
    - Infrastructure scales elastically with demand
    """)
    
    st.warning("""
    **Risk Factors:**
    - LLM API Cost Volatility: ±30% based on pricing changes
    - Scaling Uncertainty: Actual usage may vary ±50%
    - Technology Maturity: Advanced capabilities may require additional effort
    - Integration Complexity: Legacy systems may add 15-25% effort
    """)


# ============================================================================
# NAVIGATION SIDEBAR
# ============================================================================

def render_sidebar():
    """Render navigation sidebar with tab selection"""
    with st.sidebar:
        st.title("📑 Navigation")
        
        # Tab groups
        st.markdown("### Setup")
        if st.button("0️⃣ Program Description", use_container_width=True, 
                     type="primary" if st.session_state.current_tab == 0 else "secondary"):
            navigate_to_tab(0)
        
        if st.button("1️⃣ Scaling Factors", use_container_width=True,
                     type="primary" if st.session_state.current_tab == 1 else "secondary"):
            navigate_to_tab(1)
        
        if st.button("2️⃣ Pricing Factors", use_container_width=True,
                     type="primary" if st.session_state.current_tab == 2 else "secondary"):
            navigate_to_tab(2)
        
        if st.button("3️⃣ Scope", use_container_width=True,
                     type="primary" if st.session_state.current_tab == 3 else "secondary"):
            navigate_to_tab(3)
        
        st.divider()
        
        # Dynamic capability listing by phase
        for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]:
            st.markdown(f"### {phase.value}")
            phase_caps = [c for c in st.session_state.capabilities if c.phase == phase]
            for cap in phase_caps:
                tab_num = 4 + cap.id - 1
                is_included = st.session_state.capability_included.get(cap.id, True)
                icon = "✅" if is_included else "❌"
                if st.button(f"{icon} {cap.id}. {cap.name}", use_container_width=True,
                             type="primary" if st.session_state.current_tab == tab_num else "secondary",
                             key=f"nav_cap_{cap.id}"):
                    navigate_to_tab(tab_num)
            
            st.divider()
        
        # Summaries
        st.markdown("### Summaries")
        
        # Dynamic phase summary tabs
        summary_tab_start = 4 + len(st.session_state.capabilities)
        
        for i, phase in enumerate([Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]):
            if st.button(f"📦 {phase.value} Summary", use_container_width=True,
                         type="primary" if st.session_state.current_tab == summary_tab_start + i else "secondary",
                         key=f"nav_phase_{i}"):
                navigate_to_tab(summary_tab_start + i)
        
        if st.button("💰 Total Costs", use_container_width=True,
                     type="primary" if st.session_state.current_tab == summary_tab_start + 3 else "secondary"):
            navigate_to_tab(summary_tab_start + 3)
        
        st.divider()
        
        # Export section
# ✅ EXPORT SECTION (MULTI-FORMAT)
        st.markdown("### 📥 Export")
        
        export_format = st.selectbox(
            "Format",
            ["Excel (.xlsx)", "CSV (Summary)", "JSON (Config)"],
            label_visibility="collapsed"
        )
        
        try:
            total_costs = calculate_total_costs()
            
            if export_format == "Excel (.xlsx)":
                from excel_generator import generate_excel_export
                
                with st.spinner('Generating Excel...'):
                    excel_data = generate_excel_export(st.session_state, total_costs)
                
                st.download_button(
                    label="📥 Download Excel",
                    data=excel_data,
                    file_name=f"GenAI_Estimation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                    type="primary"
                )
            
            elif export_format == "CSV (Summary)":
                # Generate summary CSV
                import pandas as pd
                
                summary_data = {
                    'Metric': ['Total Delivery', 'Annual License', 'Annual Infrastructure', 'Annual LLM', 'Annual Support', 'Total Annual Run', 'Total Program'],
                    'Cost (£)': [
                        total_costs['total_delivery'],
                        total_costs['annual_license'],
                        total_costs['annual_infrastructure'],
                        total_costs['annual_llm'],
                        total_costs['annual_support'],
                        total_costs['annual_run_cost'],
                        total_costs['total_cost']
                    ]
                }
                
                df = pd.DataFrame(summary_data)
                csv_data = df.to_csv(index=False)
                
                st.download_button(
                    label="📥 Download CSV",
                    data=csv_data,
                    file_name=f"GenAI_Summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True,
                    type="primary"
                )
            
            elif export_format == "JSON (Config)":
                # Export current configuration
                import json
                
                config_export = {
                    'timestamp': datetime.now().isoformat(),
                    'scaling_factors': {
                        'active_users': scaling.active_users,
                        'requests_per_month': scaling.requests_per_month,
                        'document_corpus_gb': scaling.document_corpus_gb,
                        'documents_per_day': scaling.documents_per_day,
                        'avg_prompt_tokens': scaling.avg_prompt_tokens,
                        'avg_completion_tokens': scaling.avg_completion_tokens,
                        'agent_workflows_per_month': scaling.agent_workflows_per_month
                    },
                    'capability_selections': {
                        str(cap_id): {
                            'included': session_state.capability_included.get(cap_id, True),
                            'option': session_state.capability_options.get(cap_id, ImplementationOption.BALANCED).value
                        }
                        for cap_id in [c.id for c in session_state.capabilities]
                    },
                    'phases_included': {
                        phase.value: session_state.phase_included.get(phase, True)
                        for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]
                    }
                }
                
                json_data = json.dumps(config_export, indent=2)
                
                st.download_button(
                    label="📥 Download JSON",
                    data=json_data,
                    file_name=f"GenAI_Config_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json",
                    use_container_width=True,
                    type="primary"
                )
        
        except Exception as e:
            st.error(f"⚠️ Export error: {str(e)}")
        
        st.divider()
        # Quick stats
        st.markdown("### Quick Stats")
        
        total_costs = calculate_total_costs()
        st.metric("Total Program Cost", f"£{total_costs['total_cost']:,.0f}")
        st.metric("Delivery Cost", f"£{total_costs['total_delivery']:,.0f}")
        st.metric("Annual Run Cost", f"£{total_costs['annual_run_cost']:,.0f}")
        st.metric("Capabilities", f"{len(total_costs['included_capabilities'])}/{len(st.session_state.capabilities)}")


# ============================================================================
# NAVIGATION BUTTONS
# ============================================================================

def render_navigation_buttons():
    """Render Previous/Next navigation buttons at bottom of tab"""
    max_tab = 4 + len(st.session_state.capabilities) + 3  # Setup + capabilities + phase summaries + totals
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.session_state.current_tab > 0:
            if st.button("⬅️ Previous", use_container_width=True):
                previous_tab()
    
    with col2:
        st.markdown(f"<center>Tab {st.session_state.current_tab + 1} of {max_tab + 1}</center>", unsafe_allow_html=True)
    
    with col3:
        if st.session_state.current_tab < max_tab:
            if st.button("Next ➡️", use_container_width=True):
                next_tab()


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application entry point"""
    
    # Initialize session state
    initialize_session_state()
    add_branding()
    # Add custom CSS for fixed panel
    add_custom_css()
    
    # Render sidebar navigation
    render_sidebar()
    
    # Get current tab
    current_tab = st.session_state.current_tab
    
    # Calculate tab indices
    num_capabilities = len(st.session_state.capabilities)
    first_cap_tab = 4
    last_cap_tab = first_cap_tab + num_capabilities - 1
    phase1_summary_tab = last_cap_tab + 1
    phase2_summary_tab = phase1_summary_tab + 1
    phase3_summary_tab = phase2_summary_tab + 1
    totals_tab = phase3_summary_tab + 1
    
    # Tab routing
    if current_tab == 0:
        render_tab_0_program_description()
    
    elif current_tab == 1:
        render_tab_1_scaling_factors()
    
    elif current_tab == 2:
        render_tab_2_pricing_factors()
    
    elif current_tab == 3:
        render_tab_3_scope()
    
    # Capability tabs
    elif first_cap_tab <= current_tab <= last_cap_tab:
        capability_id = current_tab - first_cap_tab + 1
        capability = next((c for c in st.session_state.capabilities if c.id == capability_id), None)
        if capability:
            render_capability_tab(capability)
        else:
            st.error(f"Capability {capability_id} not found")
    
    # Phase summary tabs
    elif current_tab == phase1_summary_tab:
        render_phase_summary_tab(Phase.PHASE_1)
    
    elif current_tab == phase2_summary_tab:
        render_phase_summary_tab(Phase.PHASE_2)
    
    elif current_tab == phase3_summary_tab:
        render_phase_summary_tab(Phase.PHASE_3)
    
    # Totals tab
    elif current_tab == totals_tab:
        render_tab_totals()
    
    else:
        st.error("Invalid tab index")
    
    # Render navigation buttons at bottom
    st.divider()
    render_navigation_buttons()
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<center><small>GenAI Foundational Components Estimator v2.0 (JSON-Driven) | "
        "GenAI Architecture Team | 2025</small></center>",
        unsafe_allow_html=True
    )


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    main()