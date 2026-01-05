# File 4: app.py (Complete - Part 1 of 3)

"""
GenAI Foundational Components - Streamlit Estimation Tool
=========================================================
Main application file providing interactive estimation interface.

Features:
- Multi-tab navigation for 26 sections
- Include/exclude checkboxes for capabilities
- Three implementation options per capability
- Real-time cost calculations
- Excel export functionality
- Phase-based breakdown

Author: GenAI Architecture Team
Version: 1.0
Last Updated: 2025
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import io
import xlsxwriter

# Import estimation profile module
# Import estimation profile module
from estimation_profile import (
    Capability, ImplementationOption, Phase, Complexity,
    ScalingFactors, InfrastructurePricing, LLMPricing, OverheadPricing,
    ROLES, get_all_capabilities, calculate_llm_costs, calculate_infrastructure_costs,
    DEFAULT_SCALING, DEFAULT_INFRA_PRICING, DEFAULT_LLM_PRICING, DEFAULT_OVERHEAD_PRICING,
    BLENDED_DAY_RATE,
    ImplementationDetails  # Add this line
)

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
    
    # Scaling factors
    if 'scaling_factors' not in st.session_state:
        st.session_state.scaling_factors = DEFAULT_SCALING
    
    # Pricing factors
    if 'infra_pricing' not in st.session_state:
        st.session_state.infra_pricing = DEFAULT_INFRA_PRICING
    
    if 'llm_pricing' not in st.session_state:
        st.session_state.llm_pricing = DEFAULT_LLM_PRICING
    
    if 'overhead_pricing' not in st.session_state:
        st.session_state.overhead_pricing = DEFAULT_OVERHEAD_PRICING
    
    # Capability selections
    if 'capabilities' not in st.session_state:
        st.session_state.capabilities = get_all_capabilities()
    
    # Capability inclusion flags (all enabled by default)
    if 'capability_included' not in st.session_state:
        st.session_state.capability_included = {
            cap.id: True for cap in get_all_capabilities()
        }
    
    # Selected implementation options (all balanced by default)
    if 'capability_options' not in st.session_state:
        st.session_state.capability_options = {
            cap.id: ImplementationOption.BALANCED for cap in get_all_capabilities()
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

# ============================================================================
# NAVIGATION FUNCTIONS
# ============================================================================

def navigate_to_tab(tab_index: int):
    """Navigate to a specific tab by index"""
    st.session_state.current_tab = tab_index
    st.rerun()

def next_tab():
    """Navigate to next tab"""
    if st.session_state.current_tab < 25:  # 26 tabs total (0-25)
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
    overhead_pricing: OverheadPricing
) -> Dict[str, float]:
    """
    Calculate all costs for a single capability.
    
    Args:
        capability: Capability object
        option: Selected implementation option
        overhead_pricing: OverheadPricing object
    
    Returns:
        Dictionary with cost breakdown
    """
    impl = capability.get_option(option)
    
    # Base delivery effort cost
    delivery_cost = impl.total_effort_cost_gbp()
    
    # Platform overheads
    # Integration testing (based on complexity)
    if impl.complexity == Complexity.SIMPLE:
        integration_testing_days = overhead_pricing.integration_testing_simple
    elif impl.complexity == Complexity.MEDIUM:
        integration_testing_days = overhead_pricing.integration_testing_medium
    else:
        integration_testing_days = overhead_pricing.integration_testing_complex
    
    # Platform integration (based on complexity)
    if impl.complexity == Complexity.SIMPLE:
        platform_integration_days = overhead_pricing.platform_integration_simple
    elif impl.complexity == Complexity.MEDIUM:
        platform_integration_days = overhead_pricing.platform_integration_medium
    else:
        platform_integration_days = overhead_pricing.platform_integration_complex
    
    # Production acceptance (fixed)
    production_acceptance_days = overhead_pricing.production_acceptance_days
    
    # Calculate overhead costs (using blended rate)
    integration_testing_cost = integration_testing_days * BLENDED_DAY_RATE
    platform_integration_cost = platform_integration_days * BLENDED_DAY_RATE
    production_acceptance_cost = production_acceptance_days * BLENDED_DAY_RATE
    
    total_overhead_cost = (
        integration_testing_cost +
        platform_integration_cost +
        production_acceptance_cost
    )
    
    # Total delivery cost
    total_delivery_cost = delivery_cost + total_overhead_cost
    
    # Annual recurring costs
    annual_license = impl.annual_license_gbp
    annual_infrastructure = impl.annual_infra_gbp()
    
    return {
        'base_delivery_cost': delivery_cost,
        'integration_testing_cost': integration_testing_cost,
        'platform_integration_cost': platform_integration_cost,
        'production_acceptance_cost': production_acceptance_cost,
        'total_overhead_cost': total_overhead_cost,
        'total_delivery_cost': total_delivery_cost,
        'annual_license': annual_license,
        'annual_infrastructure': annual_infrastructure,
        'effort_days': impl.effort_days,
        'integration_testing_days': integration_testing_days,
        'platform_integration_days': platform_integration_days,
        'production_acceptance_days': production_acceptance_days,
        'total_effort_days': impl.effort_days + integration_testing_days + platform_integration_days + production_acceptance_days
    }

def calculate_phase_costs(
    phase: Phase,
    capabilities: List[Capability],
    capability_included: Dict[int, bool],
    capability_options: Dict[int, ImplementationOption],
    overhead_pricing: OverheadPricing
) -> Dict[str, float]:
    """
    Calculate total costs for a phase including phase-level overheads.
    
    Args:
        phase: Phase enum
        capabilities: List of all capabilities
        capability_included: Dict of capability inclusion flags
        capability_options: Dict of selected options per capability
        overhead_pricing: OverheadPricing object
    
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
        costs = calculate_capability_costs(cap, option, overhead_pricing)
        
        total_delivery += costs['total_delivery_cost']
        total_license += costs['annual_license']
        total_infrastructure += costs['annual_infrastructure']
        total_effort_days += costs['total_effort_days']
    
    # Phase-level overheads (person-days)
    
    # Infrastructure setup (Phase 1 only)
    infrastructure_setup_cost = 0
    infrastructure_setup_days = 0
    if phase == Phase.PHASE_1:
        infrastructure_setup_days = overhead_pricing.infrastructure_setup_days
        infrastructure_setup_cost = infrastructure_setup_days * BLENDED_DAY_RATE
    
    # LLM provisioning (all phases)
    llm_provisioning_days = overhead_pricing.llm_provisioning_days
    llm_provisioning_cost = llm_provisioning_days * BLENDED_DAY_RATE
    
    # Performance testing (varies by phase)
    if phase == Phase.PHASE_1:
        perf_testing_days = overhead_pricing.performance_testing_phase1
    elif phase == Phase.PHASE_2:
        perf_testing_days = overhead_pricing.performance_testing_phase2
    else:
        perf_testing_days = overhead_pricing.performance_testing_phase3
    
    perf_testing_cost = perf_testing_days * BLENDED_DAY_RATE
    
    # Security assessment (all phases)
    security_assessment_days = overhead_pricing.security_assessment_days
    security_assessment_cost = security_assessment_days * BLENDED_DAY_RATE
    
    # Compliance documentation (Phase 1 only)
    compliance_cost = 0
    compliance_days = 0
    if phase == Phase.PHASE_1:
        compliance_days = overhead_pricing.compliance_documentation_days
        compliance_cost = compliance_days * BLENDED_DAY_RATE
    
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
    
    # Support & maintenance (20% of delivery, starts after phase completion)
    support_maintenance_annual = total_phase_delivery * overhead_pricing.support_maintenance_pct
    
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

def calculate_total_costs() -> Dict[str, any]:
    """
    Calculate total program costs across all phases.
    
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
                st.session_state.overhead_pricing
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
    
    # Calculate LLM costs for each year
    llm_costs_year1 = calculate_llm_costs(
        st.session_state.scaling_factors,
        st.session_state.llm_pricing,
        1
    )
    llm_costs_year2 = calculate_llm_costs(
        st.session_state.scaling_factors,
        st.session_state.llm_pricing,
        2
    )
    llm_costs_year3 = calculate_llm_costs(
        st.session_state.scaling_factors,
        st.session_state.llm_pricing,
        3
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
    
    # Annual costs by year (cumulative licensing and infrastructure)
    # Year 1: Phase 1 only
    year1_license = phase_costs[Phase.PHASE_1]['annual_license']
    year1_infrastructure = phase_costs[Phase.PHASE_1]['annual_infrastructure']
    
    # Year 2: Phase 1 + Phase 2
    year2_license = phase_costs[Phase.PHASE_1]['annual_license'] + phase_costs[Phase.PHASE_2]['annual_license']
    year2_infrastructure = phase_costs[Phase.PHASE_1]['annual_infrastructure'] + phase_costs[Phase.PHASE_2]['annual_infrastructure']
    
    # Year 3: All phases (steady state)
    year3_license = sum(phase_costs[phase]['annual_license'] for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3])
    year3_infrastructure = sum(phase_costs[phase]['annual_infrastructure'] for phase in [Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3])
    
    # Support & maintenance by year (cumulative)
    year1_support = 0  # No support in Year 1 (still building)
    year2_support = phase_costs[Phase.PHASE_1]['support_maintenance_annual']  # Phase 1 complete
    year3_support = phase_costs[Phase.PHASE_1]['support_maintenance_annual'] + phase_costs[Phase.PHASE_2]['support_maintenance_annual']  # Phase 1 + 2 complete
    
    # 3-year TCO calculation
    year1_costs = (
        phase_costs[Phase.PHASE_1]['total_phase_delivery'] +
        year1_license +
        year1_infrastructure +
        llm_costs_year1['annual_cost'] +
        year1_support
    )
    
    year2_costs = (
        phase_costs[Phase.PHASE_2]['total_phase_delivery'] +
        year2_license +
        year2_infrastructure +
        llm_costs_year2['annual_cost'] +
        year2_support
    )
    
    year3_costs = (
        phase_costs[Phase.PHASE_3]['total_phase_delivery'] +
        year3_license +
        year3_infrastructure +
        llm_costs_year3['annual_cost'] +
        year3_support
    )
    
    three_year_tco = year1_costs + year2_costs + year3_costs
    
    return {
        'phase_costs': phase_costs,
        'llm_costs_year1': llm_costs_year1,
        'llm_costs_year2': llm_costs_year2,
        'llm_costs_year3': llm_costs_year3,
        'total_delivery': total_delivery,
        'total_effort_days': total_effort_days,
        'year1_license': year1_license,
        'year2_license': year2_license,
        'year3_license': year3_license,
        'year1_infrastructure': year1_infrastructure,
        'year2_infrastructure': year2_infrastructure,
        'year3_infrastructure': year3_infrastructure,
        'year1_support': year1_support,
        'year2_support': year2_support,
        'year3_support': year3_support,
        'year1_costs': year1_costs,
        'year2_costs': year2_costs,
        'year3_costs': year3_costs,
        'three_year_tco': three_year_tco,
        'included_capabilities': included_capabilities
    }

# ============================================================================
# TAB RENDERING FUNCTIONS
# ============================================================================

def render_tab_0_program_description():
    """Tab 0: Program Description"""
    st.title("🤖 GenAI Foundational Components - Estimation Tool")
    
    st.markdown("""
    ## Program Overview
    
    This estimation tool helps you plan and budget for a production-grade GenAI platform 
    with 17 foundational capabilities delivered across 3 phases.
    
    ### Program Structure
    
    **Phase 1 (Months 1-6): Core RAG Infrastructure**
    - RAG Pipeline Orchestration
    - Document Ingestion & Chunking
    - Vector Database + Index
    - Embedding Service
    - Model Selection Gateway
    - Prompt Library
    
    **Phase 2 (Months 7-12): Advanced Capabilities**
    - Reranker
    - Agent Framework
    - Knowledge Graph
    - Control, Observability & Monitoring
    - Prompt/Response Caching
    
    **Phase 3 (Months 13-18): Next-Generation Features**
    - Enhanced Agent Orchestration
    - Advanced GraphRAG
    - Continuous Learning & Optimization
    - Semantic BI Layer
    - Autonomous Multiagent Systems
    - Budget Guardrails + Alerts
    
    ### Key Features
    
    - ✅ **Three Implementation Options**: Choose between Cheapest, Balanced, or Best-in-Class for each capability
    - ✅ **Flexible Scope**: Include/exclude capabilities and phases as needed
    - ✅ **Real-time Calculations**: See cost impact immediately
    - ✅ **Excel Export**: Generate detailed spreadsheet with all calculations
    - ✅ **GCP-Aligned**: Prioritizes approved GCP technologies
    
    ### Technology Approach
    
    The platform prioritizes **GCP-approved technologies** including:
    - Cloud Composer (Airflow)
    - Vertex AI
    - BigQuery Vector Search
    - Cloud Dataflow & Dataproc
    - Memorystore for Redis
    
    Where approved technologies are unavailable, **OSS recommendations** are provided 
    (e.g., LangChain, Neo4j, Unstructured.io).
    
    ### Cost Categories
    
    1. **Delivery Effort**: One-time development costs
    2. **Licensing**: Annual software licenses
    3. **Infrastructure**: Cloud hosting costs (compute, storage, networking)
    4. **LLM API**: Token consumption costs
    5. **Support & Maintenance**: 20% of delivery cost annually
    
    ### How to Use This Tool
    
    1. **Review Scaling Factors** (Tab 1): Adjust user volumes, data sizes, request rates
    2. **Review Pricing Factors** (Tab 2): Validate day rates and unit costs
    3. **Configure Scope** (Tab 3): Select cost types and phases to include
    4. **Configure Capabilities** (Tabs 4-20): Select implementation options
    5. **Review Phase Summaries** (Tabs 21-23): See phase-level costs
    6. **Review Totals** (Tab 24): See 3-year TCO
    7. **Export to Excel**: Generate detailed spreadsheet
    
    ---
    
    **Version**: 1.0  
    **Last Updated**: 2025  
    **Prepared By**: GenAI Architecture Team
    """)
    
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
            "Year 3 Annual Run Cost",
            f"£{total_costs['year3_costs'] - total_costs['phase_costs'][Phase.PHASE_3]['total_phase_delivery']:,.0f}",
            help="Steady-state annual operating costs"
        )
    
    with col3:
        st.metric(
            "3-Year TCO",
            f"£{total_costs['three_year_tco']:,.0f}",
            help="Total cost of ownership over 3 years"
        )
    
    with col4:
        st.metric(
            "Included Capabilities",
            f"{len(total_costs['included_capabilities'])} / 17",
            help="Number of capabilities included in estimate"
        )

def render_tab_1_scaling_factors():
    """Tab 1: Scaling Factors (Input Parameters)"""
    st.title("📊 Scaling Factors")
    
    st.markdown("""
    These parameters drive infrastructure sizing, API costs, and complexity.
    Adjust based on your expected usage patterns.
    """)
    
    # Create a copy of scaling factors for editing
    scaling = st.session_state.scaling_factors
    
    # User and Request Volumes
    st.subheader("👥 User and Request Volumes")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Year 1**")
        scaling.active_users_year1 = st.number_input(
            "Active Users",
            value=scaling.active_users_year1,
            min_value=0,
            step=1000,
            key="users_y1",
            help="Concurrent platform users"
        )
        scaling.requests_per_month_year1 = st.number_input(
            "Requests/Month",
            value=scaling.requests_per_month_year1,
            min_value=0,
            step=100000,
            key="requests_y1",
            help="API calls to GenAI services"
        )
    
    with col2:
        st.markdown("**Year 2**")
        scaling.active_users_year2 = st.number_input(
            "Active Users",
            value=scaling.active_users_year2,
            min_value=0,
            step=1000,
            key="users_y2"
        )
        scaling.requests_per_month_year2 = st.number_input(
            "Requests/Month",
            value=scaling.requests_per_month_year2,
            min_value=0,
            step=100000,
            key="requests_y2"
        )
    
    with col3:
        st.markdown("**Year 3**")
        scaling.active_users_year3 = st.number_input(
            "Active Users",
            value=scaling.active_users_year3,
            min_value=0,
            step=1000,
            key="users_y3"
        )
        scaling.requests_per_month_year3 = st.number_input(
            "Requests/Month",
            value=scaling.requests_per_month_year3,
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
        scaling.document_corpus_gb_year1 = st.number_input(
            "Document Corpus (GB)",
            value=scaling.document_corpus_gb_year1,
            min_value=0,
            step=100,
            key="corpus_y1",
            help="Total indexed content"
        )
        scaling.documents_ingested_per_day_year1 = st.number_input(
            "Documents Ingested/Day",
            value=scaling.documents_ingested_per_day_year1,
            min_value=0,
            step=1000,
            key="ingested_y1",
            help="New content processing rate"
        )
    
    with col2:
        st.markdown("**Year 2**")
        scaling.document_corpus_gb_year2 = st.number_input(
            "Document Corpus (GB)",
            value=scaling.document_corpus_gb_year2,
            min_value=0,
            step=100,
            key="corpus_y2"
        )
        scaling.documents_ingested_per_day_year2 = st.number_input(
            "Documents Ingested/Day",
            value=scaling.documents_ingested_per_day_year2,
            min_value=0,
            step=1000,
            key="ingested_y2"
        )
    
    with col3:
        st.markdown("**Year 3**")
        scaling.document_corpus_gb_year3 = st.number_input(
            "Document Corpus (GB)",
            value=scaling.document_corpus_gb_year3,
            min_value=0,
            step=100,
            key="corpus_y3"
        )
        scaling.documents_ingested_per_day_year3 = st.number_input(
            "Documents Ingested/Day",
            value=scaling.documents_ingested_per_day_year3,
            min_value=0,
            step=1000,
            key="ingested_y3"
        )
    
    st.divider()
    
    # Technical Parameters
    st.subheader("⚙️ Technical Parameters")
    
    col1, col2 = st.columns(2)
    
    with col1:
        scaling.vector_dimensions = st.number_input(
            "Vector Dimensions",
            value=scaling.vector_dimensions,
            min_value=128,
            max_value=4096,
            step=128,
            help="Embedding model size (e.g., 1536 for OpenAI, 768 for BERT)"
        )
        
        st.markdown("**Average Vectors Retrieved per Query**")
        col1a, col1b, col1c = st.columns(3)
        with col1a:
            scaling.avg_vectors_per_query_year1 = st.number_input(
                "Year 1", value=scaling.avg_vectors_per_query_year1, min_value=1, key="vectors_y1"
            )
        with col1b:
            scaling.avg_vectors_per_query_year2 = st.number_input(
                "Year 2", value=scaling.avg_vectors_per_query_year2, min_value=1, key="vectors_y2"
            )
        with col1c:
            scaling.avg_vectors_per_query_year3 = st.number_input(
                "Year 3", value=scaling.avg_vectors_per_query_year3, min_value=1, key="vectors_y3"
            )
    
    with col2:
        st.markdown("**Complex Query Percentage**")
        col2a, col2b, col2c = st.columns(3)
        with col2a:
            scaling.complex_query_pct_year1 = st.slider(
                "Year 1", 0.0, 1.0, scaling.complex_query_pct_year1, 0.05, key="complex_y1",
                help="% of queries requiring multi-hop reasoning"
            )
        with col2b:
            scaling.complex_query_pct_year2 = st.slider(
                "Year 2", 0.0, 1.0, scaling.complex_query_pct_year2, 0.05, key="complex_y2"
            )
        with col2c:
            scaling.complex_query_pct_year3 = st.slider(
                "Year 3", 0.0, 1.0, scaling.complex_query_pct_year3, 0.05, key="complex_y3"
            )
    
    st.divider()
    
    # Agent and Workflow Parameters
    st.subheader("🤖 Agent and Workflow Parameters")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Year 1**")
        scaling.agent_workflows_per_month_year1 = st.number_input(
            "Agent Workflows/Month",
            value=scaling.agent_workflows_per_month_year1,
            min_value=0,
            step=10000,
            key="agent_y1",
            help="Autonomous task executions"
        )
        scaling.knowledge_graph_nodes_year1 = st.number_input(
            "Knowledge Graph Nodes",
            value=scaling.knowledge_graph_nodes_year1,
            min_value=0,
            step=10000,
            key="kg_y1",
            help="Entities in graph store"
        )
    
    with col2:
        st.markdown("**Year 2**")
        scaling.agent_workflows_per_month_year2 = st.number_input(
            "Agent Workflows/Month",
            value=scaling.agent_workflows_per_month_year2,
            min_value=0,
            step=10000,
            key="agent_y2"
        )
        scaling.knowledge_graph_nodes_year2 = st.number_input(
            "Knowledge Graph Nodes",
            value=scaling.knowledge_graph_nodes_year2,
            min_value=0,
            step=10000,
            key="kg_y2"
        )
    
    with col3:
        st.markdown("**Year 3**")
        scaling.agent_workflows_per_month_year3 = st.number_input(
            "Agent Workflows/Month",
            value=scaling.agent_workflows_per_month_year3,
            min_value=0,
            step=10000,
            key="agent_y3"
        )
        scaling.knowledge_graph_nodes_year3 = st.number_input(
            "Knowledge Graph Nodes",
            value=scaling.knowledge_graph_nodes_year3,
            min_value=0,
            step=10000,
            key="kg_y3"
        )
    
    st.divider()
    
    # Token Usage
    st.subheader("🎯 Token Usage")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Year 1**")
        scaling.avg_prompt_tokens_year1 = st.number_input(
            "Avg Prompt Tokens",
            value=scaling.avg_prompt_tokens_year1,
            min_value=0,
            step=100,
            key="prompt_y1",
            help="Context window usage"
        )
        scaling.avg_completion_tokens_year1 = st.number_input(
            "Avg Completion Tokens",
            value=scaling.avg_completion_tokens_year1,
            min_value=0,
            step=50,
            key="completion_y1",
            help="Generated response length"
        )
    
    with col2:
        st.markdown("**Year 2**")
        scaling.avg_prompt_tokens_year2 = st.number_input(
            "Avg Prompt Tokens",
            value=scaling.avg_prompt_tokens_year2,
            min_value=0,
            step=100,
            key="prompt_y2"
        )
        scaling.avg_completion_tokens_year2 = st.number_input(
            "Avg Completion Tokens",
            value=scaling.avg_completion_tokens_year2,
            min_value=0,
            step=50,
            key="completion_y2"
        )
    
    with col3:
        st.markdown("**Year 3**")
        scaling.avg_prompt_tokens_year3 = st.number_input(
            "Avg Prompt Tokens",
            value=scaling.avg_prompt_tokens_year3,
            min_value=0,
            step=100,
            key="prompt_y3"
        )
        scaling.avg_completion_tokens_year3 = st.number_input(
            "Avg Completion Tokens",
            value=scaling.avg_completion_tokens_year3,
            min_value=0,
            step=50,
            key="completion_y3"
        )
    
    # Save button
    if st.button("💾 Save Scaling Factors", type="primary"):
        st.session_state.scaling_factors = scaling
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
    for role_name, role in ROLES.items():
        roles_data.append({
            'Role': role_name,
            'Day Rate (£)': f"£{role.day_rate_gbp:,.0f}",
            'Annual Rate (£)': f"£{role.annual_rate_gbp:,.0f}",
            'Description': role.description
        })
    
    roles_df = pd.DataFrame(roles_data)
    st.dataframe(roles_df, use_container_width=True, hide_index=True)
    
    st.info("💡 Blended rate used for overhead calculations: £800/day")
    
    st.divider()
    
    # Infrastructure Pricing
    st.subheader("☁️ Infrastructure Unit Costs (Monthly)")
    
    infra = st.session_state.infra_pricing  # NOW this is inside the function
    
    col1, col2 = st.columns(2)
    
    with col1:
        infra.compute_vcpu_hour_gbp = st.number_input(
            "Compute (vCPU-hour)",
            value=float(infra.compute_vcpu_hour_gbp),
            min_value=0.0,
            step=0.01,
            format="%.3f",
            help="Cost per vCPU hour"
        )
        infra.gpu_a100_hour_gbp = st.number_input(
            "GPU (A100-hour)",
            value=float(infra.gpu_a100_hour_gbp),
            min_value=0.0,
            step=0.1,
            format="%.2f",
            help="Cost per A100 GPU hour"
        )
        infra.storage_gb_month_gbp = st.number_input(
            "Storage (GB/month)",
            value=float(infra.storage_gb_month_gbp),
            min_value=0.0,
            step=0.01,
            format="%.3f",
            help="Cost per GB storage per month"
        )
    
    with col2:
        infra.vector_db_gb_month_gbp = st.number_input(
            "Vector DB (GB/month)",
            value=float(infra.vector_db_gb_month_gbp),
            min_value=0.0,
            step=0.01,
            format="%.2f",
            help="Cost per GB vector storage per month"
        )
        infra.network_gb_egress_gbp = st.number_input(
            "Network (GB egress)",
            value=float(infra.network_gb_egress_gbp),
            min_value=0.0,
            step=0.01,
            format="%.3f",
            help="Cost per GB network egress"
        )
        infra.managed_service_baseline_gbp = st.number_input(
            "Managed Service Baseline",
            value=float(infra.managed_service_baseline_gbp),
            min_value=0.0,
            step=100.0,
            format="%.0f",
            help="Base cost per managed service per month"
        )
    
    st.divider()
    
    # LLM Pricing
    st.subheader("🧠 LLM API Costs (per 1M tokens, GBP)")
    
    llm = st.session_state.llm_pricing
    
    st.markdown("**GPT Models**")
    col1, col2 = st.columns(2)
    with col1:
        llm.gpt4_turbo_input = st.number_input(
            "GPT-4 Turbo Input", 
            value=float(llm.gpt4_turbo_input), 
            min_value=0.0, 
            step=0.1, 
            key="gpt4_in"
        )
        llm.gpt35_turbo_input = st.number_input(
            "GPT-3.5 Turbo Input", 
            value=float(llm.gpt35_turbo_input), 
            min_value=0.0, 
            step=0.1, 
            key="gpt35_in"
        )
    with col2:
        llm.gpt4_turbo_output = st.number_input(
            "GPT-4 Turbo Output", 
            value=float(llm.gpt4_turbo_output), 
            min_value=0.0, 
            step=0.1, 
            key="gpt4_out"
        )
        llm.gpt35_turbo_output = st.number_input(
            "GPT-3.5 Turbo Output", 
            value=float(llm.gpt35_turbo_output), 
            min_value=0.0, 
            step=0.1, 
            key="gpt35_out"
        )
    
    st.markdown("**Claude Models**")
    col1, col2 = st.columns(2)
    with col1:
        llm.claude3_opus_input = st.number_input(
            "Claude 3 Opus Input", 
            value=float(llm.claude3_opus_input), 
            min_value=0.0, 
            step=0.1, 
            key="opus_in"
        )
        llm.claude3_sonnet_input = st.number_input(
            "Claude 3 Sonnet Input", 
            value=float(llm.claude3_sonnet_input), 
            min_value=0.0, 
            step=0.1, 
            key="sonnet_in"
        )
    with col2:
        llm.claude3_opus_output = st.number_input(
            "Claude 3 Opus Output", 
            value=float(llm.claude3_opus_output), 
            min_value=0.0, 
            step=0.1, 
            key="opus_out"
        )
        llm.claude3_sonnet_output = st.number_input(
            "Claude 3 Sonnet Output", 
            value=float(llm.claude3_sonnet_output), 
            min_value=0.0, 
            step=0.1, 
            key="sonnet_out"
        )
    
    st.markdown("**Open Source Models**")
    col1, col2 = st.columns(2)
    with col1:
        llm.llama3_70b_input = st.number_input(
            "Llama 3 70B Input", 
            value=float(llm.llama3_70b_input), 
            min_value=0.0, 
            step=0.1, 
            key="llama_in"
        )
    with col2:
        llm.llama3_70b_output = st.number_input(
            "Llama 3 70B Output", 
            value=float(llm.llama3_70b_output), 
            min_value=0.0, 
            step=0.1, 
            key="llama_out"
        )
    
    st.markdown("**Default Model for Calculations**")
    col1, col2 = st.columns(2)
    with col1:
        llm.default_input = st.number_input(
            "Default Input (Sonnet)", 
            value=float(llm.default_input), 
            min_value=0.0, 
            step=0.1, 
            key="default_in"
        )
    with col2:
        llm.default_output = st.number_input(
            "Default Output (Sonnet)", 
            value=float(llm.default_output), 
            min_value=0.0, 
            step=0.1, 
            key="default_out"
        )
    
    st.divider()
    
    # Overhead Pricing
    st.subheader("⚙️ Project Overheads (Person-Days)")
    
    overhead = st.session_state.overhead_pricing
    
    st.markdown("**One-Time Setup Costs**")
    col1, col2 = st.columns(2)
    with col1:
        overhead.infrastructure_setup_days = st.number_input(
            "Infrastructure Setup", 
            value=int(overhead.infrastructure_setup_days), 
            min_value=0, 
            step=1,
            help="GCP project setup, Kubernetes, networking, CI/CD"
        )
        overhead.llm_provisioning_days = st.number_input(
            "LLM Provisioning", 
            value=int(overhead.llm_provisioning_days), 
            min_value=0, 
            step=1,
            help="API enablement, model access, quota configuration"
        )
    with col2:
        overhead.security_assessment_days = st.number_input(
            "Security Assessment", 
            value=int(overhead.security_assessment_days), 
            min_value=0, 
            step=1,
            help="Security review, penetration testing"
        )
        overhead.compliance_documentation_days = st.number_input(
            "Compliance Documentation", 
            value=int(overhead.compliance_documentation_days), 
            min_value=0, 
            step=1,
            help="Data privacy, AI governance, audit trails"
        )
    
    st.markdown("**Per-Capability Overheads**")
    col1, col2, col3 = st.columns(3)
    with col1:
        overhead.integration_testing_simple = st.number_input(
            "Integration Testing (Simple)", 
            value=int(overhead.integration_testing_simple), 
            min_value=0, 
            step=1
        )
    with col2:
        overhead.integration_testing_medium = st.number_input(
            "Integration Testing (Medium)", 
            value=int(overhead.integration_testing_medium), 
            min_value=0, 
            step=1
        )
    with col3:
        overhead.integration_testing_complex = st.number_input(
            "Integration Testing (Complex)", 
            value=int(overhead.integration_testing_complex), 
            min_value=0, 
            step=1
        )
    
    overhead.production_acceptance_days = st.number_input(
        "Production Acceptance (all capabilities)", 
        value=int(overhead.production_acceptance_days), 
        min_value=0, 
        step=1,
        help="Deployment documentation, change requests, validation"
    )
    
    col1, col2, col3 = st.columns(3)
    with col1:
        overhead.platform_integration_simple = st.number_input(
            "Platform Integration (Simple)", 
            value=int(overhead.platform_integration_simple), 
            min_value=0, 
            step=1
        )
    with col2:
        overhead.platform_integration_medium = st.number_input(
            "Platform Integration (Medium)", 
            value=int(overhead.platform_integration_medium), 
            min_value=0, 
            step=1
        )
    with col3:
        overhead.platform_integration_complex = st.number_input(
            "Platform Integration (Complex)", 
            value=int(overhead.platform_integration_complex), 
            min_value=0, 
            step=1
        )
    
    st.markdown("**Per-Phase Overheads**")
    col1, col2, col3 = st.columns(3)
    with col1:
        overhead.performance_testing_phase1 = st.number_input(
            "Performance Testing (Phase 1)", 
            value=int(overhead.performance_testing_phase1), 
            min_value=0, 
            step=1
        )
    with col2:
        overhead.performance_testing_phase2 = st.number_input(
            "Performance Testing (Phase 2)", 
            value=int(overhead.performance_testing_phase2), 
            min_value=0, 
            step=1
        )
    with col3:
        overhead.performance_testing_phase3 = st.number_input(
            "Performance Testing (Phase 3)", 
            value=int(overhead.performance_testing_phase3), 
            min_value=0, 
            step=1
        )
    
    st.markdown("**Support & Maintenance**")
    overhead.support_maintenance_pct = st.slider(
        "Support & Maintenance (% of delivery cost)",
        0.0, 
        0.5, 
        float(overhead.support_maintenance_pct), 
        0.05,
        help="Annual support cost as percentage of delivery cost"
    )
    
    # Save button
    if st.button("💾 Save Pricing Factors", type="primary"):
        st.session_state.infra_pricing = infra
        st.session_state.llm_pricing = llm
        st.session_state.overhead_pricing = overhead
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
            help="20% of delivery cost annually"
        )
    
    st.divider()
    
    # Phase inclusion
    st.subheader("Phases")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.session_state.phase_included[Phase.PHASE_1] = st.checkbox(
            "Phase 1: Core RAG (Months 1-6)",
            value=st.session_state.phase_included[Phase.PHASE_1],
            help="6 capabilities: Orchestration, Ingestion, Vector DB, Embeddings, Gateway, Prompts"
        )
    
    with col2:
        st.session_state.phase_included[Phase.PHASE_2] = st.checkbox(
            "Phase 2: Advanced (Months 7-12)",
            value=st.session_state.phase_included[Phase.PHASE_2],
            help="5 capabilities: Reranker, Agents, Knowledge Graph, Observability, Caching"
        )
    
    with col3:
        st.session_state.phase_included[Phase.PHASE_3] = st.checkbox(
            "Phase 3: Next-Gen (Months 13-18)",
            value=st.session_state.phase_included[Phase.PHASE_3],
            help="6 capabilities: Enhanced Agents, GraphRAG, Continuous Learning, Semantic BI, Autonomous Agents, Budget Controls"
        )
    
    st.divider()
    
    # Capability inclusion summary
    st.subheader("Capabilities")
    
    st.markdown("Select individual capabilities in their respective tabs (Tabs 4-20)")
    
    # Show summary of included capabilities by phase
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
        render_implementation_option(capability, capability.option_a, option_choice == ImplementationOption.CHEAPEST)
    
    with tab_b:
        render_implementation_option(capability, capability.option_b, option_choice == ImplementationOption.BALANCED)
    
    with tab_c:
        render_implementation_option(capability, capability.option_c, option_choice == ImplementationOption.BEST_IN_CLASS)
    
    st.divider()
    
    # Technology Alignment
    st.markdown("### Technology Alignment")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if capability.approved_tech:
            st.success("**✅ Approved Technologies**")
            for tech in capability.approved_tech:
                st.markdown(f"- {tech}")
        else:
            st.warning("**⚠️ No approved technologies available**")
    
    with col2:
        if capability.tech_gaps:
            st.error("**❌ Technology Gaps**")
            for gap in capability.tech_gaps:
                st.markdown(f"- {gap}")
            
            if capability.oss_recommendations:
                st.info("**💡 OSS Recommendations**")
                for oss in capability.oss_recommendations:
                    st.markdown(f"- {oss}")
    
    # Scaling Impact
    if capability.scaling_notes:
        st.markdown("### Scaling Impact")
        st.info(capability.scaling_notes)
    
    # Cost Summary for Selected Option
    st.divider()
    st.markdown("### Cost Summary (Selected Option)")
    
    costs = calculate_capability_costs(
        capability,
        option_choice,
        st.session_state.overhead_pricing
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
        if role_name in ROLES:
            role = ROLES[role_name]
            cost = days * role.day_rate_gbp
            effort_data.append({
                'Role': role_name,
                'Days': days,
                'Day Rate (£)': f"£{role.day_rate_gbp:,.0f}",
                'Cost (£)': f"£{cost:,.0f}"
            })
    
    # Add overheads
    overhead_pricing = st.session_state.overhead_pricing
    
    if impl.complexity == Complexity.SIMPLE:
        integration_testing_days = overhead_pricing.integration_testing_simple
        platform_integration_days = overhead_pricing.platform_integration_simple
    elif impl.complexity == Complexity.MEDIUM:
        integration_testing_days = overhead_pricing.integration_testing_medium
        platform_integration_days = overhead_pricing.platform_integration_medium
    else:
        integration_testing_days = overhead_pricing.integration_testing_complex
        platform_integration_days = overhead_pricing.platform_integration_complex
    
    production_acceptance_days = overhead_pricing.production_acceptance_days
    
    effort_data.append({
        'Role': '--- Overheads ---',
        'Days': '',
        'Day Rate (£)': '',
        'Cost (£)': ''
    })
    
    effort_data.append({
        'Role': 'Integration Testing',
        'Days': integration_testing_days,
        'Day Rate (£)': f"£{BLENDED_DAY_RATE:,.0f}",
        'Cost (£)': f"£{integration_testing_days * BLENDED_DAY_RATE:,.0f}"
    })
    
    effort_data.append({
        'Role': 'Platform Integration',
        'Days': platform_integration_days,
        'Day Rate (£)': f"£{BLENDED_DAY_RATE:,.0f}",
        'Cost (£)': f"£{platform_integration_days * BLENDED_DAY_RATE:,.0f}"
    })
    
    effort_data.append({
        'Role': 'Production Acceptance',
        'Days': production_acceptance_days,
        'Day Rate (£)': f"£{BLENDED_DAY_RATE:,.0f}",
        'Cost (£)': f"£{production_acceptance_days * BLENDED_DAY_RATE:,.0f}"
    })
    
    # Total
    total_days = impl.effort_days + integration_testing_days + platform_integration_days + production_acceptance_days
    total_cost = impl.total_effort_cost_gbp() + (integration_testing_days + platform_integration_days + production_acceptance_days) * BLENDED_DAY_RATE
    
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
        st.metric("Monthly Infrastructure", f"£{impl.monthly_infra_gbp:,.0f}")
    with col3:
        st.metric("Annual Infrastructure", f"£{impl.annual_infra_gbp():,.0f}")
    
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
        st.session_state.overhead_pricing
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
            costs = calculate_capability_costs(cap, option, st.session_state.overhead_pricing)
            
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
            'Support & Maintenance (starts after phase)',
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

def render_tab_24_totals():
    """Tab 24: Total Costs and 3-Year TCO"""
    st.title("💰 Total Costs & 3-Year TCO")
    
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
            "3-Year TCO",
            f"£{total_costs['three_year_tco']:,.0f}",
            help="Total cost of ownership"
        )
    
    with col4:
        st.metric(
            "Capabilities",
            f"{len(total_costs['included_capabilities'])} / 17",
            help="Included in estimate"
        )
    
    st.divider()
    
    # 3-Year Cost Breakdown
    st.markdown("### 3-Year Cost Breakdown")
    
    # Apply cost type filters
    year1_delivery = total_costs['phase_costs'][Phase.PHASE_1]['total_phase_delivery'] if st.session_state.cost_types_included['delivery'] else 0
    year2_delivery = total_costs['phase_costs'][Phase.PHASE_2]['total_phase_delivery'] if st.session_state.cost_types_included['delivery'] else 0
    year3_delivery = total_costs['phase_costs'][Phase.PHASE_3]['total_phase_delivery'] if st.session_state.cost_types_included['delivery'] else 0
    
    year1_license = total_costs['year1_license'] if st.session_state.cost_types_included['licensing'] else 0
    year2_license = total_costs['year2_license'] if st.session_state.cost_types_included['licensing'] else 0
    year3_license = total_costs['year3_license'] if st.session_state.cost_types_included['licensing'] else 0
    
    year1_infra = total_costs['year1_infrastructure'] if st.session_state.cost_types_included['infrastructure'] else 0
    year2_infra = total_costs['year2_infrastructure'] if st.session_state.cost_types_included['infrastructure'] else 0
    year3_infra = total_costs['year3_infrastructure'] if st.session_state.cost_types_included['infrastructure'] else 0
    
    year1_llm = total_costs['llm_costs_year1']['annual_cost'] if st.session_state.cost_types_included['llm_api'] else 0
    year2_llm = total_costs['llm_costs_year2']['annual_cost'] if st.session_state.cost_types_included['llm_api'] else 0
    year3_llm = total_costs['llm_costs_year3']['annual_cost'] if st.session_state.cost_types_included['llm_api'] else 0
    
    year1_support = total_costs['year1_support'] if st.session_state.cost_types_included['support_maintenance'] else 0
    year2_support = total_costs['year2_support'] if st.session_state.cost_types_included['support_maintenance'] else 0
    year3_support = total_costs['year3_support'] if st.session_state.cost_types_included['support_maintenance'] else 0
    
    # Recalculate filtered totals
    filtered_year1 = year1_delivery + year1_license + year1_infra + year1_llm + year1_support
    filtered_year2 = year2_delivery + year2_license + year2_infra + year2_llm + year2_support
    filtered_year3 = year3_delivery + year3_license + year3_infra + year3_llm + year3_support
    filtered_total = filtered_year1 + filtered_year2 + filtered_year3
    
    tco_data = {
        'Cost Category': ['Delivery', 'Licensing', 'Infrastructure', 'LLM API', 'Support & Maintenance', '**TOTAL**'],
        'Year 1 (£)': [
            f"£{year1_delivery:,.0f}",
            f"£{year1_license:,.0f}",
            f"£{year1_infra:,.0f}",
            f"£{year1_llm:,.0f}",
            f"£{year1_support:,.0f}",
            f"**£{filtered_year1:,.0f}**"
        ],
        'Year 2 (£)': [
            f"£{year2_delivery:,.0f}",
            f"£{year2_license:,.0f}",
            f"£{year2_infra:,.0f}",
            f"£{year2_llm:,.0f}",
            f"£{year2_support:,.0f}",
            f"**£{filtered_year2:,.0f}**"
        ],
        'Year 3 (£)': [
            f"£{year3_delivery:,.0f}",
            f"£{year3_license:,.0f}",
            f"£{year3_infra:,.0f}",
            f"£{year3_llm:,.0f}",
            f"£{year3_support:,.0f}",
            f"**£{filtered_year3:,.0f}**"
        ],
        '3-Year Total (£)': [
            f"£{year1_delivery + year2_delivery + year3_delivery:,.0f}",
            f"£{year1_license + year2_license + year3_license:,.0f}",
            f"£{year1_infra + year2_infra + year3_infra:,.0f}",
            f"£{year1_llm + year2_llm + year3_llm:,.0f}",
            f"£{year1_support + year2_support + year3_support:,.0f}",
            f"**£{filtered_total:,.0f}**"
        ]
    }
    
    tco_df = pd.DataFrame(tco_data)
    st.dataframe(tco_df, use_container_width=True, hide_index=True)
    
    st.divider()
    
    # Visualizations
    st.markdown("### Cost Visualizations")
    
    # Stacked bar chart by year
    fig = go.Figure()
    
    if st.session_state.cost_types_included['delivery']:
        fig.add_trace(go.Bar(
            name='Delivery',
            x=['Year 1', 'Year 2', 'Year 3'],
            y=[year1_delivery, year2_delivery, year3_delivery],
            text=[f"£{year1_delivery/1000:.0f}K", f"£{year2_delivery/1000:.0f}K", f"£{year3_delivery/1000:.0f}K"],
            textposition='inside'
        ))
    
    if st.session_state.cost_types_included['licensing']:
        fig.add_trace(go.Bar(
            name='Licensing',
            x=['Year 1', 'Year 2', 'Year 3'],
            y=[year1_license, year2_license, year3_license],
            text=[f"£{year1_license/1000:.0f}K", f"£{year2_license/1000:.0f}K", f"£{year3_license/1000:.0f}K"],
            textposition='inside'
        ))
    
    if st.session_state.cost_types_included['infrastructure']:
        fig.add_trace(go.Bar(
            name='Infrastructure',
            x=['Year 1', 'Year 2', 'Year 3'],
            y=[year1_infra, year2_infra, year3_infra],
            text=[f"£{year1_infra/1000:.0f}K", f"£{year2_infra/1000:.0f}K", f"£{year3_infra/1000:.0f}K"],
            textposition='inside'
        ))
    
    if st.session_state.cost_types_included['llm_api']:
        fig.add_trace(go.Bar(
            name='LLM API',
            x=['Year 1', 'Year 2', 'Year 3'],
            y=[year1_llm, year2_llm, year3_llm],
            text=[f"£{year1_llm/1000:.0f}K", f"£{year2_llm/1000:.0f}K", f"£{year3_llm/1000:.0f}K"],
            textposition='inside'
        ))
    
    if st.session_state.cost_types_included['support_maintenance']:
        fig.add_trace(go.Bar(
            name='Support & Maintenance',
            x=['Year 1', 'Year 2', 'Year 3'],
            y=[year1_support, year2_support, year3_support],
            text=[f"£{year1_support/1000:.0f}K", f"£{year2_support/1000:.0f}K", f"£{year3_support/1000:.0f}K"],
            textposition='inside'
        ))
    
    fig.update_layout(
        barmode='stack',
        title='3-Year Cost Breakdown by Category',
        xaxis_title='Year',
        yaxis_title='Cost (£)',
        height=500
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # LLM Cost Breakdown
    st.markdown("### LLM API Cost Breakdown")
    
    llm_breakdown_data = {
        'Component': ['Embeddings', 'Generation', 'Agent Workflows', '**TOTAL**'],
        'Year 1 Monthly (£)': [
            f"£{total_costs['llm_costs_year1']['embedding_cost_monthly']:,.0f}",
            f"£{total_costs['llm_costs_year1']['generation_cost_monthly']:,.0f}",
            f"£{total_costs['llm_costs_year1']['agent_cost_monthly']:,.0f}",
            f"**£{total_costs['llm_costs_year1']['total_monthly']:,.0f}**"
        ],
        'Year 2 Monthly (£)': [
            f"£{total_costs['llm_costs_year2']['embedding_cost_monthly']:,.0f}",
            f"£{total_costs['llm_costs_year2']['generation_cost_monthly']:,.0f}",
            f"£{total_costs['llm_costs_year2']['agent_cost_monthly']:,.0f}",
            f"**£{total_costs['llm_costs_year2']['total_monthly']:,.0f}**"
        ],
        'Year 3 Monthly (£)': [
            f"£{total_costs['llm_costs_year3']['embedding_cost_monthly']:,.0f}",
            f"£{total_costs['llm_costs_year3']['generation_cost_monthly']:,.0f}",
            f"£{total_costs['llm_costs_year3']['agent_cost_monthly']:,.0f}",
            f"**£{total_costs['llm_costs_year3']['total_monthly']:,.0f}**"
        ]
    }
    
    llm_df = pd.DataFrame(llm_breakdown_data)
    st.dataframe(llm_df, use_container_width=True, hide_index=True)
    
    # LLM cost trend chart
    fig_llm = go.Figure()
    
    fig_llm.add_trace(go.Scatter(
        x=['Year 1', 'Year 2', 'Year 3'],
        y=[
            total_costs['llm_costs_year1']['total_monthly'],
            total_costs['llm_costs_year2']['total_monthly'],
            total_costs['llm_costs_year3']['total_monthly']
        ],
        mode='lines+markers+text',
        name='Monthly LLM Cost',
        text=[
            f"£{total_costs['llm_costs_year1']['total_monthly']:,.0f}",
            f"£{total_costs['llm_costs_year2']['total_monthly']:,.0f}",
            f"£{total_costs['llm_costs_year3']['total_monthly']:,.0f}"
        ],
        textposition='top center',
        line=dict(width=3),
        marker=dict(size=12)
    ))
    
    fig_llm.update_layout(
        title='LLM API Cost Trend (Monthly)',
        xaxis_title='Year',
        yaxis_title='Monthly Cost (£)',
        height=400
    )
    
    st.plotly_chart(fig_llm, use_container_width=True)
    
    st.divider()
    
    # Key Assumptions and Notes
    st.markdown("### Key Assumptions")
    
    st.markdown("""
    - Scaling factors grow as projected (conservative estimates)
    - Balanced implementation options selected across all capabilities
    - Support & maintenance at 20% of delivery cost annually
    - LLM pricing remains stable (adjust for market changes)
    - Infrastructure scales elastically with demand
    - Team ramp-up and knowledge transfer included in effort
    """)
    
    st.warning("""
    **Risk Factors:**
    - LLM API Cost Volatility: ±30% based on pricing changes
    - Scaling Uncertainty: Actual usage may vary ±50%
    - Technology Maturity: Phase 3 capabilities are emerging (add 20% contingency)
    - Integration Complexity: Legacy systems may add 15-25% effort
    """)
# ============================================================================
# EXCEL EXPORT FUNCTIONALITY
# ============================================================================

def generate_excel_export() -> io.BytesIO:
    """
    Generate Excel file with complete estimation model using formulas.
    All calculations reference input tabs - no hardcoded values.
    
    Returns:
        BytesIO object containing Excel file
    """
    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    
    # Define formats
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
        'num_format': '#,##0.00',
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
    
    # Helper function to sanitize sheet names
    def sanitize_sheet_name(name: str, max_length: int = 31) -> str:
        """Sanitize string for Excel worksheet name"""
        import re
        sanitized = re.sub(r'[\\/*?:$$$$]', '_', name)
        return sanitized[:max_length]
    
    # ========================================================================
    # SHEET 1: Table of Contents
    # ========================================================================
    sheet_toc = workbook.add_worksheet('1_Table_of_Contents')
    sheet_toc.set_column('A:A', 40)
    sheet_toc.set_column('B:B', 60)
    
    row = 0
    sheet_toc.merge_range(row, 0, row, 1, 'GenAI Foundational Components - Estimation Model', header_format)
    row += 1
    sheet_toc.merge_range(row, 0, row, 1, 'Table of Contents', header_format)
    row += 2
    
    # Quick Summary with formulas
    sheet_toc.write(row, 0, 'Quick Summary', subheader_format)
    sheet_toc.write(row, 1, '', subheader_format)
    row += 1
    
    sheet_toc.write(row, 0, '3-Year TCO', text_format)
    sheet_toc.write_formula(row, 1, "='25_Totals_TCO'!E50", currency_format)  # Will reference total TCO
    row += 1
    
    sheet_toc.write(row, 0, 'Total Delivery Cost', text_format)
    sheet_toc.write_formula(row, 1, "='25_Totals_TCO'!B10", currency_format)
    row += 1
    
    sheet_toc.write(row, 0, 'Report Generated', text_format)
    sheet_toc.write(row, 1, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), text_format)
    row += 2
    
    # Table of Contents with links
    sheet_toc.write(row, 0, 'Section', header_format)
    sheet_toc.write(row, 1, 'Description', header_format)
    row += 1
    
    # Input sections
    toc_items = [
        ('2_Scaling_Factors', 'Input Parameters: User volumes, data sizes, request rates'),
        ('3_Pricing_Factors', 'Input Parameters: Day rates, infrastructure costs, LLM pricing'),
        ('4_Scope', 'Configuration: Cost types and phase inclusion'),
    ]
    
    for sheet_name, description in toc_items:
        sheet_toc.write_url(row, 0, f"internal:'{sheet_name}'!A1", link_format, sheet_name)
        sheet_toc.write(row, 1, description, text_format)
        row += 1
    
    row += 1
    sheet_toc.write(row, 0, 'Phase 1 Capabilities (Months 1-6)', subheader_format)
    sheet_toc.write(row, 1, '', subheader_format)
    row += 1
    
    phase1_caps = [c for c in st.session_state.capabilities if c.phase == Phase.PHASE_1]
    for cap in phase1_caps:
        safe_cap_name = sanitize_sheet_name(cap.name, 20)
        sheet_name = f"{4 + cap.id}_Cap{cap.id}_{safe_cap_name}"
        sheet_toc.write_url(row, 0, f"internal:'{sheet_name}'!A1", link_format, f"#{cap.id}: {cap.name}")
        sheet_toc.write(row, 1, f"{cap.domain}", text_format)
        row += 1
    
    row += 1
    sheet_toc.write(row, 0, 'Phase 2 Capabilities (Months 7-12)', subheader_format)
    sheet_toc.write(row, 1, '', subheader_format)
    row += 1
    
    phase2_caps = [c for c in st.session_state.capabilities if c.phase == Phase.PHASE_2]
    for cap in phase2_caps:
        safe_cap_name = sanitize_sheet_name(cap.name, 20)
        sheet_name = f"{4 + cap.id}_Cap{cap.id}_{safe_cap_name}"
        sheet_toc.write_url(row, 0, f"internal:'{sheet_name}'!A1", link_format, f"#{cap.id}: {cap.name}")
        sheet_toc.write(row, 1, f"{cap.domain}", text_format)
        row += 1
    
    row += 1
    sheet_toc.write(row, 0, 'Phase 3 Capabilities (Months 13-18)', subheader_format)
    sheet_toc.write(row, 1, '', subheader_format)
    row += 1
    
    phase3_caps = [c for c in st.session_state.capabilities if c.phase == Phase.PHASE_3]
    for cap in phase3_caps:
        safe_cap_name = sanitize_sheet_name(cap.name, 20)
        sheet_name = f"{4 + cap.id}_Cap{cap.id}_{safe_cap_name}"
        sheet_toc.write_url(row, 0, f"internal:'{sheet_name}'!A1", link_format, f"#{cap.id}: {cap.name}")
        sheet_toc.write(row, 1, f"{cap.domain}", text_format)
        row += 1
    
    row += 1
    sheet_toc.write(row, 0, 'Summary Reports', subheader_format)
    sheet_toc.write(row, 1, '', subheader_format)
    row += 1
    
    summary_items = [
        ('22_Phase1_Summary', 'Phase 1 cost breakdown and capability list'),
        ('23_Phase2_Summary', 'Phase 2 cost breakdown and capability list'),
        ('24_Phase3_Summary', 'Phase 3 cost breakdown and capability list'),
        ('25_Totals_TCO', '3-Year Total Cost of Ownership analysis'),
    ]
    
    for sheet_name, description in summary_items:
        sheet_toc.write_url(row, 0, f"internal:'{sheet_name}'!A1", link_format, sheet_name)
        sheet_toc.write(row, 1, description, text_format)
        row += 1
    
    # ========================================================================
    # SHEET 2: Scaling Factors (EDITABLE INPUTS)
    # ========================================================================
    sheet_scaling = workbook.add_worksheet('2_Scaling_Factors')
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
    
    scaling = st.session_state.scaling_factors
    
    # Store row references for formulas
    scaling_rows = {}
    
    # User volumes
    sheet_scaling.write(row, 0, 'Active Users', text_format)
    sheet_scaling.write(row, 1, scaling.active_users_year1, number_format)
    sheet_scaling.write(row, 2, scaling.active_users_year2, number_format)
    sheet_scaling.write(row, 3, scaling.active_users_year3, number_format)
    sheet_scaling.write(row, 4, 'Concurrent platform users', text_format)
    scaling_rows['active_users'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Total Requests/Month', text_format)
    sheet_scaling.write(row, 1, scaling.requests_per_month_year1, number_format)
    sheet_scaling.write(row, 2, scaling.requests_per_month_year2, number_format)
    sheet_scaling.write(row, 3, scaling.requests_per_month_year3, number_format)
    sheet_scaling.write(row, 4, 'API calls to GenAI services', text_format)
    scaling_rows['requests_per_month'] = row + 1
    row += 1
    
    # Data volumes
    sheet_scaling.write(row, 0, 'Document Corpus (GB)', text_format)
    sheet_scaling.write(row, 1, scaling.document_corpus_gb_year1, number_format)
    sheet_scaling.write(row, 2, scaling.document_corpus_gb_year2, number_format)
    sheet_scaling.write(row, 3, scaling.document_corpus_gb_year3, number_format)
    sheet_scaling.write(row, 4, 'Total indexed content', text_format)
    scaling_rows['document_corpus_gb'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Documents Ingested/Day', text_format)
    sheet_scaling.write(row, 1, scaling.documents_ingested_per_day_year1, number_format)
    sheet_scaling.write(row, 2, scaling.documents_ingested_per_day_year2, number_format)
    sheet_scaling.write(row, 3, scaling.documents_ingested_per_day_year3, number_format)
    sheet_scaling.write(row, 4, 'New content processing rate', text_format)
    scaling_rows['documents_ingested_per_day'] = row + 1
    row += 1
    
    # Technical parameters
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
    
    sheet_scaling.write(row, 0, 'Complex Query %', text_format)
    sheet_scaling.write(row, 1, scaling.complex_query_pct_year1, percent_format)
    sheet_scaling.write(row, 2, scaling.complex_query_pct_year2, percent_format)
    sheet_scaling.write(row, 3, scaling.complex_query_pct_year3, percent_format)
    sheet_scaling.write(row, 4, 'Multi-hop reasoning required', text_format)
    scaling_rows['complex_query_pct'] = row + 1
    row += 1
    
    # Agent parameters
    sheet_scaling.write(row, 0, 'Agent Workflows/Month', text_format)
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
    
    # Token usage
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
    # Add Effort Scaling Rules to Scaling Factors sheet
    # ========================================================================
    row += 2
    sheet_scaling.write(row, 0, 'EFFORT SCALING RULES', header_format)
    sheet_scaling.merge_range(row, 1, row, 3, 'Used to calculate effort from base complexity', header_format)
    row += 1
    
    sheet_scaling.write(row, 0, 'Base Effort - Simple', text_format)
    sheet_scaling.write(row, 1, 20, number_format)
    sheet_scaling.write(row, 4, 'Base person-days for simple capabilities', text_format)
    scaling_rows['base_effort_simple'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Base Effort - Medium', text_format)
    sheet_scaling.write(row, 1, 40, number_format)
    sheet_scaling.write(row, 4, 'Base person-days for medium capabilities', text_format)
    scaling_rows['base_effort_medium'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Base Effort - Complex', text_format)
    sheet_scaling.write(row, 1, 80, number_format)
    sheet_scaling.write(row, 4, 'Base person-days for complex capabilities', text_format)
    scaling_rows['base_effort_complex'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Data Volume Multiplier', text_format)
    sheet_scaling.write(row, 1, 0.15, decimal_format)
    sheet_scaling.write(row, 4, 'Effort increase per 1000 GB', text_format)
    scaling_rows['data_volume_multiplier'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'User Volume Multiplier', text_format)
    sheet_scaling.write(row, 1, 0.10, decimal_format)
    sheet_scaling.write(row, 4, 'Effort increase per 10K users', text_format)
    scaling_rows['user_volume_multiplier'] = row + 1
    row += 1
    
    # ========================================================================
    # Add Infrastructure Scaling Rules
    # ========================================================================
    row += 2
    sheet_scaling.write(row, 0, 'INFRASTRUCTURE SCALING RULES', header_format)
    sheet_scaling.merge_range(row, 1, row, 3, 'Used to calculate monthly infrastructure costs', header_format)
    row += 1
    
    sheet_scaling.write(row, 0, 'Base Infra - Simple (£/month)', text_format)
    sheet_scaling.write(row, 1, 200, currency_format)
    sheet_scaling.write(row, 4, 'Base monthly cost for simple capabilities', text_format)
    scaling_rows['base_infra_simple'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Base Infra - Medium (£/month)', text_format)
    sheet_scaling.write(row, 1, 500, currency_format)
    sheet_scaling.write(row, 4, 'Base monthly cost for medium capabilities', text_format)
    scaling_rows['base_infra_medium'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Base Infra - Complex (£/month)', text_format)
    sheet_scaling.write(row, 1, 1000, currency_format)
    sheet_scaling.write(row, 4, 'Base monthly cost for complex capabilities', text_format)
    scaling_rows['base_infra_complex'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Request Volume Multiplier', text_format)
    sheet_scaling.write(row, 1, 0.0001, decimal_format)
    sheet_scaling.write(row, 4, 'Cost increase per 1M requests/month', text_format)
    scaling_rows['request_volume_multiplier'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Data Storage Multiplier', text_format)
    sheet_scaling.write(row, 1, 0.50, decimal_format)
    sheet_scaling.write(row, 4, 'Cost increase per 1000 GB', text_format)
    scaling_rows['data_storage_multiplier'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'GPU Premium Factor', text_format)
    sheet_scaling.write(row, 1, 2.0, decimal_format)
    sheet_scaling.write(row, 4, 'Multiplier for GPU workloads', text_format)
    scaling_rows['gpu_premium'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Managed Service Premium', text_format)
    sheet_scaling.write(row, 1, 1.5, decimal_format)
    sheet_scaling.write(row, 4, 'Multiplier for managed services', text_format)
    scaling_rows['managed_premium'] = row + 1
    row += 1
    
    # ========================================================================
    # Add License Scaling Rules
    # ========================================================================
    row += 2
    sheet_scaling.write(row, 0, 'LICENSE SCALING RULES', header_format)
    sheet_scaling.merge_range(row, 1, row, 3, 'Used to calculate annual license costs', header_format)
    row += 1
    
    sheet_scaling.write(row, 0, 'License per 1K Users (£/year)', text_format)
    sheet_scaling.write(row, 1, 1000, currency_format)
    sheet_scaling.write(row, 4, 'Annual license cost per 1000 users', text_format)
    scaling_rows['license_per_1k_users'] = row + 1
    row += 1
    
    sheet_scaling.write(row, 0, 'Managed Service Base (£/year)', text_format)
    sheet_scaling.write(row, 1, 5000, currency_format)
    sheet_scaling.write(row, 4, 'Base annual cost for managed services', text_format)
    scaling_rows['managed_service_base'] = row + 1
    row += 1
    
    # ========================================================================
    # SHEET 3: Pricing Factors (EDITABLE INPUTS)
    # ========================================================================
    sheet_pricing = workbook.add_worksheet('3_Pricing_Factors')
    sheet_pricing.set_column('A:A', 30)
    sheet_pricing.set_column('B:C', 20)
    sheet_pricing.set_column('D:D', 50)
    
    row = 0
    pricing_rows = {}
    
    # Role rates
    sheet_pricing.write(row, 0, 'Role Day Rates', header_format)
    sheet_pricing.write(row, 1, 'Day Rate (£)', header_format)
    sheet_pricing.write(row, 2, 'Annual Rate (£)', header_format)
    sheet_pricing.write(row, 3, 'Description', header_format)
    row += 1
    
    for role_name, role in ROLES.items():
        sheet_pricing.write(row, 0, role_name, text_format)
        sheet_pricing.write(row, 1, role.day_rate_gbp, currency_format)
        sheet_pricing.write_formula(row, 2, f'=B{row+1}*220', currency_format)
        sheet_pricing.write(row, 3, role.description, text_format)
        pricing_rows[f'role_{role_name}'] = row + 1
        row += 1
    
    # Blended day rate
    sheet_pricing.write(row, 0, 'Blended Day Rate (Overheads)', text_format)
    sheet_pricing.write(row, 1, BLENDED_DAY_RATE, currency_format)
    sheet_pricing.write(row, 2, '', text_format)
    sheet_pricing.write(row, 3, 'Used for overhead calculations', text_format)
    pricing_rows['blended_day_rate'] = row + 1
    row += 2
    
    # Infrastructure pricing
    sheet_pricing.write(row, 0, 'Infrastructure Unit Costs', header_format)
    sheet_pricing.write(row, 1, 'Unit Cost (£)', header_format)
    sheet_pricing.write(row, 2, 'Unit', header_format)
    row += 1
    
    infra = st.session_state.infra_pricing
    
    infra_items = [
        ('Compute (vCPU-hour)', infra.compute_vcpu_hour_gbp, 'hour'),
        ('GPU (A100-hour)', infra.gpu_a100_hour_gbp, 'hour'),
        ('Storage (GB/month)', infra.storage_gb_month_gbp, 'GB'),
        ('Vector DB (GB/month)', infra.vector_db_gb_month_gbp, 'GB'),
        ('Network (GB egress)', infra.network_gb_egress_gbp, 'GB'),
        ('Managed Service Baseline', infra.managed_service_baseline_gbp, 'service/month')
    ]
    
    for item_name, cost, unit in infra_items:
        sheet_pricing.write(row, 0, item_name, text_format)
        sheet_pricing.write(row, 1, cost, currency_format)
        sheet_pricing.write(row, 2, unit, text_format)
        pricing_rows[f'infra_{item_name}'] = row + 1
        row += 1
    
    row += 1
    
    # LLM pricing
    sheet_pricing.write(row, 0, 'LLM API Costs (per 1M tokens)', header_format)
    sheet_pricing.write(row, 1, 'Input (£)', header_format)
    sheet_pricing.write(row, 2, 'Output (£)', header_format)
    row += 1
    
    llm = st.session_state.llm_pricing
    
    llm_items = [
        ('GPT-4 Turbo', llm.gpt4_turbo_input, llm.gpt4_turbo_output),
        ('GPT-3.5 Turbo', llm.gpt35_turbo_input, llm.gpt35_turbo_output),
        ('Claude 3 Opus', llm.claude3_opus_input, llm.claude3_opus_output),
        ('Claude 3 Sonnet', llm.claude3_sonnet_input, llm.claude3_sonnet_output),
        ('Llama 3 70B', llm.llama3_70b_input, llm.llama3_70b_output),
        ('Default (for calculations)', llm.default_input, llm.default_output)
    ]
    
    for model_name, input_cost, output_cost in llm_items:
        sheet_pricing.write(row, 0, model_name, text_format)
        sheet_pricing.write(row, 1, input_cost, currency_format)
        sheet_pricing.write(row, 2, output_cost, currency_format)
        if 'Default' in model_name:
            pricing_rows['llm_default_input'] = row + 1
            pricing_rows['llm_default_output'] = row + 1
        row += 1
    
    row += 1
    
    # Overhead days
    sheet_pricing.write(row, 0, 'Project Overheads (Person-Days)', header_format)
    sheet_pricing.write(row, 1, 'Days', header_format)
    sheet_pricing.write(row, 2, 'Description', header_format)
    row += 1
    
    overhead = st.session_state.overhead_pricing
    
    overhead_items = [
        ('Infrastructure Setup', overhead.infrastructure_setup_days, 'GCP project setup, Kubernetes, networking, CI/CD'),
        ('LLM Provisioning', overhead.llm_provisioning_days, 'API enablement, model access, quota configuration'),
        ('Security Assessment', overhead.security_assessment_days, 'Security review, penetration testing'),
        ('Compliance Documentation', overhead.compliance_documentation_days, 'Data privacy, AI governance, audit trails'),
        ('Integration Testing (Simple)', overhead.integration_testing_simple, 'Per simple capability'),
        ('Integration Testing (Medium)', overhead.integration_testing_medium, 'Per medium capability'),
        ('Integration Testing (Complex)', overhead.integration_testing_complex, 'Per complex capability'),
        ('Platform Integration (Simple)', overhead.platform_integration_simple, 'Per simple capability'),
        ('Platform Integration (Medium)', overhead.platform_integration_medium, 'Per medium capability'),
        ('Platform Integration (Complex)', overhead.platform_integration_complex, 'Per complex capability'),
        ('Production Acceptance', overhead.production_acceptance_days, 'Per capability'),
        ('Performance Testing (Phase 1)', overhead.performance_testing_phase1, 'Phase 1 load testing'),
        ('Performance Testing (Phase 2)', overhead.performance_testing_phase2, 'Phase 2 load testing'),
        ('Performance Testing (Phase 3)', overhead.performance_testing_phase3, 'Phase 3 load testing'),
    ]
    
    for item_name, days, description in overhead_items:
        sheet_pricing.write(row, 0, item_name, text_format)
        sheet_pricing.write(row, 1, days, number_format)
        sheet_pricing.write(row, 2, description, text_format)
        pricing_rows[f'overhead_{item_name}'] = row + 1
        row += 1
    
    sheet_pricing.write(row, 0, 'Support & Maintenance (%)', text_format)
    sheet_pricing.write(row, 1, overhead.support_maintenance_pct, percent_format)
    sheet_pricing.write(row, 2, 'Annual support as % of delivery cost', text_format)
    pricing_rows['overhead_support_pct'] = row + 1
    row += 1
    
    # ========================================================================
    # SHEET 4: Scope (EDITABLE CONFIGURATION)
    # ========================================================================
    sheet_scope = workbook.add_worksheet('4_Scope')
    sheet_scope.set_column('A:A', 30)
    sheet_scope.set_column('B:B', 15)
    sheet_scope.set_column('C:C', 50)
    
    row = 0
    scope_rows = {}
    
    sheet_scope.write(row, 0, 'Scope Item', header_format)
    sheet_scope.write(row, 1, 'Included (1/0)', header_format)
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
        'infrastructure': 'Cloud hosting costs (compute, storage, networking)',
        'llm_api': 'Token consumption costs',
        'support_maintenance': '20% of delivery cost annually'
    }
    
    for cost_type, included in st.session_state.cost_types_included.items():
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
        included = st.session_state.phase_included.get(phase, True)
        phase_caps = [c for c in st.session_state.capabilities if c.phase == phase]
        
        sheet_scope.write(row, 0, phase.value, text_format)
        sheet_scope.write(row, 1, 1 if included else 0, number_format)
        sheet_scope.write(row, 2, f"{len(phase_caps)} capabilities", text_format)
        scope_rows[f'phase_{phase_idx + 1}'] = row + 1
        row += 1
    
    row += 1
    
    # Capabilities with selected options
    sheet_scope.write(row, 0, 'Capabilities', subheader_format)
    sheet_scope.write(row, 1, 'Included (1/0)', subheader_format)
    sheet_scope.write(row, 2, 'Selected Option (A/B/C)', subheader_format)
    row += 1
    
    # Store capability configuration data
    cap_config = {}
    
    for cap in st.session_state.capabilities:
        included = st.session_state.capability_included.get(cap.id, True)
        option = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
        
        # Map option to letter
        option_letter = 'B'
        if option == ImplementationOption.CHEAPEST:
            option_letter = 'A'
        elif option == ImplementationOption.BEST_IN_CLASS:
            option_letter = 'C'
        
        sheet_scope.write(row, 0, f"#{cap.id}: {cap.name}", text_format)
        sheet_scope.write(row, 1, 1 if included else 0, number_format)
        sheet_scope.write(row, 2, option_letter, text_format)
        scope_rows[f'cap_{cap.id}_included'] = row + 1
        scope_rows[f'cap_{cap.id}_option'] = row + 1
        
        # Store capability configuration for later use
        cap_config[cap.id] = {
            'complexity': cap.option_b.complexity.value,  # Store as string
            'has_gpu': False,  # Will be determined per capability
            'is_managed': 'managed' in cap.option_b.tools.lower() or 'managed' in cap.option_b.deployment.lower(),
            'license_type': 'user_based' if cap.option_b.annual_license_gbp > 0 else 'none'
        }
        
        row += 1
    
    # ========================================================================
    # SHEETS 5-21: Individual Capabilities (WITH FORMULAS)
    # ========================================================================
    
    for cap in st.session_state.capabilities:
        safe_cap_name = sanitize_sheet_name(cap.name, 20)
        sheet_name = f"{4 + cap.id}_Cap{cap.id}_{safe_cap_name}"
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
        
        sheet_cap.write(row, 0, 'Included', subheader_format)
        sheet_cap.write_formula(row, 1, f"='4_Scope'!B{scope_rows[f'cap_{cap.id}_included']}", number_format)
        sheet_cap.write(row, 2, 'Selected Option', subheader_format)
        sheet_cap.write_formula(row, 3, f"='4_Scope'!C{scope_rows[f'cap_{cap.id}_option']}", text_format)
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
        
        # Headers
        sheet_cap.write(row, 0, 'Attribute', subheader_format)
        sheet_cap.write(row, 1, 'Option A: Cheapest', subheader_format)
        sheet_cap.write(row, 2, 'Option B: Balanced', subheader_format)
        sheet_cap.write(row, 3, 'Option C: Best-in-Class', subheader_format)
        row += 1
        
        # Tools
        sheet_cap.write(row, 0, 'Tools', text_format)
        sheet_cap.write(row, 1, cap.option_a.tools, text_format)
        sheet_cap.write(row, 2, cap.option_b.tools, text_format)
        sheet_cap.write(row, 3, cap.option_c.tools, text_format)
        row += 1
        
        # Deployment
        sheet_cap.write(row, 0, 'Deployment', text_format)
        sheet_cap.write(row, 1, cap.option_a.deployment, text_format)
        sheet_cap.write(row, 2, cap.option_b.deployment, text_format)
        sheet_cap.write(row, 3, cap.option_c.deployment, text_format)
        row += 1
        
        # Complexity
        sheet_cap.write(row, 0, 'Complexity', text_format)
        sheet_cap.write(row, 1, cap.option_a.complexity.value, text_format)
        sheet_cap.write(row, 2, cap.option_b.complexity.value, text_format)
        sheet_cap.write(row, 3, cap.option_c.complexity.value, text_format)
        row += 1
        
        # ====================================================================
        # CALCULATED EFFORT using formulas
        # ====================================================================
        sheet_cap.write(row, 0, 'Base Effort (days)', text_format)
        
        # Formula for each option based on complexity and scaling factors
        for col_idx, impl in enumerate([cap.option_a, cap.option_b, cap.option_c], start=1):
            col_letter = chr(65 + col_idx)  # B, C, D
            
            # Determine base effort row based on complexity
            if impl.complexity == Complexity.SIMPLE:
                base_effort_ref = f"'2_Scaling_Factors'!B{scaling_rows['base_effort_simple']}"
            elif impl.complexity == Complexity.MEDIUM:
                base_effort_ref = f"'2_Scaling_Factors'!B{scaling_rows['base_effort_medium']}"
            else:
                base_effort_ref = f"'2_Scaling_Factors'!B{scaling_rows['base_effort_complex']}"
            
            # Formula: base * (1 + data_factor + user_factor)
            # data_factor = (data_gb / 1000) * data_multiplier
            # user_factor = (users / 10000) * user_multiplier
            formula = f"""=ROUND({base_effort_ref}*(
                1 + 
                ('2_Scaling_Factors'!B{scaling_rows['document_corpus_gb']}/1000)*'2_Scaling_Factors'!B{scaling_rows['data_volume_multiplier']} +
                ('2_Scaling_Factors'!B{scaling_rows['active_users']}/10000)*'2_Scaling_Factors'!B{scaling_rows['user_volume_multiplier']}
            ),0)"""
            
            sheet_cap.write_formula(row, col_idx, formula, number_format)
        
        base_effort_row = row + 1
        row += 1
        
        # Role breakdown (still showing current values, but effort is calculated)
        sheet_cap.write(row, 0, 'Role Breakdown', subheader_format)
        row += 1
        
        # Get all unique roles
        all_roles = set()
        for impl in [cap.option_a, cap.option_b, cap.option_c]:
            all_roles.update(impl.roles.keys())
        
        role_rows_map = {}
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
        
        row += 1
        
        # Overhead calculations
        sheet_cap.write(row, 0, 'Overheads (days)', subheader_format)
        row += 1
        
        # Integration testing
        sheet_cap.write(row, 0, '  Integration Testing', text_format)
        for col_idx, impl in enumerate([cap.option_a, cap.option_b, cap.option_c], start=1):
            if impl.complexity == Complexity.SIMPLE:
                formula = f"='3_Pricing_Factors'!B{pricing_rows['overhead_Integration Testing (Simple)']}"
            elif impl.complexity == Complexity.MEDIUM:
                formula = f"='3_Pricing_Factors'!B{pricing_rows['overhead_Integration Testing (Medium)']}"
            else:
                formula = f"='3_Pricing_Factors'!B{pricing_rows['overhead_Integration Testing (Complex)']}"
            sheet_cap.write_formula(row, col_idx, formula, number_format)
        integration_testing_row = row + 1
        row += 1
        
        # Platform integration
        sheet_cap.write(row, 0, '  Platform Integration', text_format)
        for col_idx, impl in enumerate([cap.option_a, cap.option_b, cap.option_c], start=1):
            if impl.complexity == Complexity.SIMPLE:
                formula = f"='3_Pricing_Factors'!B{pricing_rows['overhead_Platform Integration (Simple)']}"
            elif impl.complexity == Complexity.MEDIUM:
                formula = f"='3_Pricing_Factors'!B{pricing_rows['overhead_Platform Integration (Medium)']}"
            else:
                formula = f"='3_Pricing_Factors'!B{pricing_rows['overhead_Platform Integration (Complex)']}"
            sheet_cap.write_formula(row, col_idx, formula, number_format)
        platform_integration_row = row + 1
        row += 1
        
        # Production acceptance
        sheet_cap.write(row, 0, '  Production Acceptance', text_format)
        for col_idx in range(1, 4):
            formula = f"='3_Pricing_Factors'!B{pricing_rows['overhead_Production Acceptance']}"
            sheet_cap.write_formula(row, col_idx, formula, number_format)
        production_acceptance_row = row + 1
        row += 1
        
        # Total effort days
        sheet_cap.write(row, 0, 'Total Effort (days)', subheader_format)
        for col_idx in range(1, 4):
            col_letter = chr(65 + col_idx)
            formula = f"={col_letter}{base_effort_row}+{col_letter}{integration_testing_row}+{col_letter}{platform_integration_row}+{col_letter}{production_acceptance_row}"
            sheet_cap.write_formula(row, col_idx, formula, number_format)
        total_effort_row = row + 1
        row += 1
        
        # ====================================================================
        # DELIVERY COSTS using formulas
        # ====================================================================
        sheet_cap.write(row, 0, 'Base Delivery Cost', subheader_format)
        for col_idx in range(1, 4):
            col_letter = chr(65 + col_idx)
            
            # Build formula summing role costs
            role_cost_parts = []
            for role_name in sorted(all_roles):
                if role_name in ROLES:
                    role_row = role_rows_map[role_name]
                    role_rate_row = pricing_rows.get(f'role_{role_name}')
                    if role_rate_row:
                        role_cost_parts.append(f"({col_letter}{role_row}*'3_Pricing_Factors'!B{role_rate_row})")
            
            if role_cost_parts:
                formula = "=" + "+".join(role_cost_parts)
            else:
                formula = f"={col_letter}{base_effort_row}*'3_Pricing_Factors'!B{pricing_rows['blended_day_rate']}"
            
            sheet_cap.write_formula(row, col_idx, formula, currency_format)
        base_delivery_cost_row = row + 1
        row += 1
        
        # Overhead costs
        sheet_cap.write(row, 0, 'Overhead Costs', subheader_format)
        for col_idx in range(1, 4):
            col_letter = chr(65 + col_idx)
            formula = f"=({col_letter}{integration_testing_row}+{col_letter}{platform_integration_row}+{col_letter}{production_acceptance_row})*'3_Pricing_Factors'!B{pricing_rows['blended_day_rate']}"
            sheet_cap.write_formula(row, col_idx, formula, currency_format)
        overhead_cost_row = row + 1
        row += 1
        
        # Total delivery cost
        sheet_cap.write(row, 0, 'Total Delivery Cost', total_format)
        for col_idx in range(1, 4):
            col_letter = chr(65 + col_idx)
            formula = f"={col_letter}{base_delivery_cost_row}+{col_letter}{overhead_cost_row}"
            sheet_cap.write_formula(row, col_idx, formula, total_format)
        total_delivery_cost_row = row + 1
        row += 2
        
        # ====================================================================
        # ANNUAL RECURRING COSTS using formulas
        # ====================================================================
        sheet_cap.write(row, 0, 'Annual Recurring Costs', header_format)
        row += 1
        
        # Annual License (calculated from scaling factors)
        sheet_cap.write(row, 0, 'Annual License', text_format)
        for col_idx, impl in enumerate([cap.option_a, cap.option_b, cap.option_c], start=1):
            # Check if license is needed
            if impl.annual_license_gbp == 0:
                sheet_cap.write(row, col_idx, 0, currency_format)
            else:
                # User-based licensing formula
                formula = f"=('2_Scaling_Factors'!B{scaling_rows['active_users']}/1000)*'2_Scaling_Factors'!B{scaling_rows['license_per_1k_users']}+'2_Scaling_Factors'!B{scaling_rows['managed_service_base']}"
                sheet_cap.write_formula(row, col_idx, formula, currency_format)
        annual_license_row = row + 1
        row += 1
        
        # Monthly Infrastructure (calculated from scaling factors)
        sheet_cap.write(row, 0, 'Monthly Infrastructure', text_format)
        for col_idx, impl in enumerate([cap.option_a, cap.option_b, cap.option_c], start=1):
            # Determine base cost based on complexity
            if impl.complexity == Complexity.SIMPLE:
                base_infra_ref = f"'2_Scaling_Factors'!B{scaling_rows['base_infra_simple']}"
            elif impl.complexity == Complexity.MEDIUM:
                base_infra_ref = f"'2_Scaling_Factors'!B{scaling_rows['base_infra_medium']}"
            else:
                base_infra_ref = f"'2_Scaling_Factors'!B{scaling_rows['base_infra_complex']}"
            
            # Check for GPU
            has_gpu = 'gpu' in impl.tools.lower() or 'gpu' in impl.deployment.lower()
            gpu_multiplier = f"*'2_Scaling_Factors'!B{scaling_rows['gpu_premium']}" if has_gpu else ""
            
            # Check for managed
            is_managed = 'managed' in impl.tools.lower() or 'managed' in impl.deployment.lower()
            managed_multiplier = f"*'2_Scaling_Factors'!B{scaling_rows['managed_premium']}" if is_managed else ""
            
            # Formula: base * (1 + request_factor + storage_factor) * gpu * managed
            formula = f"""=ROUND({base_infra_ref}*(
                1 + 
                ('2_Scaling_Factors'!B{scaling_rows['requests_per_month']}/1000000)*'2_Scaling_Factors'!B{scaling_rows['request_volume_multiplier']} +
                ('2_Scaling_Factors'!B{scaling_rows['document_corpus_gb']}/1000)*'2_Scaling_Factors'!B{scaling_rows['data_storage_multiplier']}
            ){gpu_multiplier}{managed_multiplier},0)"""
            
            sheet_cap.write_formula(row, col_idx, formula, currency_format)
        monthly_infra_row = row + 1
        row += 1
        
        # Annual Infrastructure
        sheet_cap.write(row, 0, 'Annual Infrastructure', text_format)
        for col_idx in range(1, 4):
            col_letter = chr(65 + col_idx)
            formula = f"={col_letter}{monthly_infra_row}*12"
            sheet_cap.write_formula(row, col_idx, formula, currency_format)
        annual_infra_row = row + 1
        row += 2
        
        # ====================================================================
        # SELECTED OPTION SUMMARY
        # ====================================================================
        sheet_cap.write(row, 0, 'SELECTED OPTION SUMMARY', header_format)
        sheet_cap.write(row, 1, 'Value', header_format)
        row += 1
        
        sheet_cap.write(row, 0, 'Total Effort Days', text_format)
        formula = f"""=IF('4_Scope'!C{scope_rows[f'cap_{cap.id}_option']}="A",B{total_effort_row},
                    IF('4_Scope'!C{scope_rows[f'cap_{cap.id}_option']}="C",D{total_effort_row},C{total_effort_row}))"""
        sheet_cap.write_formula(row, 1, formula, number_format)
        selected_effort_row = row + 1
        row += 1
        
        sheet_cap.write(row, 0, 'Total Delivery Cost', text_format)
        formula = f"""=IF('4_Scope'!B{scope_rows[f'cap_{cap.id}_included']}=0,0,
                    IF('4_Scope'!C{scope_rows[f'cap_{cap.id}_option']}="A",B{total_delivery_cost_row},
                    IF('4_Scope'!C{scope_rows[f'cap_{cap.id}_option']}="C",D{total_delivery_cost_row},C{total_delivery_cost_row})))"""
        sheet_cap.write_formula(row, 1, formula, currency_format)
        selected_delivery_row = row + 1
        row += 1
        
        sheet_cap.write(row, 0, 'Annual License', text_format)
        formula = f"""=IF('4_Scope'!B{scope_rows[f'cap_{cap.id}_included']}=0,0,
                    IF('4_Scope'!C{scope_rows[f'cap_{cap.id}_option']}="A",B{annual_license_row},
                    IF('4_Scope'!C{scope_rows[f'cap_{cap.id}_option']}="C",D{annual_license_row},C{annual_license_row})))"""
        sheet_cap.write_formula(row, 1, formula, currency_format)
        selected_license_row = row + 1
        row += 1
        
        sheet_cap.write(row, 0, 'Annual Infrastructure', text_format)
        formula = f"""=IF('4_Scope'!B{scope_rows[f'cap_{cap.id}_included']}=0,0,
                    IF('4_Scope'!C{scope_rows[f'cap_{cap.id}_option']}="A",B{annual_infra_row},
                    IF('4_Scope'!C{scope_rows[f'cap_{cap.id}_option']}="C",D{annual_infra_row},C{annual_infra_row})))"""
        sheet_cap.write_formula(row, 1, formula, currency_format)
        selected_infra_row = row + 1
        row += 2
        
        # Store row references for phase summaries
        cap_config[cap.id]['selected_effort_row'] = selected_effort_row
        cap_config[cap.id]['selected_delivery_row'] = selected_delivery_row
        cap_config[cap.id]['selected_license_row'] = selected_license_row
        cap_config[cap.id]['selected_infra_row'] = selected_infra_row
        
        # Pros and Cons
        sheet_cap.write(row, 0, 'Pros & Cons', header_format)
        row += 1
        
        sheet_cap.write(row, 0, 'Option', subheader_format)
        sheet_cap.write(row, 1, 'Pros', subheader_format)
        sheet_cap.write(row, 2, 'Cons', subheader_format)
        row += 1
        
        for opt_name, impl in [('A: Cheapest', cap.option_a), ('B: Balanced', cap.option_b), ('C: Best', cap.option_c)]:
            sheet_cap.write(row, 0, opt_name, text_format)
            sheet_cap.write(row, 1, '\n'.join(f"• {p}" for p in impl.pros), text_format)
            sheet_cap.write(row, 2, '\n'.join(f"• {c}" for c in impl.cons), text_format)
            row += 1
        
        row += 1
        
        # Technology alignment
        sheet_cap.write(row, 0, 'Approved Technologies', subheader_format)
        row += 1
        if cap.approved_tech:
            for tech in cap.approved_tech:
                sheet_cap.merge_range(row, 0, row, 3, f"✓ {tech}", text_format)
                row += 1
        else:
            sheet_cap.merge_range(row, 0, row, 3, "⚠ No approved technologies available", text_format)
            row += 1
        
        row += 1
        
        if cap.tech_gaps:
            sheet_cap.write(row, 0, 'Technology Gaps', subheader_format)
            row += 1
            for gap in cap.tech_gaps:
                sheet_cap.merge_range(row, 0, row, 3, f"✗ {gap}", text_format)
                row += 1
            row += 1
        
        if cap.oss_recommendations:
            sheet_cap.write(row, 0, 'OSS Recommendations', subheader_format)
            row += 1
            for oss in cap.oss_recommendations:
                sheet_cap.merge_range(row, 0, row, 3, f"💡 {oss}", text_format)
                row += 1
            row += 1
        
        # Scaling notes
        if cap.scaling_notes:
            sheet_cap.write(row, 0, 'Scaling Impact', subheader_format)
            row += 1
            sheet_cap.merge_range(row, 0, row, 3, cap.scaling_notes, text_format)
    
    # ========================================================================
    # SHEETS 22-24: Phase Summaries (WITH FORMULAS AND DRILLDOWN)
    # ========================================================================
    
    for phase_idx, phase in enumerate([Phase.PHASE_1, Phase.PHASE_2, Phase.PHASE_3]):
        sheet_name = f"{22 + phase_idx}_Phase{phase_idx + 1}_Summary"
        sheet_phase = workbook.add_worksheet(sheet_name)
        sheet_phase.set_column('A:A', 40)
        sheet_phase.set_column('B:D', 20)
        
        row = 0
        
        # Header
        sheet_phase.merge_range(row, 0, row, 3, f"{phase.value} Summary", header_format)
        row += 2
        
        # Get capabilities in this phase
        phase_capabilities = [c for c in st.session_state.capabilities if c.phase == phase]
        
        # Overview metrics
        sheet_phase.write(row, 0, 'Metric', subheader_format)
        sheet_phase.write(row, 1, 'Value', subheader_format)
        row += 1
        
        sheet_phase.write(row, 0, 'Phase Included', text_format)
        sheet_phase.write_formula(row, 1, f"='4_Scope'!B{scope_rows[f'phase_{phase_idx + 1}']}", number_format)
        phase_included_row = row + 1
        row += 1
        
        sheet_phase.write(row, 0, 'Number of Capabilities', text_format)
        cap_formulas = [f"'4_Scope'!B{scope_rows[f'cap_{cap.id}_included']}" for cap in phase_capabilities]
        sheet_phase.write_formula(row, 1, f"=SUM({','.join(cap_formulas)})", number_format)
        row += 1
        
        # Total effort days
        sheet_phase.write(row, 0, 'Total Effort Days (Capabilities)', text_format)
        effort_formulas = []
        for cap in phase_capabilities:
            safe_cap_name = sanitize_sheet_name(cap.name, 20)
            cap_sheet = f"{4 + cap.id}_Cap{cap.id}_{safe_cap_name}"
            effort_row = cap_config[cap.id]['selected_effort_row']
            effort_formulas.append(f"'{cap_sheet}'!B{effort_row}")
        
        if effort_formulas:
            sheet_phase.write_formula(row, 1, f"=SUM({','.join(effort_formulas)})", number_format)
        else:
            sheet_phase.write(row, 1, 0, number_format)
        capabilities_effort_row = row + 1
        row += 1
        
        # Capabilities delivery cost
        sheet_phase.write(row, 0, 'Capabilities Delivery Cost', text_format)
        delivery_formulas = []
        for cap in phase_capabilities:
            safe_cap_name = sanitize_sheet_name(cap.name, 20)
            cap_sheet = f"{4 + cap.id}_Cap{cap.id}_{safe_cap_name}"
            delivery_row = cap_config[cap.id]['selected_delivery_row']
            delivery_formulas.append(f"'{cap_sheet}'!B{delivery_row}")
        
        if delivery_formulas:
            sheet_phase.write_formula(row, 1, f"=SUM({','.join(delivery_formulas)})", currency_format)
        else:
            sheet_phase.write(row, 1, 0, currency_format)
        capabilities_delivery_row = row + 1
        row += 2
        
        # ====================================================================
        # DETAILED EFFORT/COST BREAKDOWN WITH HYPERLINKS
        # ====================================================================
        sheet_phase.write(row, 0, 'DETAILED CAPABILITY BREAKDOWN', header_format)
        sheet_phase.write(row, 1, 'Effort (Days)', header_format)
        sheet_phase.write(row, 2, 'Cost (£)', header_format)
        row += 1
        
        for cap in phase_capabilities:
            safe_cap_name = sanitize_sheet_name(cap.name, 20)
            cap_sheet = f"{4 + cap.id}_Cap{cap.id}_{safe_cap_name}"
            
            # Write capability name as hyperlink
            sheet_phase.write_url(row, 0, 
                f"internal:'{cap_sheet}'!A1",
                link_format,
                f"#{cap.id}: {cap.name}")
            
            # Reference effort days
            effort_row = cap_config[cap.id]['selected_effort_row']
            sheet_phase.write_formula(row, 1,
                f"='{cap_sheet}'!B{effort_row}",
                number_format)
            
            # Reference delivery cost
            delivery_row = cap_config[cap.id]['selected_delivery_row']
            sheet_phase.write_formula(row, 2,
                f"='{cap_sheet}'!B{delivery_row}",
                currency_format)
            
            row += 1
        
        # Subtotals
        cap_count = len(phase_capabilities)
        sheet_phase.write(row, 0, 'SUBTOTAL - Capabilities', subheader_format)
        sheet_phase.write_formula(row, 1,
            f"=SUM(B{row - cap_count}:B{row})",
            number_format)
        sheet_phase.write_formula(row, 2,
            f"=SUM(C{row - cap_count}:C{row})",
            currency_format)
        row += 2
        
        # ====================================================================
        # PHASE OVERHEADS
        # ====================================================================
        sheet_phase.write(row, 0, 'Phase Overheads', subheader_format)
        sheet_phase.write(row, 1, 'Cost (£)', subheader_format)
        row += 1
        
        # Infrastructure setup (Phase 1 only)
        sheet_phase.write(row, 0, '  Infrastructure Setup', text_format)
        if phase_idx == 0:
            formula = f"=IF(B{phase_included_row}=1,'3_Pricing_Factors'!B{pricing_rows['overhead_Infrastructure Setup']}*'3_Pricing_Factors'!B{pricing_rows['blended_day_rate']},0)"
            sheet_phase.write_formula(row, 1, formula, currency_format)
        else:
            sheet_phase.write(row, 1, 0, currency_format)
        infra_setup_row = row + 1
        row += 1
        
        # LLM provisioning
        sheet_phase.write(row, 0, '  LLM Provisioning', text_format)
        formula = f"=IF(B{phase_included_row}=1,'3_Pricing_Factors'!B{pricing_rows['overhead_LLM Provisioning']}*'3_Pricing_Factors'!B{pricing_rows['blended_day_rate']},0)"
        sheet_phase.write_formula(row, 1, formula, currency_format)
        llm_prov_row = row + 1
        row += 1
        
        # Performance testing
        sheet_phase.write(row, 0, '  Performance Testing', text_format)
        perf_test_overhead_row = pricing_rows[f'overhead_Performance Testing (Phase {phase_idx + 1})']
        formula = f"=IF(B{phase_included_row}=1,'3_Pricing_Factors'!B{perf_test_overhead_row}*'3_Pricing_Factors'!B{pricing_rows['blended_day_rate']},0)"
        sheet_phase.write_formula(row, 1, formula, currency_format)
        perf_test_row = row + 1
        row += 1
        
        # Security assessment
        sheet_phase.write(row, 0, '  Security Assessment', text_format)
        formula = f"=IF(B{phase_included_row}=1,'3_Pricing_Factors'!B{pricing_rows['overhead_Security Assessment']}*'3_Pricing_Factors'!B{pricing_rows['blended_day_rate']},0)"
        sheet_phase.write_formula(row, 1, formula, currency_format)
        security_row = row + 1
        row += 1
        
        # Compliance documentation (Phase 1 only)
        sheet_phase.write(row, 0, '  Compliance Documentation', text_format)
        if phase_idx == 0:
            formula = f"=IF(B{phase_included_row}=1,'3_Pricing_Factors'!B{pricing_rows['overhead_Compliance Documentation']}*'3_Pricing_Factors'!B{pricing_rows['blended_day_rate']},0)"
            sheet_phase.write_formula(row, 1, formula, currency_format)
        else:
            sheet_phase.write(row, 1, 0, currency_format)
        compliance_row = row + 1
        row += 1
        
        # Total phase delivery
        sheet_phase.write(row, 0, 'TOTAL PHASE DELIVERY COST', total_format)
        formula = f"=C{capabilities_delivery_row - 1}+B{infra_setup_row}+B{llm_prov_row}+B{perf_test_row}+B{security_row}+B{compliance_row}"
        sheet_phase.write_formula(row, 1, formula, total_format)
        total_phase_delivery_row = row + 1
        row += 2
        
        # ====================================================================
        # ANNUAL RECURRING COSTS
        # ====================================================================
        sheet_phase.write(row, 0, 'Annual Recurring Costs', subheader_format)
        sheet_phase.write(row, 1, 'Cost (£)', subheader_format)
        row += 1
        
        # Annual License
        sheet_phase.write(row, 0, 'Annual License', text_format)
        license_formulas = []
        for cap in phase_capabilities:
            safe_cap_name = sanitize_sheet_name(cap.name, 20)
            cap_sheet = f"{4 + cap.id}_Cap{cap.id}_{safe_cap_name}"
            license_row = cap_config[cap.id]['selected_license_row']
            license_formulas.append(f"'{cap_sheet}'!B{license_row}")
        
        if license_formulas:
            sheet_phase.write_formula(row, 1, f"=SUM({','.join(license_formulas)})", currency_format)
        else:
            sheet_phase.write(row, 1, 0, currency_format)
        annual_license_row = row + 1
        row += 1
        
        # Annual Infrastructure
        sheet_phase.write(row, 0, 'Annual Infrastructure', text_format)
        infra_formulas = []
        for cap in phase_capabilities:
            safe_cap_name = sanitize_sheet_name(cap.name, 20)
            cap_sheet = f"{4 + cap.id}_Cap{cap.id}_{safe_cap_name}"
            infra_row = cap_config[cap.id]['selected_infra_row']
            infra_formulas.append(f"'{cap_sheet}'!B{infra_row}")
        
        if infra_formulas:
            sheet_phase.write_formula(row, 1, f"=SUM({','.join(infra_formulas)})", currency_format)
        else:
            sheet_phase.write(row, 1, 0, currency_format)
        annual_infra_row = row + 1
        row += 1
        
        # Support & Maintenance
        sheet_phase.write(row, 0, 'Support & Maintenance (Annual)', text_format)
        formula = f"=B{total_phase_delivery_row}*'3_Pricing_Factors'!B{pricing_rows['overhead_support_pct']}"
        sheet_phase.write_formula(row, 1, formula, currency_format)
        support_row = row + 1
        row += 1
    
    # ========================================================================
    # SHEET 25: Totals & TCO (WITH FORMULAS)
    # ========================================================================
    
    sheet_totals = workbook.add_worksheet('25_Totals_TCO')
    sheet_totals.set_column('A:A', 35)
    sheet_totals.set_column('B:E', 20)
    
    row = 0
    
    # Header
    sheet_totals.merge_range(row, 0, row, 4, '3-Year Total Cost of Ownership', header_format)
    row += 2
    
    # Executive summary
    sheet_totals.write(row, 0, 'Executive Summary', subheader_format)
    row += 1
    
    sheet_totals.write(row, 0, 'Total Delivery Cost', text_format)
    # Reference from phase summaries - will be defined below
    total_delivery_summary_row = row + 1
    row += 1
    
    sheet_totals.write(row, 0, 'Included Capabilities', text_format)
    all_cap_formulas = [f"'4_Scope'!B{scope_rows[f'cap_{cap.id}_included']}" for cap in st.session_state.capabilities]
    sheet_totals.write_formula(row, 1, f"=SUM({','.join(all_cap_formulas)})", number_format)
    row += 2
    
    # 3-Year breakdown
    sheet_totals.write(row, 0, 'Cost Category', header_format)
    sheet_totals.write(row, 1, 'Year 1 (£)', header_format)
    sheet_totals.write(row, 2, 'Year 2 (£)', header_format)
    sheet_totals.write(row, 3, 'Year 3 (£)', header_format)
    sheet_totals.write(row, 4, '3-Year Total (£)', header_format)
    row += 1
    
    # Need to reference the total_phase_delivery_row from each phase summary
    # These are at consistent positions in each phase sheet
    phase1_delivery_ref = f"='22_Phase1_Summary'!B{total_phase_delivery_row}"
    phase2_delivery_ref = f"='23_Phase2_Summary'!B{total_phase_delivery_row}"
    phase3_delivery_ref = f"='24_Phase3_Summary'!B{total_phase_delivery_row}"
    
    phase1_license_ref = f"='22_Phase1_Summary'!B{annual_license_row}"
    phase2_license_ref = f"='23_Phase2_Summary'!B{annual_license_row}"
    phase3_license_ref = f"='24_Phase3_Summary'!B{annual_license_row}"
    
    phase1_infra_ref = f"='22_Phase1_Summary'!B{annual_infra_row}"
    phase2_infra_ref = f"='23_Phase2_Summary'!B{annual_infra_row}"
    phase3_infra_ref = f"='24_Phase3_Summary'!B{annual_infra_row}"
    
    phase1_support_ref = f"='22_Phase1_Summary'!B{support_row}"
    phase2_support_ref = f"='23_Phase2_Summary'!B{support_row}"
    phase3_support_ref = f"='24_Phase3_Summary'!B{support_row}"
    
    # Delivery costs
    sheet_totals.write(row, 0, 'Delivery', text_format)
    sheet_totals.write_formula(row, 1,
        f"={phase1_delivery_ref}*'4_Scope'!B{scope_rows['cost_type_delivery']}",
        currency_format)
    sheet_totals.write_formula(row, 2,
        f"={phase2_delivery_ref}*'4_Scope'!B{scope_rows['cost_type_delivery']}",
        currency_format)
    sheet_totals.write_formula(row, 3,
        f"={phase3_delivery_ref}*'4_Scope'!B{scope_rows['cost_type_delivery']}",
        currency_format)
    sheet_totals.write_formula(row, 4, f"=B{row+1}+C{row+1}+D{row+1}", currency_format)
    delivery_cost_row = row + 1
    row += 1
    
    # Licensing (cumulative)
    sheet_totals.write(row, 0, 'Licensing', text_format)
    sheet_totals.write_formula(row, 1,
        f"={phase1_license_ref}*'4_Scope'!B{scope_rows['cost_type_licensing']}",
        currency_format)
    sheet_totals.write_formula(row, 2,
        f"=({phase1_license_ref}+{phase2_license_ref})*'4_Scope'!B{scope_rows['cost_type_licensing']}",
        currency_format)
    sheet_totals.write_formula(row, 3,
        f"=({phase1_license_ref}+{phase2_license_ref}+{phase3_license_ref})*'4_Scope'!B{scope_rows['cost_type_licensing']}",
        currency_format)
    sheet_totals.write_formula(row, 4, f"=B{row+1}+C{row+1}+D{row+1}", currency_format)
    row += 1
    
    # Infrastructure (cumulative)
    sheet_totals.write(row, 0, 'Infrastructure', text_format)
    sheet_totals.write_formula(row, 1,
        f"={phase1_infra_ref}*'4_Scope'!B{scope_rows['cost_type_infrastructure']}",
        currency_format)
    sheet_totals.write_formula(row, 2,
        f"=({phase1_infra_ref}+{phase2_infra_ref})*'4_Scope'!B{scope_rows['cost_type_infrastructure']}",
        currency_format)
    sheet_totals.write_formula(row, 3,
        f"=({phase1_infra_ref}+{phase2_infra_ref}+{phase3_infra_ref})*'4_Scope'!B{scope_rows['cost_type_infrastructure']}",
        currency_format)
    sheet_totals.write_formula(row, 4, f"=B{row+1}+C{row+1}+D{row+1}", currency_format)
    row += 1
    
    # LLM API costs (calculated from scaling factors)
    total_costs = calculate_total_costs()
    sheet_totals.write(row, 0, 'LLM API', text_format)
    
    # Year 1 LLM costs
    llm_cost_y1 = total_costs['llm_costs_year1']['annual_cost']
    sheet_totals.write_formula(row, 1,
        f"={llm_cost_y1}*'4_Scope'!B{scope_rows['cost_type_llm_api']}",
        currency_format)
    
    # Year 2 LLM costs
    llm_cost_y2 = total_costs['llm_costs_year2']['annual_cost']
    sheet_totals.write_formula(row, 2,
        f"={llm_cost_y2}*'4_Scope'!B{scope_rows['cost_type_llm_api']}",
        currency_format)
    
    # Year 3 LLM costs
    llm_cost_y3 = total_costs['llm_costs_year3']['annual_cost']
    sheet_totals.write_formula(row, 3,
        f"={llm_cost_y3}*'4_Scope'!B{scope_rows['cost_type_llm_api']}",
        currency_format)
    
    sheet_totals.write_formula(row, 4, f"=B{row+1}+C{row+1}+D{row+1}", currency_format)
    row += 1
    
    # Support & Maintenance (cumulative after delivery)
    sheet_totals.write(row, 0, 'Support & Maintenance', text_format)
    sheet_totals.write(row, 1, 0, currency_format)  # No support in Year 1
    sheet_totals.write_formula(row, 2,
        f"={phase1_support_ref}*'4_Scope'!B{scope_rows['cost_type_support_maintenance']}",
        currency_format)
    sheet_totals.write_formula(row, 3,
        f"=({phase1_support_ref}+{phase2_support_ref})*'4_Scope'!B{scope_rows['cost_type_support_maintenance']}",
        currency_format)
    sheet_totals.write_formula(row, 4, f"=B{row+1}+C{row+1}+D{row+1}", currency_format)
    row += 1
    
    # Total
    sheet_totals.write(row, 0, 'TOTAL', subheader_format)
    sheet_totals.write_formula(row, 1, f"=SUM(B{delivery_cost_row}:B{row})", total_format)
    sheet_totals.write_formula(row, 2, f"=SUM(C{delivery_cost_row}:C{row})", total_format)
    sheet_totals.write_formula(row, 3, f"=SUM(D{delivery_cost_row}:D{row})", total_format)
    sheet_totals.write_formula(row, 4, f"=SUM(E{delivery_cost_row}:E{row})", total_format)
    total_tco_row = row + 1
    row += 2
    
    # Update the total delivery summary row reference
    sheet_totals.write_formula(total_delivery_summary_row - 1, 1,
        f"=B{delivery_cost_row}+C{delivery_cost_row}+D{delivery_cost_row}",
        total_format)
    
    # 3-Year TCO summary
    sheet_totals.write(row, 0, '3-YEAR TCO', header_format)
    sheet_totals.write_formula(row, 1, f"=E{total_tco_row}", total_format)
    row += 2
    
    # LLM cost breakdown
    sheet_totals.write(row, 0, 'LLM API Cost Breakdown (Monthly)', header_format)
    sheet_totals.write(row, 1, 'Year 1 (£)', header_format)
    sheet_totals.write(row, 2, 'Year 2 (£)', header_format)
    sheet_totals.write(row, 3, 'Year 3 (£)', header_format)
    row += 1
    
    sheet_totals.write(row, 0, 'Embeddings', text_format)
    sheet_totals.write(row, 1, total_costs['llm_costs_year1']['embedding_cost_monthly'], currency_format)
    sheet_totals.write(row, 2, total_costs['llm_costs_year2']['embedding_cost_monthly'], currency_format)
    sheet_totals.write(row, 3, total_costs['llm_costs_year3']['embedding_cost_monthly'], currency_format)
    row += 1
    
    sheet_totals.write(row, 0, 'Generation', text_format)
    sheet_totals.write(row, 1, total_costs['llm_costs_year1']['generation_cost_monthly'], currency_format)
    sheet_totals.write(row, 2, total_costs['llm_costs_year2']['generation_cost_monthly'], currency_format)
    sheet_totals.write(row, 3, total_costs['llm_costs_year3']['generation_cost_monthly'], currency_format)
    row += 1
    
    sheet_totals.write(row, 0, 'Agent Workflows', text_format)
    sheet_totals.write(row, 1, total_costs['llm_costs_year1']['agent_cost_monthly'], currency_format)
    sheet_totals.write(row, 2, total_costs['llm_costs_year2']['agent_cost_monthly'], currency_format)
    sheet_totals.write(row, 3, total_costs['llm_costs_year3']['agent_cost_monthly'], currency_format)
    row += 1
    
    sheet_totals.write(row, 0, 'TOTAL (Monthly)', subheader_format)
    sheet_totals.write(row, 1, total_costs['llm_costs_year1']['total_monthly'], total_format)
    sheet_totals.write(row, 2, total_costs['llm_costs_year2']['total_monthly'], total_format)
    sheet_totals.write(row, 3, total_costs['llm_costs_year3']['total_monthly'], total_format)
    
    # Close workbook and return
    workbook.close()
    output.seek(0)
    return output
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
        
        # Phase 1 capabilities
        st.markdown("### Phase 1 Capabilities")
        phase1_caps = [c for c in st.session_state.capabilities if c.phase == Phase.PHASE_1]
        for cap in phase1_caps:
            tab_num = 4 + cap.id - 1
            is_included = st.session_state.capability_included.get(cap.id, True)
            icon = "✅" if is_included else "❌"
            if st.button(f"{icon} {cap.id}. {cap.name}", use_container_width=True,
                         type="primary" if st.session_state.current_tab == tab_num else "secondary",
                         key=f"nav_cap_{cap.id}"):
                navigate_to_tab(tab_num)
        
        st.divider()
        
        # Phase 2 capabilities
        st.markdown("### Phase 2 Capabilities")
        phase2_caps = [c for c in st.session_state.capabilities if c.phase == Phase.PHASE_2]
        for cap in phase2_caps:
            tab_num = 4 + cap.id - 1
            is_included = st.session_state.capability_included.get(cap.id, True)
            icon = "✅" if is_included else "❌"
            if st.button(f"{icon} {cap.id}. {cap.name}", use_container_width=True,
                         type="primary" if st.session_state.current_tab == tab_num else "secondary",
                         key=f"nav_cap_{cap.id}"):
                navigate_to_tab(tab_num)
        
        st.divider()
        
        # Phase 3 capabilities
        st.markdown("### Phase 3 Capabilities")
        phase3_caps = [c for c in st.session_state.capabilities if c.phase == Phase.PHASE_3]
        for cap in phase3_caps:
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
        if st.button("📦 Phase 1 Summary", use_container_width=True,
                     type="primary" if st.session_state.current_tab == 21 else "secondary"):
            navigate_to_tab(21)
        
        if st.button("📦 Phase 2 Summary", use_container_width=True,
                     type="primary" if st.session_state.current_tab == 22 else "secondary"):
            navigate_to_tab(22)
        
        if st.button("📦 Phase 3 Summary", use_container_width=True,
                     type="primary" if st.session_state.current_tab == 23 else "secondary"):
            navigate_to_tab(23)
        
        if st.button("💰 Totals & TCO", use_container_width=True,
                     type="primary" if st.session_state.current_tab == 24 else "secondary"):
            navigate_to_tab(24)
        
        st.divider()
        
        # Export button
        st.markdown("### Export")
        
        excel_data = generate_excel_export()
        
        st.download_button(
            label="📥 Download Excel",
            data=excel_data,
            file_name=f"GenAI_Estimation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
            type="primary"
        )
        
        st.divider()
        
        # Quick stats
        st.markdown("### Quick Stats")
        total_costs = calculate_total_costs()
        st.metric("3-Year TCO", f"£{total_costs['three_year_tco']:,.0f}")
        st.metric("Delivery Cost", f"£{total_costs['total_delivery']:,.0f}")
        st.metric("Capabilities", f"{len(total_costs['included_capabilities'])}/17")

# ============================================================================
# NAVIGATION BUTTONS (Bottom of each tab)
# ============================================================================

def render_navigation_buttons():
    """Render Previous/Next navigation buttons at bottom of tab"""
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.session_state.current_tab > 0:
            if st.button("⬅️ Previous", use_container_width=True):
                previous_tab()
    
    with col2:
        st.markdown(f"<center>Tab {st.session_state.current_tab + 1} of 25</center>", unsafe_allow_html=True)
    
    with col3:
        if st.session_state.current_tab < 24:
            if st.button("Next ➡️", use_container_width=True):
                next_tab()

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application entry point"""
    
    # Initialize session state
    initialize_session_state()
    
    # Render sidebar navigation
    render_sidebar()
    
    # Render current tab based on session state
    current_tab = st.session_state.current_tab
    
    # Tab routing
    if current_tab == 0:
        render_tab_0_program_description()
    
    elif current_tab == 1:
        render_tab_1_scaling_factors()
    
    elif current_tab == 2:
        render_tab_2_pricing_factors()
    
    elif current_tab == 3:
        render_tab_3_scope()
    
    # Capability tabs (4-20 map to capability IDs 1-17)
    elif 4 <= current_tab <= 20:
        capability_id = current_tab - 3  # Tab 4 = Capability 1, etc.
        capability = next((c for c in st.session_state.capabilities if c.id == capability_id), None)
        if capability:
            render_capability_tab(capability)
        else:
            st.error(f"Capability {capability_id} not found")
    
    # Phase summary tabs
    elif current_tab == 21:
        render_phase_summary_tab(Phase.PHASE_1)
    
    elif current_tab == 22:
        render_phase_summary_tab(Phase.PHASE_2)
    
    elif current_tab == 23:
        render_phase_summary_tab(Phase.PHASE_3)
    
    # Totals tab
    elif current_tab == 24:
        render_tab_24_totals()
    
    else:
        st.error("Invalid tab index")
    
    # Render navigation buttons at bottom
    st.divider()
    render_navigation_buttons()
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<center><small>GenAI Foundational Components Estimator v1.0 | "
        "GenAI Architecture Team | 2025</small></center>",
        unsafe_allow_html=True
    )

# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    main()