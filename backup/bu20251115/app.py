"""
GenAI Foundational Components - Streamlit Estimation Tool (v3.2)
========================================================================
Compact, flexible estimation interface with dynamic configuration.
Includes config file selector and detailed estimation breakdowns.

Author: GenAI Architecture Team
Version: 3.2
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
from typing import Dict, List, Optional
import json
import os

from estimation_profile import (
    load_configuration, create_calculator, Phase, ImplementationOption,
    Capability, get_blended_day_rate
)

# ============================================================================
# CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="GenAI Foundational Components Estimator",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# SESSION STATE MANAGER
# ============================================================================

class SessionManager:
    """Centralized session state management"""
    
    @staticmethod
    def get_available_configs() -> List[str]:
        """Get list of available JSON config files in current directory"""
        json_files = [f for f in os.listdir('.') if f.endswith('.json')]
        # Prioritize default config
        if 'estimation_config.json' in json_files:
            json_files.remove('estimation_config.json')
            json_files.insert(0, 'estimation_config.json')
        return json_files if json_files else ['estimation_config.json']
   
    @staticmethod
    def load_config_file(config_path: str):
        """Load configuration from specified file"""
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
            
            # Load metadata if it exists
            if '_metadata' in loader.config:
                metadata = loader.config['_metadata']
                
                # Restore capability selections
                if 'selected_capabilities' in metadata:
                    for cap_meta in metadata['selected_capabilities']:
                        cap_id = cap_meta['id']
                        
                        # Restore included status
                        if 'included' in cap_meta:
                            st.session_state.capability_included[cap_id] = cap_meta['included']
                        
                        # Restore implementation option
                        if 'implementation_option' in cap_meta:
                            try:
                                option_value = cap_meta['implementation_option']
                                # Parse option enum
                                if 'Cheap' in option_value:
                                    st.session_state.capability_options[cap_id] = ImplementationOption.CHEAPEST
                                elif 'Balanc' in option_value:
                                    st.session_state.capability_options[cap_id] = ImplementationOption.BALANCED
                                elif 'Best' in option_value or 'Class' in option_value:
                                    st.session_state.capability_options[cap_id] = ImplementationOption.BEST_IN_CLASS
                            except:
                                st.session_state.capability_options[cap_id] = ImplementationOption.BALANCED
                
                # Restore phase inclusions
                if 'phases_included' in metadata:
                    for phase_name, included in metadata['phases_included'].items():
                        for phase in Phase:
                            if phase.value == phase_name:
                                st.session_state.phase_included[phase] = included
                
                # Restore cost type inclusions
                if 'cost_types_included' in metadata:
                    st.session_state.cost_types_included.update(metadata['cost_types_included'])
            else:
                # Initialize with defaults if no metadata
                st.session_state.capability_included = {cap.id: True for cap in capabilities}
                st.session_state.capability_options = {
                    cap.id: ImplementationOption.BALANCED for cap in capabilities
                }
                st.session_state.phase_included = {phase: True for phase in Phase}
                st.session_state.cost_types_included = {
                    'delivery': True,
                    'licensing': True,
                    'infrastructure': True,
                    'llm_api': True,
                    'support_maintenance': True
                }
            
            return True, None
        except Exception as e:
            return False, str(e)
   
   
    
    @staticmethod
    def load_config_file(config_path: str):
        """Load configuration from specified file"""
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
            
            # Initialize capability selections
            st.session_state.capability_included = {cap.id: True for cap in capabilities}
            st.session_state.capability_options = {
                cap.id: ImplementationOption.BALANCED for cap in capabilities
            }
            st.session_state.phase_included = {phase: True for phase in Phase}
            st.session_state.cost_types_included = {
                'delivery': True,
                'licensing': True,
                'infrastructure': True,
                'llm_api': True,
                'support_maintenance': True
            }
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def initialize():
        """Initialize all session state variables"""
        defaults = {
            'current_tab': 0,
            'config_loaded': False,
            'current_config_file': 'estimation_config.json'
        }
        
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
        
        # Load configuration once
        if not st.session_state.config_loaded:
            success, error = SessionManager.load_config_file(st.session_state.current_config_file)
            if not success:
                st.error(f"⚠️ Configuration error: {error}")
                st.stop()

# ============================================================================
# CALCULATION ENGINE
# ============================================================================

class CostEngine:
    """Unified cost calculation engine - CORRECTED to match Excel template"""
    
    def __init__(self):
        self.roles = st.session_state.roles
        self.pricing = st.session_state.pricing
        self.scaling = st.session_state.scaling_factors
        self.blended_rate = st.session_state.blended_rate
    
    def calc_capability(self, cap: Capability, option: ImplementationOption) -> Dict:
        """
        Calculate all costs for a capability - CORRECTED
        
        Changes:
        - Removed capability-level overheads (moved to phase level only)
        - Use scaled effort from calculate_effort() as final value
        - Delivery cost calculated directly from role breakdown × rates
        """
        impl = cap.get_option(option)
        
        # Scaled effort days (this is the FINAL effort from template)
        scaled_effort_days = impl.calculate_effort(self.scaling, 1)
        
        # Delivery cost: sum of (role days × role rate)
        # This matches the "Base Delivery Cost" row in Excel template
        delivery_cost = sum(
            days * self.roles[role_name].day_rate_gbp
            for role_name, days in impl.roles.items()
            if role_name in self.roles
        )
        
        # Annual costs with proper scaling
        annual_license = impl.annual_license_gbp
        annual_infra = impl.calculate_infra(self.scaling, self.pricing, 1) * 12
        
        return {
            'base_delivery_cost': delivery_cost,
            'total_delivery_cost': delivery_cost,  # No overhead at capability level
            'total_effort_days': scaled_effort_days,
            'base_effort_days': impl.base_effort_days,
            'scaled_effort_days': scaled_effort_days,
            'annual_license': annual_license,
            'annual_infrastructure': annual_infra
        }
    
    def calc_phase(self, phase: Phase) -> Dict:
        """Calculate phase-level costs with overheads"""
        # Filter capabilities
        phase_caps = [
            cap for cap in st.session_state.capabilities
            if cap.phase == phase and st.session_state.capability_included.get(cap.id, True)
        ]
        
        # Aggregate capability costs
        totals = {
            'delivery': 0,
            'license': 0,
            'infrastructure': 0,
            'effort_days': 0
        }
        
        for cap in phase_caps:
            option = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
            costs = self.calc_capability(cap, option)
            totals['delivery'] += costs['total_delivery_cost']
            totals['license'] += costs['annual_license']
            totals['infrastructure'] += costs['annual_infrastructure']
            totals['effort_days'] += costs['total_effort_days']
        
        # Phase-level overheads (applied ONCE per phase, not per capability)
        phase_overhead_days = self.pricing.phase_overheads.get(phase.value, 20)
        phase_overhead_cost = phase_overhead_days * self.blended_rate
        
        # Total phase delivery = capabilities + phase overhead
        total_delivery = totals['delivery'] + phase_overhead_cost
        
        # Support & maintenance = 15% of total delivery (from pricing config)
        support_maintenance = total_delivery * self.pricing.support_maintenance_pct
        
        return {
            **totals,
            'phase_overhead_days': phase_overhead_days,
            'phase_overhead_cost': phase_overhead_cost,
            'total_phase_delivery': total_delivery,
            'total_phase_effort_days': totals['effort_days'] + phase_overhead_days,
            'support_maintenance_annual': support_maintenance,
            'num_capabilities': len(phase_caps)
        }
    
    def calc_llm(self) -> Dict:
        """
        Calculate LLM API costs with comprehensive token usage.
        """
        requests = self.scaling.get('requests_per_month', 1)
        prompt_tokens = self.scaling.get('avg_prompt_tokens', 1)
        completion_tokens = self.scaling.get('avg_completion_tokens', 1)
        agent_workflows = self.scaling.get('agent_workflows_per_month', 1)
        docs_ingested = self.scaling.get('documents_per_day', 1)
        
        # 1. Embedding costs (document ingestion)
        chunks_per_day = docs_ingested * 5
        chunks_per_month = chunks_per_day * 30
        avg_chunk_tokens = 512
        embedding_tokens_m = (chunks_per_month * avg_chunk_tokens) / 1_000_000
        embedding_monthly = embedding_tokens_m * 0.025
        
        # 2. Generation costs (user queries)
        input_tokens_m = (requests * prompt_tokens) / 1_000_000
        output_tokens_m = (requests * completion_tokens) / 1_000_000
        
        generation_monthly = (
            input_tokens_m * self.pricing.llm_input_default +
            output_tokens_m * self.pricing.llm_output_default
        )
        
        # 3. Agent workflow costs
        agent_monthly = 0
        if agent_workflows > 0:
            avg_calls_per_workflow = 8
            agent_tokens_m = (agent_workflows * avg_calls_per_workflow * (prompt_tokens + completion_tokens)) / 1_000_000
            avg_cost = (self.pricing.llm_input_default + self.pricing.llm_output_default) / 2
            agent_monthly = agent_tokens_m * avg_cost
        
        # 4. Reranking costs
        reranking_requests = requests * 0.30
        reranking_tokens_per_request = 200
        reranking_tokens_m = (reranking_requests * reranking_tokens_per_request * 10) / 1_000_000
        reranking_monthly = reranking_tokens_m * self.pricing.llm_input_default
        
        total_monthly = embedding_monthly + generation_monthly + agent_monthly + reranking_monthly
        
        return {
            'embedding_monthly': embedding_monthly,
            'generation_monthly': generation_monthly,
            'agent_monthly': agent_monthly,
            'reranking_monthly': reranking_monthly,
            'total_monthly': total_monthly,
            'annual': total_monthly * 12,
            'annual_cost': total_monthly * 12,
            'embedding_tokens_m': embedding_tokens_m,
            'input_tokens_m': input_tokens_m,
            'output_tokens_m': output_tokens_m
        }
    
    def calc_storage(self) -> Dict:
        """Calculate comprehensive storage costs - included in infrastructure"""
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
        """Calculate compute costs - included in infrastructure"""
        requests = self.scaling.get('requests_per_month', 1)
        active_users = self.scaling.get('active_users', 1)
        
        baseline_vcpus = (requests / 1_000_000) * 10
        user_vcpus = (active_users / 1000) * 2
        total_vcpus = baseline_vcpus + user_vcpus
        
        hours_per_month = 730
        compute_monthly = total_vcpus * hours_per_month * self.pricing.compute_vcpu_hour
        
        return {
            'vcpus_needed': total_vcpus,
            'baseline_vcpus': baseline_vcpus,
            'user_vcpus': user_vcpus,
            'compute_monthly': compute_monthly,
            'compute_annual': compute_monthly * 12
        }
    
    def calc_total(self) -> Dict:
        """Calculate total program costs with comprehensive breakdown"""
        # Phase costs
        phase_costs = {
            phase: self.calc_phase(phase) if st.session_state.phase_included.get(phase, True)
            else self._zero_phase_costs()
            for phase in Phase
        }
        
        # LLM costs
        llm = self.calc_llm()
        
        # Storage costs (centralized, not per capability)
        storage = self.calc_storage()
        
        # Compute costs (centralized, not per capability)
        compute = self.calc_compute()
        
        # Aggregates
        total_delivery = sum(p['total_phase_delivery'] for p in phase_costs.values())
        total_effort = sum(p['total_phase_effort_days'] for p in phase_costs.values())
        annual_license = sum(p['license'] for p in phase_costs.values())
        annual_infra = sum(p['infrastructure'] for p in phase_costs.values())
        annual_support = sum(p['support_maintenance_annual'] for p in phase_costs.values())
        
        # Add centralized infrastructure (storage + compute)
        annual_storage = storage['total_storage_annual']
        annual_compute = compute['compute_annual']
        
        # Apply cost type filters
        filters = st.session_state.cost_types_included
        if not filters.get('delivery', True): total_delivery = 0
        if not filters.get('licensing', True): annual_license = 0
        if not filters.get('infrastructure', True):
            annual_infra = 0
            annual_storage = 0
            annual_compute = 0
        if not filters.get('llm_api', True): llm['annual'] = 0
        if not filters.get('support_maintenance', True): annual_support = 0
        
        # Total infrastructure = capability-specific + centralized storage + centralized compute
        total_annual_infra = annual_infra + annual_storage + annual_compute
        
        annual_run = annual_license + total_annual_infra + llm['annual'] + annual_support
        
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
            'total_cost': total_delivery + annual_run,
            'included_capabilities': [
                c for c in st.session_state.capabilities
                if st.session_state.capability_included.get(c.id, True)
            ]
        }
    
    @staticmethod
    def _zero_phase_costs() -> Dict:
        """Return zero costs for excluded phase"""
        return {
            'delivery': 0, 'license': 0, 'infrastructure': 0, 'effort_days': 0,
            'phase_overhead_days': 0, 'phase_overhead_cost': 0,
            'total_phase_delivery': 0, 'total_phase_effort_days': 0,
            'support_maintenance_annual': 0, 'num_capabilities': 0
        }

# ============================================================================
# FIXED STATS BAR
# ============================================================================

def add_fixed_quick_stats():
    """Add fixed quick stats banner at top of page"""
    st.markdown("""
        <style>
        /* Fixed stats banner */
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
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }
        
        .stat-box {
            text-align: center;
            padding: 5px 15px;
            border-right: 1px solid rgba(255, 255, 255, 0.3);
        }
        
        .stat-box:last-child {
            border-right: none;
        }
        
        .stat-label {
            font-size: 11px;
            opacity: 0.9;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            font-weight: 500;
            margin-bottom: 3px;
        }
        
        .stat-value {
            font-size: 24px;
            font-weight: 700;
            letter-spacing: -0.5px;
        }
        
        .stat-subtext {
            font-size: 9px;
            opacity: 0.8;
            margin-top: 2px;
        }
        
        /* Push content down to avoid overlap */
        .main .block-container {
            padding-top: 100px !important;
        }
        
        /* Hide Streamlit header to prevent overlap */
        header[data-testid="stHeader"] {
            display: none;
        }
        
        /* Responsive */
        @media (max-width: 768px) {
            .fixed-stats-banner {
                flex-direction: column;
                padding: 10px;
            }
            .stat-box {
                border-right: none;
                border-bottom: 1px solid rgba(255, 255, 255, 0.3);
                padding: 8px 0;
                width: 100%;
            }
            .stat-box:last-child {
                border-bottom: none;
            }
            .stat-value {
                font-size: 20px;
            }
        }
        </style>
    """, unsafe_allow_html=True)
    
    try:
        # Calculate totals
        engine = CostEngine()
        totals = engine.calc_total()
        
        # Render fixed banner
        stats_html = f"""
        <div class="fixed-stats-banner">
            <div class="stat-box">
                <div class="stat-label">Total Program</div>
                <div class="stat-value">£{totals['total_cost']:,.0f}</div>
                <div class="stat-subtext">Delivery + Year 1</div>
            </div>
            <div class="stat-box">
                <div class="stat-label">Delivery</div>
                <div class="stat-value">£{totals['total_delivery']:,.0f}</div>
                <div class="stat-subtext">One-time cost</div>
            </div>
            <div class="stat-box">
                <div class="stat-label">Annual Run</div>
                <div class="stat-value">£{totals['annual_run_cost']:,.0f}</div>
                <div class="stat-subtext">Yearly operations</div>
            </div>
            <div class="stat-box">
                <div class="stat-label">Capabilities</div>
                <div class="stat-value">{len(totals['included_capabilities'])}/17</div>
                <div class="stat-subtext">Included in estimate</div>
            </div>
        </div>
        """
        
        st.markdown(stats_html, unsafe_allow_html=True)
        
    except Exception as e:
        # Fallback if calculation fails
        st.markdown(f"""
        <div class="fixed-stats-banner">
            <div class="stat-box">
                <div class="stat-label">Quick Stats</div>
                <div class="stat-value">Loading...</div>
                <div class="stat-subtext">{str(e)[:50]}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ============================================================================
# UI COMPONENTS
# ============================================================================

class UIComponents:
    """Reusable UI components"""
    
    @staticmethod
    def metric_card(label: str, value: str, help_text: str = ""):
        """Standardized metric display"""
        st.metric(label, value, help=help_text)
    
    @staticmethod
    def cost_table(data: List[Dict], title: str = ""):
        """Standardized cost table"""
        if title:
            st.markdown(f"**{title}**")
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True, hide_index=True)
    
    @staticmethod
    def donut_chart(labels: List[str], values: List[float], title: str):
        """Standardized donut chart"""
        fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=0.3)])
        fig.update_layout(title=title, height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    @staticmethod
    def parameter_input(label: str, key: str, value: int, step: int = 1000, help_text: str = ""):
        """Standardized number input"""
        return st.number_input(label, value=value, min_value=0, step=step, key=key, help=help_text)

# ============================================================================
# TAB RENDERERS
# ============================================================================

class TabRenderer:
    """Centralized tab rendering - Year 1 only"""
    
    def __init__(self):
        self.engine = CostEngine()
        self.ui = UIComponents()
    
    def render_overview(self):
        """Tab 0: Program Description with Config Selector"""
        st.title("🤖 GenAI Foundational Components Estimator")
        
        # Configuration File Selector
        st.markdown("---")
        st.markdown("### ⚙️ Configuration Management")
        
        # Row 1: Select and Load
        col1, col2 = st.columns([3, 1])
        
        with col1:
            available_configs = SessionManager.get_available_configs()
            current_config = st.session_state.get('current_config_file', 'estimation_config.json')
            
            if current_config not in available_configs:
                available_configs.insert(0, current_config)
            
            selected_config = st.selectbox(
                "📁 Select Estimation Profile",
                options=available_configs,
                index=available_configs.index(current_config) if current_config in available_configs else 0,
                help="Choose a JSON configuration file from the current directory",
                key="config_selector"
            )
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔄 Load", type="primary", use_container_width=True):
                if selected_config != st.session_state.current_config_file:
                    with st.spinner(f"Loading {selected_config}..."):
                        success, error = SessionManager.load_config_file(selected_config)
                        if success:
                            st.success(f"✅ Loaded: {selected_config}")
                            st.rerun()
                        else:
                            st.error(f"❌ Error: {error}")
                else:
                    st.info("ℹ️ Already loaded")
        
        # Row 2: Upload and Save
        col1, col2, col3 = st.columns([2, 2, 2])
        
        with col1:
            uploaded_file = st.file_uploader(
                "📤 Upload Config",
                type=['json'],
                help="Upload a JSON configuration file",
                label_visibility="collapsed"
            )
            
            if uploaded_file is not None:
                try:
                    config_data = json.load(uploaded_file)
                    
                    # Save to disk
                    new_filename = uploaded_file.name
                    with open(new_filename, 'w') as f:
                        json.dump(config_data, f, indent=2)
                    
                    st.success(f"✅ Uploaded: {new_filename}")
                    
                    # Auto-load
                    if st.button("Load uploaded config", key="load_uploaded"):
                        success, error = SessionManager.load_config_file(new_filename)
                        if success:
                            st.rerun()
                        else:
                            st.error(f"Error: {error}")
                except Exception as e:
                    st.error(f"❌ Upload failed: {str(e)}")
        
        with col2:
            # Save current configuration
            new_config_name = st.text_input(
                "💾 Save As",
                placeholder="my_config.json",
                help="Save current settings to a new file",
                label_visibility="collapsed"
            )
            
            if st.button("💾 Save", use_container_width=True, disabled=not new_config_name):
                if new_config_name:
                    if not new_config_name.endswith('.json'):
                        new_config_name += '.json'
                    
                    try:
                        # Get current config
                        current_config_data = st.session_state.config_loader.config
                        
                        # Update with current session state
                        current_config_data['scaling_defaults'] = {
                            attr: getattr(st.session_state.scaling_factors, attr)
                            for attr in ['active_users', 'requests_per_month', 'document_corpus_gb',
                                        'documents_per_day', 'avg_prompt_tokens', 'avg_completion_tokens',
                                        'agent_workflows_per_month']
                        }
                        
                        # Save to file
                        with open(new_config_name, 'w') as f:
                            json.dump(current_config_data, f, indent=2)
                        
                        st.success(f"✅ Saved: {new_config_name}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Save failed: {str(e)}")
        
        with col3:
            # Download current config
            try:
                config_json = json.dumps(st.session_state.config_loader.config, indent=2)
                
                st.download_button(
                    "⬇️ Download",
                    data=config_json,
                    file_name=f"config_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                    mime="application/json",
                    use_container_width=True,
                    help="Download current configuration"
                )
            except:
                st.button("⬇️ Download", disabled=True, use_container_width=True)
        
        # Display current config info
        st.info(f"""
        **Active Configuration:** `{st.session_state.current_config_file}`
        
        - **Capabilities:** {len(st.session_state.capabilities)}
        - **Roles:** {len(st.session_state.roles)}
        - **Blended Rate:** £{st.session_state.blended_rate:,.0f}/day
        - **Last Modified:** {self._get_file_modified_time(st.session_state.current_config_file)}
        """)
        
        # Config file management
        with st.expander("📝 Configuration File Guide"):
            st.markdown("""
            ### Managing Configuration Files
            
            **Quick Actions:**
            1. **Switch Profile**: Select from dropdown → Click "Load"
            2. **Upload Profile**: Use "Upload Config" to add external files
            3. **Save Changes**: Enter name → Click "Save" to create new profile
            4. **Download**: Click "Download" to backup current settings
            
            **Use Cases:**
            - 📁 **Client-Specific**: `config_client_abc.json`, `config_client_xyz.json`
            - 🌍 **Regional**: `config_uk.json`, `config_us.json`, `config_eu.json`
            - 📊 **Scenarios**: `config_baseline.json`, `config_optimistic.json`, `config_conservative.json`
            - 🧪 **Testing**: `config_test.json`, `config_poc.json`
            
            **File Structure:**
            ```json
            {
              "roles": { ... },              // Team day rates
              "pricing_rules": { ... },      // Infrastructure costs
              "scaling_defaults": { ... },   // Usage parameters
              "capabilities": [ ... ]        // 17 components
            }
            ```
            
            **Tips:**
            - Changes in Scaling/Pricing tabs modify the active config
            - Use "Save As" to preserve different scenarios
            - Upload configs shared by team members
            - Download before major changes (backup)
            """)
            
            # Show available configs with metadata
            st.markdown("---")
            st.markdown("**Available Configurations:**")
            
            config_table = []
            for config_file in available_configs:
                try:
                    file_size = os.path.getsize(config_file) / 1024
                    mod_time = os.path.getmtime(config_file)
                    mod_date = datetime.fromtimestamp(mod_time).strftime('%Y-%m-%d %H:%M')
                    
                    is_current = "✅" if config_file == st.session_state.current_config_file else ""
                    
                    config_table.append({
                        '': is_current,
                        'File': config_file,
                        'Size': f"{file_size:.1f} KB",
                        'Modified': mod_date
                    })
                except Exception as e:
                    config_table.append({
                        '': '',
                        'File': config_file,
                        'Size': 'N/A',
                        'Modified': 'Error'
                    })
            
            if config_table:
                config_df = pd.DataFrame(config_table)
                st.dataframe(config_df, use_container_width=True, hide_index=True)
        
        # Configuration comparison
        if len(available_configs) > 1:
            with st.expander("📊 Compare Configurations"):
                self._render_config_comparison(available_configs)
        
        st.markdown("---")
        
        # Rest of overview content
        st.markdown("""
        ## Overview
        Estimate costs for implementing a comprehensive GenAI platform across 3 phases.
        
        ### Features
        - ✅ **17 Foundational Capabilities** across orchestration, data, retrieval, governance
        - ✅ **3 Implementation Options** (Cheapest, Balanced, Best-in-Class)
        - ✅ **3 Phases** spanning 18 months
        - ✅ **Scalable Infrastructure** based on usage parameters
        - ✅ **LLM API Cost Calculations**
        - ✅ **Complete Cost Breakdown**
        
        ### How to Use
        1. **Select Configuration** (above) - Choose or create an estimation profile
        2. Configure **Scaling Factors** (Tab 1)
        3. Review **Pricing Factors** (Tab 2)
        4. Define **Scope** (Tab 3)
        5. Select **Implementation Options** per capability (Tabs 4-20)
        6. Review **Summaries** (Tabs 21-24) and export
        
        **Note:** All estimates are for Year 1 steady-state operations.
        """)
        
        st.divider()
        
        # Quick stats
        totals = self.engine.calc_total()
        cols = st.columns(4)
        metrics = [
            ("Total Delivery", f"£{totals['total_delivery']:,.0f}", "One-time development"),
            ("Annual Run Cost", f"£{totals['annual_run_cost']:,.0f}", "Year 1 operations"),
            ("Total Program", f"£{totals['total_cost']:,.0f}", "Delivery + Year 1"),
            ("Capabilities", f"{len(totals['included_capabilities'])}/{len(st.session_state.capabilities)}", "Included")
        ]
        
        for col, (label, value, help_text) in zip(cols, metrics):
            with col:
                self.ui.metric_card(label, value, help_text)
    
    def _get_file_modified_time(self, filename: str) -> str:
        """Get file modification time"""
        try:
            mod_time = os.path.getmtime(filename)
            return datetime.fromtimestamp(mod_time).strftime('%Y-%m-%d %H:%M')
        except:
            return "Unknown"
    
    def _render_config_comparison(self, available_configs: List[str]):
        """Render comparison table of different configurations"""
        from estimation_profile import ConfigLoader
        
        comparison_data = []
        
        for config_file in available_configs[:5]:  # Limit to 5
            try:
                loader = ConfigLoader(config_file)
                roles = loader.get_roles()
                capabilities = loader.get_capabilities()
                scaling = loader.get_scaling_defaults()
                
                blended_rate = sum(r.day_rate_gbp for r in roles.values()) / len(roles) if roles else 0
                
                is_current = "✅" if config_file == st.session_state.current_config_file else ""
                
                comparison_data.append({
                    '': is_current,
                    'Configuration': config_file,
                    'Capabilities': len(capabilities),
                    'Roles': len(roles),
                    'Blended Rate': f"£{blended_rate:,.0f}",
                    'Users (Y1)': f"{scaling.get('active_users', 1):,}",
                    'Corpus (Y1)': f"{scaling.get('document_corpus_gb', 1):,} GB"
                })
            except Exception as e:
                comparison_data.append({
                    '': '',
                    'Configuration': config_file,
                    'Capabilities': 'Error',
                    'Roles': 'Error',
                    'Blended Rate': 'Error',
                    'Users (Y1)': 'Error',
                    'Corpus (Y1)': str(e)[:20]
                })
        
        if comparison_data:
            comparison_df = pd.DataFrame(comparison_data)
            st.dataframe(comparison_df, use_container_width=True, hide_index=True)
            
            st.info("💡 **Tip:** Create custom configurations for different clients, regions, or scenarios.")
    
    def render_scaling(self):
        """Tab 1: Scaling Factors - Year 1 only"""
        st.title("📊 Scaling Factors")
        st.markdown("Configure Year 1 usage parameters that drive infrastructure sizing and costs.")
        
        scaling = st.session_state.scaling_factors
        
        # Define parameter groups
        param_groups = [
            ("User & Request Volumes", [
                ("Active Users", 'active_users', 1000, "Concurrent platform users"),
                ("Requests/Month", 'requests_per_month', 100000, "API calls to GenAI services")
            ]),
            ("Data Volumes", [
                ("Document Corpus (GB)", 'document_corpus_gb', 100, "Total indexed content"),
                ("Documents/Day", 'documents_per_day', 1000, "New content processing rate")
            ]),
            ("Token Usage", [
                ("Avg Prompt Tokens", 'avg_prompt_tokens', 100, "Context window usage"),
                ("Avg Completion Tokens", 'avg_completion_tokens', 50, "Generated response length")
            ]),
            ("Agent Workflows", [
                ("Workflows/Month", 'agent_workflows_per_month', 10000, "Autonomous task executions")
            ])
        ]
        
        # Render parameter inputs - Year 1 only (index 0)
        for group_title, params in param_groups:
            st.subheader(group_title)
            
            for label, attr, step, help_text in params:
                values = getattr(scaling, attr)
                values[0] = self.ui.parameter_input(
                    label,
                    f"{attr}_y1",
                    values[0],
                    step,
                    help_text
                )
            
            st.divider()
        
        if st.button("💾 Save Scaling Factors", type="primary"):
            st.success("✅ Saved successfully!")
            st.rerun()
    
    def render_pricing(self):
        """Tab 2: Pricing Factors"""
        st.title("💰 Pricing Factors")
        
        # Role rates
        st.subheader("👔 Role Day Rates")
        role_data = [
            {'Role': name, 'Day Rate (£)': f"£{role.day_rate_gbp:,.0f}", 
             'Annual (£)': f"£{role.annual_rate_gbp:,.0f}"}
            for name, role in st.session_state.roles.items()
        ]
        self.ui.cost_table(role_data)
        
        st.info(f"💡 Blended rate: £{st.session_state.blended_rate:,.0f}/day")
        
        st.divider()
        
        # Infrastructure pricing
        st.subheader("☁️ Infrastructure Unit Costs")
        pricing = st.session_state.pricing
        
        col1, col2 = st.columns(2)
        with col1:
            pricing.compute_vcpu_hour = st.number_input("Compute (vCPU-hour)", value=float(pricing.compute_vcpu_hour), step=0.01, format="%.3f")
            pricing.storage_gb_month = st.number_input("Storage (GB/month)", value=float(pricing.storage_gb_month), step=0.01, format="%.3f")
        with col2:
            pricing.vector_db_gb_month = st.number_input("Vector DB (GB/month)", value=float(pricing.vector_db_gb_month), step=0.01, format="%.2f")
        
        st.divider()
        
        # LLM pricing
        st.subheader("🧠 LLM API Costs (per 1M tokens)")
        col1, col2 = st.columns(2)
        with col1:
            pricing.llm_input_default = st.number_input("Input", value=float(pricing.llm_input_default), step=0.1)
        with col2:
            pricing.llm_output_default = st.number_input("Output", value=float(pricing.llm_output_default), step=0.1)
        
        st.divider()
        
        # Support
        st.subheader("🔧 Support & Maintenance")
        pricing.support_maintenance_pct = st.slider(
            "% of delivery cost", 0.0, 0.5, float(pricing.support_maintenance_pct), 0.05
        )
        
        if st.button("💾 Save Pricing", type="primary"):
            st.session_state.blended_rate = get_blended_day_rate(st.session_state.roles)
            st.success("✅ Saved!")
            st.rerun()
    
    def render_scope(self):
        """Tab 3: Scope - with phase reassignment"""
        st.title("📋 Scope Configuration")
        
        st.markdown("""
        Configure which capabilities and cost types to include in your estimate.
        You can also reassign capabilities to different phases.
        """)
        
        # Cost types
        st.markdown("---")
        st.subheader("💰 Cost Categories")
        cost_types = {
            'delivery': ('💼 Delivery Effort', 'One-time development'),
            'licensing': ('📜 Licensing', 'Annual software licenses'),
            'infrastructure': ('☁️ Infrastructure', 'Cloud hosting'),
            'llm_api': ('🧠 LLM API', 'Token consumption'),
            'support_maintenance': ('🔧 Support & Maintenance', '% of delivery')
        }
        
        col1, col2 = st.columns(2)
        for idx, (key, (label, help_text)) in enumerate(cost_types.items()):
            col = col1 if idx < 3 else col2
            with col:
                st.session_state.cost_types_included[key] = st.checkbox(
                    label, 
                    value=st.session_state.cost_types_included[key], 
                    help=help_text,
                    key=f"cost_type_{key}"
                )
        
        st.markdown("---")
        
        # Phase inclusion
        st.subheader("📅 Phase Inclusion")
        cols = st.columns(3)
        phase_labels = ["Phase 1: Core (M1-6)", "Phase 2: Advanced (M7-12)", "Phase 3: Next-Gen (M13-18)"]
        
        for col, phase, label in zip(cols, Phase, phase_labels):
            with col:
                st.session_state.phase_included[phase] = st.checkbox(
                    label, 
                    value=st.session_state.phase_included[phase],
                    key=f"phase_include_{phase.value}"
                )
        
        st.markdown("---")
        
        # Capability management with phase reassignment
        st.subheader("🔧 Capability Management & Phase Assignment")
        
        st.info("""
        **💡 Tip:** You can reassign capabilities to different phases to model alternative delivery timelines.
        Changes are saved when you click "Save Configuration to JSON" at the bottom.
        """)
        
        # Group capabilities by current phase
        capabilities_by_phase = {phase: [] for phase in Phase}
        for cap in st.session_state.capabilities:
            capabilities_by_phase[cap.phase].append(cap)
        
        # Render capabilities grouped by phase
        for phase in Phase:
            with st.expander(f"**{phase.value}** - {len(capabilities_by_phase[phase])} capabilities", expanded=True):
                caps_in_phase = capabilities_by_phase[phase]
                
                if not caps_in_phase:
                    st.info(f"No capabilities currently assigned to {phase.value}")
                    continue
                
                # Create table data
                cap_data = []
                for cap in caps_in_phase:
                    cap_data.append({
                        'ID': cap.id,
                        'Name': cap.name,
                        'Domain': cap.domain,
                        'Included': st.session_state.capability_included.get(cap.id, True)
                    })
                
                # Display table
                cap_df = pd.DataFrame(cap_data)
                st.dataframe(cap_df, use_container_width=True, hide_index=True)
                
                # Individual capability controls
                st.markdown("**Configure Individual Capabilities:**")
                
                for cap in caps_in_phase:
                    col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                    
                    with col1:
                        st.markdown(f"**{cap.id}. {cap.name}**")
                    
                    with col2:
                        # Phase reassignment dropdown
                        current_phase_idx = list(Phase).index(cap.phase)
                        new_phase = st.selectbox(
                            "Assign to Phase",
                            options=list(Phase),
                            index=current_phase_idx,
                            format_func=lambda x: x.value,
                            key=f"phase_select_{cap.id}",
                            label_visibility="collapsed"
                        )
                        
                        # Update capability phase if changed
                        if new_phase != cap.phase:
                            cap.phase = new_phase
                            st.session_state[f"phase_changed_{cap.id}"] = True
                    
                    with col3:
                        # Implementation option
                        current_option = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
                        st.session_state.capability_options[cap.id] = st.selectbox(
                            "Implementation",
                            options=list(ImplementationOption),
                            index=list(ImplementationOption).index(current_option),
                            format_func=lambda x: x.value,
                            key=f"impl_select_{cap.id}",
                            label_visibility="collapsed"
                        )
                    
                    with col4:
                        # Include/exclude toggle
                        st.session_state.capability_included[cap.id] = st.checkbox(
                            "Include",
                            value=st.session_state.capability_included.get(cap.id, True),
                            key=f"include_checkbox_{cap.id}",
                            label_visibility="collapsed"
                        )
                
                st.markdown("---")
        
        st.markdown("---")
        
        # Quick actions
        st.subheader("⚡ Quick Actions")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("✅ Include All", use_container_width=True):
                for cap in st.session_state.capabilities:
                    st.session_state.capability_included[cap.id] = True
                for phase in Phase:
                    st.session_state.phase_included[phase] = True
                for key in st.session_state.cost_types_included:
                    st.session_state.cost_types_included[key] = True
                st.success("All included!")
                st.rerun()
        
        with col2:
            if st.button("❌ Exclude All Capabilities", use_container_width=True):
                for cap in st.session_state.capabilities:
                    st.session_state.capability_included[cap.id] = False
                st.warning("All capabilities excluded!")
                st.rerun()
        
        with col3:
            if st.button("🔄 Reset to Defaults", use_container_width=True):
                # Reload original configuration
                success, error = SessionManager.load_config_file(st.session_state.current_config_file)
                if success:
                    st.success("Reset to original configuration!")
                    st.rerun()
                else:
                    st.error(f"Error resetting: {error}")
        
        with col4:
            if st.button("🔀 Set All to Balanced", use_container_width=True):
                for cap in st.session_state.capabilities:
                    st.session_state.capability_options[cap.id] = ImplementationOption.BALANCED
                st.success("All set to Balanced!")
                st.rerun()
        
        st.markdown("---")
        
        # Save configuration section
        st.subheader("💾 Save Configuration")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            save_filename = st.text_input(
                "Save current scope and phase assignments to JSON",
                value=st.session_state.current_config_file,
                help="Enter filename to save configuration (will overwrite if exists)",
                key="scope_save_filename"
            )
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("💾 Save to JSON", type="primary", use_container_width=True):
                if save_filename:
                    if not save_filename.endswith('.json'):
                        save_filename += '.json'
                    
                    try:
                        # Save current configuration with updated phases
                        success, message = self._save_scope_configuration(save_filename)
                        if success:
                            st.success(f"✅ {message}")
                            st.balloons()
                        else:
                            st.error(f"❌ {message}")
                    except Exception as e:
                        st.error(f"❌ Save failed: {str(e)}")
                else:
                    st.warning("Please enter a filename")
        
        # Show what will be saved
        with st.expander("📄 Preview Configuration Changes"):
            st.markdown("**Phase Assignments:**")
            
            phase_summary = {phase: [] for phase in Phase}
            for cap in st.session_state.capabilities:
                phase_summary[cap.phase].append(f"{cap.id}. {cap.name}")
            
            for phase, caps in phase_summary.items():
                if caps:
                    st.markdown(f"**{phase.value}** ({len(caps)} capabilities):")
                    for cap_name in caps:
                        st.markdown(f"  - {cap_name}")
            
            st.markdown("---")
            st.markdown("**Included Capabilities:**")
            included = [f"{cap.id}. {cap.name}" for cap in st.session_state.capabilities 
                       if st.session_state.capability_included.get(cap.id, True)]
            st.markdown(f"{len(included)} of {len(st.session_state.capabilities)} capabilities included")
            
            st.markdown("---")
            st.markdown("**Implementation Options:**")
            option_counts = {}
            for cap in st.session_state.capabilities:
                option = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
                option_counts[option.value] = option_counts.get(option.value, 0) + 1
            
            for option, count in option_counts.items():
                st.markdown(f"- **{option}**: {count} capabilities")
    
    def _save_scope_configuration(self, filename: str) -> tuple:
        """Save current scope configuration including phase reassignments to JSON"""
        try:
            # Get current config
            config_data = st.session_state.config_loader.config.copy()
            
            # Update capabilities with current phase assignments
            for cap_idx, cap in enumerate(st.session_state.capabilities):
                if cap_idx < len(config_data['capabilities']):
                    # Update phase in config
                    config_data['capabilities'][cap_idx]['phase'] = cap.phase.value
            
            # Update scaling factors
            config_data['scaling_defaults'] = {
                attr: getattr(st.session_state.scaling_factors, attr)
                for attr in ['active_users', 'requests_per_month', 'document_corpus_gb',
                            'documents_per_day', 'avg_prompt_tokens', 'avg_completion_tokens',
                            'agent_workflows_per_month']
            }
            
            # Update pricing rules
            pricing = st.session_state.pricing
            config_data['pricing_rules'] = {
                'compute_vcpu_hour': pricing.compute_vcpu_hour,
                'storage_gb_month': pricing.storage_gb_month,
                'vector_db_gb_month': pricing.vector_db_gb_month,
                'llm_input_default': pricing.llm_input_default,
                'llm_output_default': pricing.llm_output_default,
                'support_maintenance_pct': pricing.support_maintenance_pct,
                'infrastructure_setup_days': pricing.infrastructure_setup_days,
                'security_assessment_days': pricing.security_assessment_days,
                'compliance_documentation_days': pricing.compliance_documentation_days,
                'complexity_multipliers': pricing.complexity_multipliers,
                'phase_overheads': pricing.phase_overheads
            }
            
            # Add metadata about current selections (as comments in a separate key)
            config_data['_metadata'] = {
                'last_modified': datetime.now().isoformat(),
                'selected_capabilities': [
                    {
                        'id': cap.id,
                        'name': cap.name,
                        'included': st.session_state.capability_included.get(cap.id, True),
                        'implementation_option': st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED).value,
                        'phase': cap.phase.value
                    }
                    for cap in st.session_state.capabilities
                ],
                'phases_included': {phase.value: st.session_state.phase_included.get(phase, True) for phase in Phase},
                'cost_types_included': st.session_state.cost_types_included
            }
            
            # Save to file
            with open(filename, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            # Update session state to reflect saved file
            st.session_state.current_config_file = filename
            
            return True, f"Configuration saved to {filename}"
            
        except Exception as e:
            return False, f"Failed to save: {str(e)}"
    
    def render_capability(self, cap: Capability):
        """Render capability detail tab with side-by-side comparison"""
        # Header
        col1, col2 = st.columns([4, 1])
        with col1:
            st.title(f"#{cap.id}: {cap.name}")
        with col2:
            st.session_state.capability_included[cap.id] = st.checkbox(
                "Include", 
                value=st.session_state.capability_included.get(cap.id, True),
                key=f"include_{cap.id}"
            )
        
        # Metadata
        cols = st.columns(3)
        with cols[0]: st.info(f"**Phase**: {cap.phase.value}")
        with cols[1]: st.info(f"**Domain**: {cap.domain}")
        with cols[2]:
            selected = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
            st.info(f"**Selected**: {selected.value}")
        
        # Description
        st.markdown("### Description")
        st.markdown(cap.description)
        
        st.markdown("### Key Features")
        for feature in cap.key_features:
            st.markdown(f"- {feature}")
        
        st.divider()
        
        # ESTIMATION FACTORS EXPLANATION
        st.markdown("### 📐 Estimation Factors")
        st.info("""
        **How costs are calculated for this capability:**
        
        This section explains the key factors that influence the estimates you see below.
        """)
        
        # Get current selection for detailed breakdown
        current_option = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
        current_impl = cap.get_option(current_option)
        current_costs = self.engine.calc_capability(cap, current_option)
        
        with st.expander("🔍 **View Detailed Estimation Breakdown**", expanded=False):
            st.markdown("#### 1️⃣ Base Effort (from configuration)")
            st.markdown(f"""
            - **Base effort days**: {current_impl.base_effort_days} days
            - **Complexity**: {current_impl.complexity.value}
            - **Source**: Defined in `estimation_config.json` based on historical project data
            """)
            
            st.markdown("#### 2️⃣ Scaling Adjustments (Year 1)")
            scaling = st.session_state.scaling_factors
            active_users = scaling.get('active_users', 1)
            corpus_gb = scaling.get('document_corpus_gb', 1)
            
            # Calculate scaling factors (same logic as calculate_effort)
            if active_users < 1000:
                user_factor = 1.0
                user_tier = "< 1K users"
            elif active_users < 5000:
                user_factor = 1.15
                user_tier = "1K-5K users"
            elif active_users < 10000:
                user_factor = 1.30
                user_tier = "5K-10K users"
            elif active_users < 25000:
                user_factor = 1.50
                user_tier = "10K-25K users"
            else:
                user_factor = 1.75
                user_tier = "25K+ users"
            
            if corpus_gb < 100:
                data_factor = 1.0
                data_tier = "< 100GB"
            elif corpus_gb < 500:
                data_factor = 1.10
                data_tier = "100-500GB"
            elif corpus_gb < 1000:
                data_factor = 1.20
                data_tier = "500GB-1TB"
            elif corpus_gb < 2500:
                data_factor = 1.35
                data_tier = "1-2.5TB"
            else:
                data_factor = 1.50
                data_tier = "2.5TB+"
            
            total_scaling = user_factor * data_factor
            
            st.markdown(f"""
            **User Volume Impact:**
            - Active users: **{active_users:,}** ({user_tier})
            - Scaling factor: **{user_factor:.2f}x**
            - Rationale: More users require additional integration testing, performance optimization, and concurrent load handling
            
            **Data Volume Impact:**
            - Document corpus: **{corpus_gb:,} GB** ({data_tier})
            - Scaling factor: **{data_factor:.2f}x**
            - Rationale: Larger datasets require more robust indexing, data quality validation, and pipeline optimization
            
            **Combined Scaling:**
            - Total multiplier: **{total_scaling:.2f}x** (user × data)
            - Scaled effort: **{current_impl.base_effort_days} days × {total_scaling:.2f} = {current_costs['scaled_effort_days']:.0f} days**
            """)
            
            st.markdown("#### 3️⃣ Delivery Cost Calculation")
            st.markdown(f"""
            **Role Breakdown × Day Rates:**
            """)
            
            role_breakdown = []
            total_role_cost = 0
            for role_name, days in current_impl.roles.items():
                if role_name in self.engine.roles:
                    rate = self.engine.roles[role_name].day_rate_gbp
                    cost = days * rate
                    total_role_cost += cost
                    role_breakdown.append({
                        'Role': role_name,
                        'Days': days,
                        'Day Rate': f"£{rate:,.0f}",
                        'Cost': f"£{cost:,.0f}"
                    })
            
            role_df = pd.DataFrame(role_breakdown)
            st.dataframe(role_df, use_container_width=True, hide_index=True)
            
            st.markdown(f"""
            **Total Delivery Cost: £{current_costs['total_delivery_cost']:,.0f}**
            
            ℹ️ *Note: Phase-level overheads (infrastructure setup, security assessment, etc.) are added separately at the phase summary level.*
            """)
            
            st.markdown("#### 4️⃣ Infrastructure Cost Calculation")
            
            requests = scaling.get('requests_per_month', 1)
            baseline_requests = 1_000_000
            request_factor = 1 + ((requests - baseline_requests) / baseline_requests) * 0.15
            request_factor = max(0.5, min(request_factor, 3.0))
            
            storage_gb = corpus_gb * 1.5
            vector_storage_gb = corpus_gb * 4
            
            st.markdown(f"""
            **Base Infrastructure:**
            - Base monthly cost: **£{current_impl.base_monthly_infra_gbp:,.0f}**
            - Source: Defined in configuration based on typical deployment requirements
            
            **Request-Based Compute Scaling:**
            - Requests/month: **{requests:,}**
            - Baseline: 1M requests/month
            - Scaling formula: 1 + ((requests - baseline) / baseline) × 0.15
            - Compute multiplier: **{request_factor:.2f}x** (capped 0.5x - 3.0x)
            - Compute cost: **£{current_impl.base_monthly_infra_gbp * request_factor:,.0f}/month**
            
            **Storage Costs (Centralized - shown in Totals tab):**
            - Raw storage: {corpus_gb:,} GB × 1.5 (metadata overhead) = **{storage_gb:,.0f} GB**
            - Storage rate: £{self.engine.pricing.storage_gb_month:.3f}/GB/month
            - Raw storage cost: **£{storage_gb * self.engine.pricing.storage_gb_month:,.2f}/month**
            
            **Vector Database Costs (Centralized - shown in Totals tab):**
            - Vector storage: {corpus_gb:,} GB × 4 (embedding expansion) = **{vector_storage_gb:,.0f} GB**
            - Vector DB rate: £{self.engine.pricing.vector_db_gb_month:.2f}/GB/month
            - Vector DB cost: **£{vector_storage_gb * self.engine.pricing.vector_db_gb_month:,.2f}/month**
            
            **Total Infrastructure (Annual):**
            - Capability-specific: **£{current_costs['annual_infrastructure']:,.0f}**
            - Note: Centralized storage and compute costs are shown in the Totals summary
            """)
            
            st.markdown("#### 5️⃣ Licensing Costs")
            if current_costs['annual_license'] > 0:
                st.markdown(f"""
                **Annual License Fee: £{current_costs['annual_license']:,.0f}**
                
                - Source: Vendor pricing for enterprise licenses
                - Includes: Support, updates, and enterprise features
                - Tools: {current_impl.tools}
                """)
            else:
                st.success("✅ **No licensing costs** - Uses open-source or GCP-native services")
            
            st.markdown("#### 6️⃣ Total Year 1 Cost")
            total_y1 = current_costs['total_delivery_cost'] + current_costs['annual_license'] + current_costs['annual_infrastructure']
            
            st.markdown(f"""
            **Breakdown:**
            - Delivery (one-time): **£{current_costs['total_delivery_cost']:,.0f}**
            - Annual License: **£{current_costs['annual_license']:,.0f}**
            - Annual Infrastructure: **£{current_costs['annual_infrastructure']:,.0f}**
            - **TOTAL YEAR 1: £{total_y1:,.0f}**
            
            ℹ️ *Additional costs (LLM API, Support & Maintenance) are calculated at the program level and shown in the Totals summary.*
            """)
            
            st.markdown("#### 7️⃣ Key Assumptions")
            st.markdown(f"""
            - **Effort scaling**: Based on user volume and data size tiers
            - **Infrastructure scaling**: Request-based compute + data-based storage
            - **Team composition**: {len(current_impl.roles)} roles with varying seniority
            - **Deployment model**: {current_impl.deployment}
            - **Complexity level**: {current_impl.complexity.value}
            - **Phase overhead**: Applied once per phase (not per capability)
            - **Support & Maintenance**: {int(self.engine.pricing.support_maintenance_pct * 100)}% of total delivery (calculated at phase level)
            """)
        
        st.divider()
        
        # SIDE-BY-SIDE IMPLEMENTATION COMPARISON
        st.markdown("### 🔄 Implementation Options - Side-by-Side Comparison")
        st.info("👉 **Select your preferred implementation approach by clicking the button below each option**")
        
        # Create three columns for comparison
        col1, col2, col3 = st.columns(3)
        current_selection = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
        options = [ImplementationOption.CHEAPEST, ImplementationOption.BALANCED, ImplementationOption.BEST_IN_CLASS]
        columns = [col1, col2, col3]
        
        for col, option in zip(columns, options):
            with col:
                self._render_implementation_card(cap, option, current_selection == option, cap.id)
        
        st.divider()
        
        # Technology Alignment
        st.markdown("### 🔧 Technology Alignment")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if cap.tech_gaps:
                st.error("**❌ Technology Gaps**")
                for gap in cap.tech_gaps:
                    st.markdown(f"- {gap}")
                
                if cap.oss_recommendations:
                    st.info("**💡 OSS Recommendations**")
                    for oss in cap.oss_recommendations:
                        st.markdown(f"- {oss}")
            else:
                st.success("**✅ No technology gaps identified**")
        
        with col2:
            if cap.scaling_notes:
                st.markdown("**📈 Scaling Impact**")
                st.info(cap.scaling_notes)
        
        # Cost Comparison Table
        st.divider()
        st.markdown("### 💰 Cost Comparison Table")
        
        comparison_data = []
        for option in options:
            costs = self.engine.calc_capability(cap, option)
            indicator = "✅ **SELECTED**" if option == current_selection else ""
            
            comparison_data.append({
                '': indicator,
                'Option': option.value,
                'Delivery Cost': f"£{costs['total_delivery_cost']:,.0f}",
                'Effort Days': f"{costs['total_effort_days']:.0f}",
                'Annual License': f"£{costs['annual_license']:,.0f}",
                'Annual Infrastructure': f"£{costs['annual_infrastructure']:,.0f}",
                'Total Year 1': f"£{costs['total_delivery_cost'] + costs['annual_license'] + costs['annual_infrastructure']:,.0f}"
            })
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, use_container_width=True, hide_index=True)
        
        # Visual comparison
        st.divider()
        st.markdown("### 📊 Visual Comparison")
        self._render_cost_comparison_chart(cap)
    
    def _render_implementation_card(self, cap: Capability, option: ImplementationOption, is_selected: bool, cap_id: int):
        """Render a single implementation option card for comparison"""
        impl = cap.get_option(option)
        costs = self.engine.calc_capability(cap, option)
        
        # Card styling
        border_color = "#28a745" if is_selected else "#dee2e6"
        bg_color = "#d4edda" if is_selected else "#ffffff"
        
        # Emoji indicators
        if option == ImplementationOption.CHEAPEST:
            emoji = "💰"
            color = "#17a2b8"
        elif option == ImplementationOption.BALANCED:
            emoji = "⚖️"
            color = "#ffc107"
        else:
            emoji = "⭐"
            color = "#6f42c1"
        
        # Card container
        st.markdown(f"""
            <div style='
                border: 3px solid {border_color};
                border-radius: 10px;
                padding: 15px;
                background-color: {bg_color};
                margin-bottom: 10px;
            '>
                <h3 style='color: {color}; margin-top: 0;'>{emoji} {option.value}</h3>
            </div>
        """, unsafe_allow_html=True)
        
        # Selection button
        if st.button(
            f"{'✅ Selected' if is_selected else '⭕ Select'} {option.value}",
            key=f"select_{cap_id}_{option.value}",
            type="primary" if is_selected else "secondary",
            use_container_width=True
        ):
            st.session_state.capability_options[cap_id] = option
            st.rerun()
        
        # Key Metrics
        st.markdown("**📊 Key Metrics**")
        st.metric("Delivery Cost", f"£{costs['total_delivery_cost']:,.0f}")
        st.metric("Effort Days", f"{costs['total_effort_days']:.0f}")
        st.metric("Annual License", f"£{costs['annual_license']:,.0f}")
        st.metric("Annual Infra", f"£{costs['annual_infrastructure']:,.0f}")
        
        st.markdown("---")
        
        # Tools & Deployment
        st.markdown("**🛠️ Tools**")
        st.code(impl.tools, language=None)
        
        st.markdown("**☁️ Deployment**")
        st.code(impl.deployment, language=None)
        
        st.markdown("**⚙️ Complexity**")
        complexity_colors = {
            "Simple": "🟢",
            "Medium": "🟡",
            "Complex": "🔴"
        }
        st.markdown(f"{complexity_colors.get(impl.complexity.value, '⚪')} {impl.complexity.value}")
        
        st.markdown("---")
        
        # Effort Breakdown (Compact)
        st.markdown("**👥 Team Composition**")
        role_items = list(impl.roles.items())
        for role, days in role_items[:3]:
            st.markdown(f"- **{role}**: {days} days")
        
        if len(impl.roles) > 3:
            with st.expander("View all roles"):
                for role, days in role_items[3:]:
                    st.markdown(f"- **{role}**: {days} days")
        
        st.markdown("---")
        
        # Pros & Cons (Compact)
        with st.expander("✅ Pros & ❌ Cons"):
            st.markdown("**Pros:**")
            for pro in impl.pros[:3]:
                st.markdown(f"- {pro}")
            
            if len(impl.pros) > 3:
                st.markdown(f"- *...and {len(impl.pros) - 3} more*")
            
            st.markdown("**Cons:**")
            for con in impl.cons[:3]:
                st.markdown(f"- {con}")
            
            if len(impl.cons) > 3:
                st.markdown(f"- *...and {len(impl.cons) - 3} more*")
    
    def _render_cost_comparison_chart(self, cap: Capability):
        """Render visual cost comparison chart"""
        options = [ImplementationOption.CHEAPEST, ImplementationOption.BALANCED, ImplementationOption.BEST_IN_CLASS]
        
        # Collect data
        delivery_costs = []
        annual_costs = []
        effort_days = []
        
        for option in options:
            costs = self.engine.calc_capability(cap, option)
            delivery_costs.append(costs['total_delivery_cost'])
            annual_costs.append(costs['annual_license'] + costs['annual_infrastructure'])
            effort_days.append(costs['total_effort_days'])
        
        option_names = [opt.value for opt in options]
        
        # Create grouped bar chart
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            name='Delivery Cost',
            x=option_names,
            y=delivery_costs,
            text=[f"£{v:,.0f}" for v in delivery_costs],
            textposition='auto',
            marker_color='#4472C4'
        ))
        
        fig.add_trace(go.Bar(
            name='Annual Cost',
            x=option_names,
            y=annual_costs,
            text=[f"£{v:,.0f}" for v in annual_costs],
            textposition='auto',
            marker_color='#ED7D31'
        ))
        
        fig.update_layout(
            title='Cost Comparison by Implementation Option',
            xaxis_title='Implementation Option',
            yaxis_title='Cost (£)',
            barmode='group',
            height=400,
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Effort comparison
        fig2 = go.Figure()
        
        fig2.add_trace(go.Bar(
            x=option_names,
            y=effort_days,
            text=[f"{v:.0f} days" for v in effort_days],
            textposition='auto',
            marker_color='#70AD47'
        ))
        
        fig2.update_layout(
            title='Effort Comparison by Implementation Option',
            xaxis_title='Implementation Option',
            yaxis_title='Effort (Days)',
            height=300,
            showlegend=False
        )
        
        st.plotly_chart(fig2, use_container_width=True)
    
    def render_phase_summary(self, phase: Phase):
        """Render phase summary"""
        st.title(f"📦 {phase.value} Summary")
        
        if not st.session_state.phase_included.get(phase, True):
            st.warning(f"⚠️ {phase.value} excluded. Enable in Tab 3 (Scope).")
            return
        
        costs = self.engine.calc_phase(phase)
        
        # Overview metrics
        cols = st.columns(4)
        metrics = [
            ("Capabilities", f"{costs['num_capabilities']}", "Included in phase"),
            ("Effort Days", f"{costs['total_phase_effort_days']:.0f}", "Including overheads"),
            ("Delivery", f"£{costs['total_phase_delivery']:,.0f}", "One-time"),
            ("Annual Run", f"£{costs['license'] + costs['infrastructure']:,.0f}", "License + Infra")
        ]
        
        for col, (label, value, help_text) in zip(cols, metrics):
            with col:
                self.ui.metric_card(label, value, help_text)
        
        st.divider()
        
        # Capability list
        st.markdown("### Capabilities in Phase")
        phase_caps = [
            c for c in st.session_state.capabilities
            if c.phase == phase and st.session_state.capability_included.get(c.id, True)
        ]
        
        cap_data = []
        for cap in phase_caps:
            option = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
            cap_costs = self.engine.calc_capability(cap, option)
            cap_data.append({
                'ID': cap.id,
                'Name': cap.name,
                'Domain': cap.domain,
                'Option': option.value,
                'Effort (days)': f"{cap_costs['total_effort_days']:.0f}",
                'Delivery (£)': f"£{cap_costs['total_delivery_cost']:,.0f}",
                'Annual License (£)': f"£{cap_costs['annual_license']:,.0f}",
                'Annual Infra (£)': f"£{cap_costs['annual_infrastructure']:,.0f}"
            })
        
        if cap_data:
            self.ui.cost_table(cap_data)
        else:
            st.warning("No capabilities included.")
        
        st.divider()
        
        # Cost breakdown
        st.markdown("### Cost Breakdown")
        breakdown = [
            {'Component': 'Capabilities Development', 'Cost (£)': f"£{costs['delivery']:,.0f}"},
            {'Component': f"Phase Overheads ({costs['phase_overhead_days']} days)", 'Cost (£)': f"£{costs['phase_overhead_cost']:,.0f}"},
            {'Component': '**TOTAL DELIVERY**', 'Cost (£)': f"**£{costs['total_phase_delivery']:,.0f}**"}
        ]
        self.ui.cost_table(breakdown, "Delivery Costs")
        
        support_pct = int(self.engine.pricing.support_maintenance_pct * 100)
        recurring = [
            {'Component': 'Licensing', 'Cost (£)': f"£{costs['license']:,.0f}"},
            {'Component': 'Infrastructure', 'Cost (£)': f"£{costs['infrastructure']:,.0f}"},
            {'Component': f'Support & Maintenance ({support_pct}%)', 'Cost (£)': f"£{costs['support_maintenance_annual']:,.0f}"},
            {'Component': '**TOTAL ANNUAL**', 'Cost (£)': f"**£{costs['license'] + costs['infrastructure'] + costs['support_maintenance_annual']:,.0f}**"}
        ]
        self.ui.cost_table(recurring, "Annual Recurring")
        
        # Visualization
        st.divider()
        st.markdown("### Visualization")
        self.ui.donut_chart(
            ['Capabilities', 'Overheads'],
            [costs['delivery'], costs['phase_overhead_cost']],
            f"{phase.value} Delivery Breakdown"
        )
    
    def render_totals(self):
        """Render total costs summary"""
        st.title("💰 Total Program Costs")
        
        totals = self.engine.calc_total()
        
        # Executive summary
        st.markdown("### Executive Summary")
        cols = st.columns(4)
        metrics = [
            ("Total Delivery", f"£{totals['total_delivery']:,.0f}", "One-time"),
            ("Total Effort", f"{totals['total_effort_days']:,.0f} days", "Person-days"),
            ("Annual Run", f"£{totals['annual_run_cost']:,.0f}", "Year 1"),
            ("Capabilities", f"{len(totals['included_capabilities'])}/{len(st.session_state.capabilities)}", "Included")
        ]
        
        for col, (label, value, help_text) in zip(cols, metrics):
            with col:
                self.ui.metric_card(label, value, help_text)
        
        st.divider()
        
        # Cost breakdown
        st.markdown("### Cost Breakdown")
        breakdown = [
            {'Category': 'One-Time Delivery', 'Cost (£)': f"£{totals['total_delivery']:,.0f}"},
            {'Category': '', 'Cost (£)': ''},
            {'Category': 'Annual Run Costs (Year 1):', 'Cost (£)': ''},
            {'Category': '  Licensing', 'Cost (£)': f"£{totals['annual_license']:,.0f}"},
            {'Category': '  Infrastructure (capabilities)', 'Cost (£)': f"£{totals['annual_infrastructure']:,.0f}"},
            {'Category': '  Infrastructure (storage)', 'Cost (£)': f"£{totals['annual_storage']:,.0f}"},
            {'Category': '  Infrastructure (compute)', 'Cost (£)': f"£{totals['annual_compute']:,.0f}"},
            {'Category': '  LLM API', 'Cost (£)': f"£{totals['annual_llm']:,.0f}"},
            {'Category': '  Support & Maintenance', 'Cost (£)': f"£{totals['annual_support']:,.0f}"},
            {'Category': '', 'Cost (£)': ''},
            {'Category': '**TOTAL DELIVERY**', 'Cost (£)': f"**£{totals['total_delivery']:,.0f}**"},
            {'Category': '**TOTAL ANNUAL RUN**', 'Cost (£)': f"**£{totals['annual_run_cost']:,.0f}**"},
            {'Category': '**TOTAL PROGRAM (Delivery + Year 1)**', 'Cost (£)': f"**£{totals['total_cost']:,.0f}**"}
        ]
        self.ui.cost_table(breakdown)
        
        st.divider()
        
        # Visualizations
        st.markdown("### Cost Visualization")
        self.ui.donut_chart(
            ['Delivery', 'Licensing', 'Infrastructure', 'LLM API', 'Support'],
            [totals['total_delivery'], totals['annual_license'], totals['total_annual_infrastructure'], 
             totals['annual_llm'], totals['annual_support']],
            'Total Program Cost Breakdown'
        )
        
        st.divider()
        
        # LLM breakdown
        st.markdown("### LLM API Cost Breakdown (Year 1)")
        llm = totals['llm_costs']
        llm_data = [
            {'Component': 'Embeddings', 'Monthly (£)': f"£{llm['embedding_monthly']:,.0f}", 'Annual (£)': f"£{llm['embedding_monthly']*12:,.0f}"},
            {'Component': 'Generation', 'Monthly (£)': f"£{llm['generation_monthly']:,.0f}", 'Annual (£)': f"£{llm['generation_monthly']*12:,.0f}"},
            {'Component': 'Agent Workflows', 'Monthly (£)': f"£{llm['agent_monthly']:,.0f}", 'Annual (£)': f"£{llm['agent_monthly']*12:,.0f}"},
            {'Component': 'Reranking', 'Monthly (£)': f"£{llm['reranking_monthly']:,.0f}", 'Annual (£)': f"£{llm['reranking_monthly']*12:,.0f}"},
            {'Component': '**TOTAL**', 'Monthly (£)': f"**£{llm['total_monthly']:,.0f}**", 'Annual (£)': f"**£{llm['annual']:,.0f}**"}
        ]
        self.ui.cost_table(llm_data)
        
        st.divider()
        
        # Infrastructure breakdown
        st.markdown("### Infrastructure Breakdown (Year 1)")
        storage = totals['storage_costs']
        compute = totals['compute_costs']
        
        infra_data = [
            {'Component': 'Capability-Specific Infrastructure', 'Annual (£)': f"£{totals['annual_infrastructure']:,.0f}"},
            {'Component': f"Centralized Storage ({storage['raw_storage_gb']:.0f} GB raw + {storage['vector_storage_gb']:.0f} GB vector)", 
             'Annual (£)': f"£{totals['annual_storage']:,.0f}"},
            {'Component': f"Centralized Compute ({compute['vcpus_needed']:.1f} vCPUs)", 
             'Annual (£)': f"£{totals['annual_compute']:,.0f}"},
            {'Component': '**TOTAL INFRASTRUCTURE**', 'Annual (£)': f"**£{totals['total_annual_infrastructure']:,.0f}**"}
        ]
        self.ui.cost_table(infra_data)

# ============================================================================
# SIDEBAR & NAVIGATION
# ============================================================================

class Navigation:
    """Navigation controller"""
    
    @staticmethod
    def render_sidebar():
        """Render navigation sidebar"""
        with st.sidebar:
            st.title("📑 Navigation")
            
            # Setup tabs
            st.markdown("### Setup")
            nav_buttons = [
                ("0️⃣ Overview", 0),
                ("1️⃣ Scaling", 1),
                ("2️⃣ Pricing", 2),
                ("3️⃣ Scope", 3)
            ]
            
            for label, idx in nav_buttons:
                if st.button(label, use_container_width=True, 
                           type="primary" if st.session_state.current_tab == idx else "secondary"):
                    st.session_state.current_tab = idx
                    st.rerun()
            
            st.divider()
            
            # Capability tabs by phase
            tab_offset = 4
            for phase in Phase:
                st.markdown(f"### {phase.value}")
                phase_caps = [c for c in st.session_state.capabilities if c.phase == phase]
                
                for cap in phase_caps:
                    tab_idx = tab_offset + cap.id - 1
                    is_included = st.session_state.capability_included.get(cap.id, True)
                    icon = "✅" if is_included else "❌"
                    
                    if st.button(f"{icon} {cap.id}. {cap.name}", use_container_width=True,
                               type="primary" if st.session_state.current_tab == tab_idx else "secondary",
                               key=f"nav_cap_{cap.id}"):
                        st.session_state.current_tab = tab_idx
                        st.rerun()
                
                st.divider()
            
            # Summary tabs
            st.markdown("### Summaries")
            summary_offset = tab_offset + len(st.session_state.capabilities)
            
            summary_tabs = [
                (f"📦 {phase.value}", summary_offset + i)
                for i, phase in enumerate(Phase)
            ]
            summary_tabs.append(("💰 Totals", summary_offset + 3))
            
            for label, idx in summary_tabs:
                if st.button(label, use_container_width=True,
                           type="primary" if st.session_state.current_tab == idx else "secondary"):
                    st.session_state.current_tab = idx
                    st.rerun()
            
            st.divider()
            
            # Export section
            Navigation._render_export()
            
            st.divider()
            
            # Quick stats
            Navigation._render_quick_stats()
    
    @staticmethod
    def _render_export():
        """Export section"""
        st.markdown("### 📥 Export")
        
        format_choice = st.selectbox("Format", ["Excel (.xlsx)", "CSV", "JSON"], label_visibility="collapsed")
        
        try:
            engine = CostEngine()
            totals = engine.calc_total()
            
            if format_choice == "Excel (.xlsx)":
                try:
                    from excel_generator import generate_excel_export
                    excel_data = generate_excel_export(st.session_state, totals)
                    
                    st.download_button(
                        "📥 Download Excel",
                        data=excel_data,
                        file_name=f"GenAI_Estimate_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True,
                        type="primary"
                    )
                except ImportError:
                    st.warning("Excel export module not available")
            
            if format_choice == "CSV":
                summary_df = pd.DataFrame({
                    'Metric': ['Total Delivery', 'Annual License', 'Annual Infra', 'Annual LLM', 'Annual Support', 'Total Annual', 'Total Program'],
                    'Cost (£)': [totals['total_delivery'], totals['annual_license'], totals['total_annual_infrastructure'], 
                                totals['annual_llm'], totals['annual_support'], totals['annual_run_cost'], totals['total_cost']]
                })
                
                st.download_button(
                    "📥 Download CSV",
                    data=summary_df.to_csv(index=False),
                    file_name=f"GenAI_Summary_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                    mime="text/csv",
                    use_container_width=True,
                    type="primary"
                )
            
            elif format_choice == "JSON":
                config = {
                    'timestamp': datetime.now().isoformat(),
                    'scaling_year_1': {attr: getattr(st.session_state.scaling_factors, attr)[0] 
                                      for attr in ['active_users', 'requests_per_month', 'document_corpus_gb', 
                                                  'documents_per_day', 'avg_prompt_tokens', 'avg_completion_tokens',
                                                  'agent_workflows_per_month']},
                    'selections': {
                        str(cap.id): {
                            'included': st.session_state.capability_included.get(cap.id, True),
                            'option': st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED).value
                        }
                        for cap in st.session_state.capabilities
                    },
                    'totals': {
                        'total_delivery': totals['total_delivery'],
                        'annual_run_cost': totals['annual_run_cost'],
                        'total_program_cost': totals['total_cost']
                    }
                }
                
                st.download_button(
                    "📥 Download JSON",
                    data=json.dumps(config, indent=2),
                    file_name=f"GenAI_Config_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                    mime="application/json",
                    use_container_width=True,
                    type="primary"
                )
        
        except Exception as e:
            st.error(f"Export error: {str(e)}")
    
    @staticmethod
    def _render_quick_stats():
        """Quick stats panel"""
        st.markdown("### Quick Stats")
        
        try:
            engine = CostEngine()
            totals = engine.calc_total()
            
            st.metric("Total Program", f"£{totals['total_cost']:,.0f}")
            st.metric("Delivery", f"£{totals['total_delivery']:,.0f}")
            st.metric("Annual Run", f"£{totals['annual_run_cost']:,.0f}")
            st.metric("Capabilities", f"{len(totals['included_capabilities'])}/{len(st.session_state.capabilities)}")
        except:
            st.info("Calculating...")
    
    @staticmethod
    def render_nav_buttons():
        """Bottom navigation buttons"""
        max_tab = 4 + len(st.session_state.capabilities) + 3
        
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
# BRANDING
# ============================================================================

def add_branding():
    """Sidebar branding"""
    with st.sidebar:
        col1, col2, col3 = st.columns([0.5, 4, 0.5])
        with col2:
            try:
                st.image("logo.png", use_column_width=True)
            except:
                st.markdown("### 🤖 GenAI")
        
        st.markdown("""
            <div style='text-align: center; padding: 10px 0 20px 0;'>
                <h2 style='color: #2C3E50; font-size: 20px; font-weight: 600; margin: 0 0 5px 0;'>
                    Center for Advanced AI
                </h2>
                <p style='color: #7F8C8D; font-size: 12px; margin: 0; font-style: italic;'>
                    GenAI Platform Estimation Tool
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        st.markdown("##### 📞 Support")
        st.markdown("""
            <div style='font-size: 11px; line-height: 1.6; color: #4A5568;'>
                <p><strong>Email:</strong><br/>
                <a href='mailto:UKIA_DataAI_PR3_AILLMArch@accenture.com' style='color: #4472C4;'>
                    UKIA_DataAI_PR3_AILLMArch@accenture.com
                </a></p>
                <p><strong>Teams:</strong> UKIA DAI PR3-LLM Architecture</p>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Application entry point"""
    # Initialize
    SessionManager.initialize()
    
    # Add fixed stats bar
    add_fixed_quick_stats()
    
    # Add branding
    add_branding()
    
    # Render navigation
    Navigation.render_sidebar()
    
    # Tab routing
    renderer = TabRenderer()
    tab = st.session_state.current_tab
    
    # Calculate tab indices
    num_caps = len(st.session_state.capabilities)
    cap_start = 4
    cap_end = cap_start + num_caps - 1
    summary_start = cap_end + 1
    
    if tab == 0:
        renderer.render_overview()
    elif tab == 1:
        renderer.render_scaling()
    elif tab == 2:
        renderer.render_pricing()
    elif tab == 3:
        renderer.render_scope()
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
    
    # Navigation buttons
    st.divider()
    Navigation.render_nav_buttons()
    
    # Footer
    st.markdown("---")
    st.markdown("<center><small>GenAI Estimation Tool v3.2 | GenAI Architecture Team | 2025</small></center>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()