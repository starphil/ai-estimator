
"""
GenAI Foundational Components - Streamlit Estimation Tool (v3.4)
========================================================================
Compact, flexible estimation interface with dynamic configuration.
Now with AI-powered configuration editing using AWS Bedrock Claude Sonnet 4.5
Optimized for AWS Cloud9 environment (uses IAM role credentials)

Author: GenAI Architecture Team
Version: 3.4
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
from typing import Dict, List, Optional
import json
import os
import time

from estimation_profile import (
    load_configuration, create_calculator, Phase, ImplementationOption,
    Capability, get_blended_day_rate
)
from ai_assistant import BedrockClient

# Try to import Excel export
try:
    from excel_generator import generate_excel_export
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False
    print("⚠️  Excel export not available - install xlsxwriter: pip install xlsxwriter")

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
        """Get list of available JSON config files"""
        json_files = [f for f in os.listdir('.') if f.endswith('.json')]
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
            
            if 'capability_included' not in st.session_state:
                st.session_state.capability_included = {}
            if 'capability_options' not in st.session_state:
                st.session_state.capability_options = {}
            
            if '_metadata' in loader.config:
                metadata = loader.config['_metadata']
                
                if 'selected_capabilities' in metadata:
                    for cap_meta in metadata['selected_capabilities']:
                        cap_id = cap_meta['id']
                        
                        if 'included' in cap_meta:
                            st.session_state.capability_included[cap_id] = cap_meta['included']
                        
                        if 'implementation_option' in cap_meta:
                            try:
                                option_value = cap_meta['implementation_option']
                                if 'Cheap' in option_value:
                                    st.session_state.capability_options[cap_id] = ImplementationOption.CHEAPEST
                                elif 'Balanc' in option_value:
                                    st.session_state.capability_options[cap_id] = ImplementationOption.BALANCED
                                elif 'Best' in option_value or 'Class' in option_value:
                                    st.session_state.capability_options[cap_id] = ImplementationOption.BEST_IN_CLASS
                            except:
                                st.session_state.capability_options[cap_id] = ImplementationOption.BALANCED
                
                if 'phases_included' in metadata:
                    for phase_name, included in metadata['phases_included'].items():
                        for phase in Phase:
                            if phase.value == phase_name:
                                st.session_state.phase_included[phase] = included
                
                if 'cost_types_included' in metadata:
                    st.session_state.cost_types_included.update(metadata['cost_types_included'])
            
            for cap in capabilities:
                if cap.id not in st.session_state.capability_included:
                    st.session_state.capability_included[cap.id] = True
                if cap.id not in st.session_state.capability_options:
                    st.session_state.capability_options[cap.id] = ImplementationOption.BALANCED
            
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
            
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def initialize():
        """Initialize all session state variables"""
        defaults = {
            'current_tab': 0,
            'config_loaded': False,
            'current_config_file': 'estimation_config.json',
            'bedrock_client': BedrockClient(),
            'bedrock_connected': False,
            'show_ai_panel': False,
            'show_ai_help': False,
            'capability_included': {},
            'capability_options': {},
            'phase_included': {},
            'cost_types_included': {},
            'quick_request': "",
            'pending_modification': None,
            'modification_changes': None,
            'suggested_filename': None
        }
        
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
    """Unified cost calculation engine"""
    
    def __init__(self):
        self.roles = st.session_state.roles
        self.pricing = st.session_state.pricing
        self.scaling = st.session_state.scaling_factors
        self.blended_rate = st.session_state.blended_rate
    
    def calc_capability(self, cap: Capability, option: ImplementationOption) -> Dict:
        impl = cap.get_option(option)
        scaled_effort_days = impl.calculate_effort(self.scaling, 1)
        
        delivery_cost = sum(
            days * self.roles[role_name].day_rate_gbp
            for role_name, days in impl.roles.items()
            if role_name in self.roles
        )
        
        annual_license = impl.annual_license_gbp
        annual_infra = impl.calculate_infra(self.scaling, self.pricing, 1) * 12
        
        return {
            'base_delivery_cost': delivery_cost,
            'total_delivery_cost': delivery_cost,
            'total_effort_days': scaled_effort_days,
            'base_effort_days': impl.base_effort_days,
            'scaled_effort_days': scaled_effort_days,
            'annual_license': annual_license,
            'annual_infrastructure': annual_infra
        }
    
    def calc_phase(self, phase: Phase) -> Dict:
        phase_caps = [
            cap for cap in st.session_state.capabilities
            if cap.phase == phase and st.session_state.capability_included.get(cap.id, True)
        ]
        
        totals = {'delivery': 0, 'license': 0, 'infrastructure': 0, 'effort_days': 0}
        
        for cap in phase_caps:
            option = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
            costs = self.calc_capability(cap, option)
            totals['delivery'] += costs['total_delivery_cost']
            totals['license'] += costs['annual_license']
            totals['infrastructure'] += costs['annual_infrastructure']
            totals['effort_days'] += costs['total_effort_days']
        
        phase_overhead_days = self.pricing.phase_overheads.get(phase.value, 20)
        phase_overhead_cost = phase_overhead_days * self.blended_rate
        total_delivery = totals['delivery'] + phase_overhead_cost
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
            'annual_cost': total_monthly * 12,
            'embedding_tokens_m': embedding_tokens_m,
            'input_tokens_m': input_tokens_m,
            'output_tokens_m': output_tokens_m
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
            'baseline_vcpus': baseline_vcpus,
            'user_vcpus': user_vcpus,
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
        if not filters.get('delivery', True): total_delivery = 0
        if not filters.get('licensing', True): annual_license = 0
        if not filters.get('infrastructure', True):
            annual_infra = 0
            annual_storage = 0
            annual_compute = 0
        if not filters.get('llm_api', True): llm['annual'] = 0
        if not filters.get('support_maintenance', True): annual_support = 0
        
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
        .stat-box:last-child { border-right: none; }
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
        .main .block-container { padding-top: 100px !important; }
        header[data-testid="stHeader"] { display: none; }
        @media (max-width: 768px) {
            .fixed-stats-banner { flex-direction: column; padding: 10px; }
            .stat-box {
                border-right: none;
                border-bottom: 1px solid rgba(255, 255, 255, 0.3);
                padding: 8px 0;
                width: 100%;
            }
            .stat-box:last-child { border-bottom: none; }
            .stat-value { font-size: 20px; }
        }
        </style>
    """, unsafe_allow_html=True)
    
    try:
        engine = CostEngine()
        totals = engine.calc_total()
        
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
        st.markdown(f"""
        <div class="fixed-stats-banner">
            <div class="stat-box">
                <div class="stat-label">Quick Stats</div>
                <div class="stat-value">Loading...</div>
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
        st.metric(label, value, help=help_text)
    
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
    
    @staticmethod
    def parameter_input(label: str, key: str, value: int, step: int = 1000, help_text: str = ""):
        return st.number_input(label, value=value, min_value=0, step=step, key=key, help=help_text)

# ============================================================================
# AI ASSISTANT PANEL
# ============================================================================

def render_ai_assistant_panel():
    """Render AI Assistant as collapsible sidebar panel"""
    
    with st.expander("🤖 AI Configuration Assistant", expanded=st.session_state.get('show_ai_panel', False)):
        
        if not st.session_state.bedrock_connected:
            st.markdown("### 🔐 Connect to AWS Bedrock")
            
            st.info("**Region:** eu-west-2 (automatic)")
            region = "eu-west-2"
            
            if st.button("🔌 Connect", use_container_width=True, key="ai_connect_btn"):
                with st.spinner("Finding available Claude model..."):
                    success, message = st.session_state.bedrock_client.initialize(region)
                    if success:
                        st.session_state.bedrock_connected = True
                        st.session_state.bedrock_region = region
                        st.success(f"✅ {message}")
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
        
        else:
            model_info = st.session_state.bedrock_client.get_model_info()
            st.success(f"✅ Connected: {model_info}")
            
            if st.button("🔌 Disconnect", use_container_width=True, key="ai_disconnect_btn"):
                st.session_state.bedrock_connected = False
                st.session_state.bedrock_client = BedrockClient()
                st.rerun()
            
            st.markdown("---")
            
            # Single unified chat interface
            st.markdown("### 💬 Modify Configuration")
            
            user_request = st.text_area(
                "What would you like to change?",
                height=100,
                placeholder="Example:\n- Reduce costs by 20%\n- Scale to 50,000 users\n- Remove Phase 3 capabilities\n- Switch all to Cheapest option",
                key="ai_unified_request"
            )
            
            # Quick action buttons
            st.markdown("**Quick Actions:**")
            
            if st.button("💰 Cut Costs 20%", key="quick_cost", use_container_width=True):
                st.session_state.quick_request = "Reduce total costs by 20% while maintaining core functionality"
                st.rerun()
            
            if st.button("⚡ Speed Delivery", key="quick_speed", use_container_width=True):
                st.session_state.quick_request = "Optimize for faster delivery, reduce effort days by 25%"
                st.rerun()
            
            if st.button("📈 Scale to 100K", key="quick_scale", use_container_width=True):
                st.session_state.quick_request = "Scale active_users to 100000 and adjust related parameters proportionally"
                st.rerun()
            
            # Check if quick request was triggered
            if st.session_state.quick_request:
                user_request = st.session_state.quick_request
                st.info(f"🎯 Quick action: {user_request}")
            
            st.markdown("---")
            
            # Show pending modification if exists
            if st.session_state.get('pending_modification'):
                st.success("✅ Configuration modified successfully!")
                st.markdown("**🔍 Validation passed - All required fields present**")
                
                # Show preview
                st.markdown("**📊 Preview of changes:**")
                
                if st.session_state.get('modification_changes'):
                    changes = st.session_state.modification_changes
                    if changes:
                        for change in changes[:10]:
                            st.markdown(change)
                        if len(changes) > 10:
                            st.markdown(f"*...and {len(changes) - 10} more changes*")
                    else:
                        st.info("Configuration structure modified")
                
                # Save and load options
                st.markdown("---")
                st.markdown("**💾 Save Options**")
                
                save_filename = st.text_input(
                    "Save as:",
                    value=st.session_state.get('suggested_filename', f"modified_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"),
                    key="save_modified_filename_display"
                )
                
                if st.button("💾 Save as New File", use_container_width=True, key="save_new_config_btn"):
                    try:
                        modified_config = st.session_state.pending_modification
                        with open(save_filename, 'w', encoding='utf-8') as f:
                            json.dump(modified_config, f, indent=2)
                        st.success(f"✅ Saved to {save_filename}")
                    except Exception as e:
                        st.error(f"❌ Save failed: {str(e)}")
                
                if st.button("🔄 Save & Load Config", use_container_width=True, type="primary", key="load_modified_btn"):
                    try:
                        modified_config = st.session_state.pending_modification
                        
                        # Save to file
                        with open(save_filename, 'w', encoding='utf-8') as f:
                            json.dump(modified_config, f, indent=2)
                        
                        st.info(f"💾 Saved to {save_filename}")
                        
                        # Load the config
                        with st.spinner(f"Loading {save_filename}..."):
                            success_load, error = SessionManager.load_config_file(save_filename)
                            
                            if success_load:
                                st.success(f"✅ Configuration loaded from {save_filename}")
                                
                                # Clear pending modification
                                st.session_state.pending_modification = None
                                st.session_state.modification_changes = None
                                st.session_state.quick_request = ""
                                st.session_state.suggested_filename = None
                                
                                st.balloons()
                                time.sleep(1)
                                st.rerun()
                            else:
                                st.error(f"❌ Load failed: {error}")
                    
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
                
                if st.button("❌ Discard Changes", use_container_width=True, key="discard_changes_btn"):
                    st.session_state.pending_modification = None
                    st.session_state.modification_changes = None
                    st.session_state.quick_request = ""
                    st.session_state.suggested_filename = None
                    st.rerun()
            
            else:
                # Main action button - modify config
                if st.button("🚀 Modify Config", use_container_width=True, type="primary", key="modify_config_btn"):
                    if user_request:
                        try:
                            with open(st.session_state.current_config_file, 'r', encoding='utf-8') as f:
                                current_json = f.read()
                            
                            # Create a placeholder for status updates
                            status_placeholder = st.empty()
                            progress_bar = st.progress(0)
                            
                            status_placeholder.info("🤖 AI is analyzing your request...")
                            progress_bar.progress(10)
                            
                            try:
                                progress_bar.progress(30)
                                status_placeholder.info("📤 Sending request to Claude (this may take 30-90 seconds)...")
                                
                                success, result = st.session_state.bedrock_client.modify_config_from_chat(
                                    current_json, 
                                    user_request
                                )
                                
                                progress_bar.progress(70)
                                status_placeholder.info("📥 Processing AI response...")
                                
                                if success:
                                    progress_bar.progress(100)
                                    status_placeholder.empty()
                                    progress_bar.empty()
                                    
                                    st.success("✅ Configuration modified successfully!")
                                    
                                    # Parse and validate
                                    try:
                                        modified_config = json.loads(result)
                                        original_config = json.loads(current_json)
                                        
                                        # Check required fields
                                        required = ['roles', 'pricing_rules', 'scaling_defaults', 'capabilities']
                                        missing = [r for r in required if r not in modified_config]
                                        
                                        if missing:
                                            st.error(f"❌ Validation failed: Missing {', '.join(missing)}")
                                        else:
                                            # Calculate changes
                                            changes = []
                                            
                                            # Check scaling changes
                                            if 'scaling_defaults' in modified_config:
                                                for key, value in modified_config['scaling_defaults'].items():
                                                    if isinstance(value, list) and len(value) > 0:
                                                        orig_value = original_config.get('scaling_defaults', {}).get(key, [0])
                                                        if isinstance(orig_value, list) and len(orig_value) > 0:
                                                            if value[0] != orig_value[0]:
                                                                changes.append(f"- **{key}**: {orig_value[0]:,} → {value[0]:,}")
                                            
                                            # Check capability changes
                                            if '_metadata' in modified_config and 'selected_capabilities' in modified_config['_metadata']:
                                                orig_meta = original_config.get('_metadata', {}).get('selected_capabilities', [])
                                                new_meta = modified_config['_metadata']['selected_capabilities']
                                                
                                                for new_cap in new_meta:
                                                    cap_id = new_cap.get('id')
                                                    cap_name = new_cap.get('name', f'Capability {cap_id}')
                                                    
                                                    orig_cap = next((c for c in orig_meta if c.get('id') == cap_id), None)
                                                    
                                                    if orig_cap:
                                                        if new_cap.get('included') != orig_cap.get('included'):
                                                            status = "✅ Included" if new_cap.get('included') else "❌ Excluded"
                                                            changes.append(f"- **{cap_name}**: {status}")
                                                        
                                                        if new_cap.get('implementation_option') != orig_cap.get('implementation_option'):
                                                            old_opt = orig_cap.get('implementation_option', 'Unknown')
                                                            new_opt = new_cap.get('implementation_option')
                                                            changes.append(f"- **{cap_name}**: {old_opt} → {new_opt}")
                                            
                                            # Store in session state
                                            st.session_state.pending_modification = modified_config
                                            st.session_state.modification_changes = changes
                                            st.session_state.suggested_filename = f"modified_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                                            
                                            st.rerun()
                                    
                                    except json.JSONDecodeError as e:
                                        status_placeholder.empty()
                                        progress_bar.empty()
                                        st.error(f"❌ Validation failed: Invalid JSON - {str(e)}")
                                    except Exception as e:
                                        status_placeholder.empty()
                                        progress_bar.empty()
                                        st.warning(f"⚠️ Could not parse changes: {str(e)}")
                                
                                else:
                                    status_placeholder.empty()
                                    progress_bar.empty()
                                    st.error(f"❌ {result}")
                                    st.markdown("**Troubleshooting:**")
                                    st.markdown("- Try rephrasing your request more specifically")
                                    st.markdown("- Break complex requests into smaller steps")
                                    st.markdown("- Use Quick Actions for common modifications")
                            
                            except Exception as e:
                                status_placeholder.empty()
                                progress_bar.empty()
                                st.error(f"❌ Error: {str(e)}")
                        
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
                        
                        # Clear quick request after processing
                        st.session_state.quick_request = ""
                    
                    else:
                        st.warning("⚠️ Please describe what you'd like to modify")
            
            # Help section
            st.markdown("---")
            
            if st.button("💡 Show/Hide Help", key="toggle_help"):
                st.session_state.show_ai_help = not st.session_state.get('show_ai_help', False)
            
            if st.session_state.get('show_ai_help', False):
                st.markdown("""
                **Natural Language Modifications:**
                
                The AI can understand requests like:
                - "Set active_users to 50000"
                - "Exclude all Phase 3 capabilities"
                - "Change capability 5 to Cheapest option"
                - "Reduce infrastructure costs by 30%"
                - "Include only capabilities 1, 2, 3, 4, 5"
                - "Set all capabilities to Balanced"
                - "Scale for 100K users with 1M requests per month"
                
                **Tips:**
                - Be specific about numbers and percentages
                - Reference capabilities by name or ID
                - Mention phase numbers explicitly
                - Use "Cheapest", "Balanced", or "Best in Class" for options
                - Save modified configs before making more changes
                
                **Performance:**
                - Large modifications take 30-90 seconds
                - Break complex requests into smaller steps
                - Use Quick Actions for faster results
                
                **Validation:**
                - Configs are automatically validated after modification
                - Check the preview before loading
                - Keep backups of working configurations
                """)

# ============================================================================
# TAB RENDERERS
# ============================================================================

class TabRenderer:
    """Centralized tab rendering"""
    
    def __init__(self):
        self.engine = CostEngine()
        self.ui = UIComponents()
    
    def render_overview(self):
        """Tab 0: Overview"""
        st.title("🤖 GenAI Foundational Components Estimator")
        st.markdown("---")
        
        # Config selector
        st.markdown("### ⚙️ Configuration Management")
        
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
        
        st.info(f"""
        **Active Configuration:** `{st.session_state.current_config_file}`
        
        - **Capabilities:** {len(st.session_state.capabilities)}
        - **Roles:** {len(st.session_state.roles)}
        - **Blended Rate:** £{st.session_state.blended_rate:,.0f}/day
        """)
        
        st.markdown("---")
        
        # Quick stats
        totals = self.engine.calc_total()
        cols = st.columns(4)
        metrics = [
            ("Total Delivery", f"£{totals['total_delivery']:,.0f}", "One-time"),
            ("Annual Run", f"£{totals['annual_run_cost']:,.0f}", "Year 1"),
            ("Total Program", f"£{totals['total_cost']:,.0f}", "Total"),
            ("Capabilities", f"{len(totals['included_capabilities'])}/17", "Included")
        ]
        
        for col, (label, value, help_text) in zip(cols, metrics):
            with col:
                self.ui.metric_card(label, value, help_text)
        
        st.markdown("---")
        st.markdown("""
        ## Overview
        Estimate costs for implementing a comprehensive GenAI platform.
        
        ### How to Use
        1. **Select Configuration** (above)
        2. Configure **Scaling Factors** (Tab 1)
        3. Review **Pricing Factors** (Tab 2)
        4. Define **Scope** (Tab 3)
        5. Select **Implementation Options** per capability (Tabs 4-20)
        6. Review **Summaries** (Tabs 21-24)
        
        ### AI Assistant
        Use the **🤖 AI Configuration Assistant** in the sidebar to:
        - Modify configurations using natural language
        - Validate JSON structure
        - Quick actions: cut costs, scale up, speed delivery
        
        ### Export
        Use the **📥 Export** section in sidebar to download:
        - **Excel**: Full workbook with formulas and all details
        - **CSV**: Summary table
        - **JSON**: Configuration backup
        """)
    
    def render_scaling(self):
        """Tab 1: Scaling Factors"""
        st.title("📊 Scaling Factors")
        st.markdown("Configure Year 1 usage parameters.")
        
        scaling = st.session_state.scaling_factors
        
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
        
        st.subheader("👔 Role Day Rates")
        role_data = [
            {'Role': name, 'Day Rate (£)': f"£{role.day_rate_gbp:,.0f}", 
             'Annual (£)': f"£{role.annual_rate_gbp:,.0f}"}
            for name, role in st.session_state.roles.items()
        ]
        self.ui.cost_table(role_data)
        
        st.info(f"💡 Blended rate: £{st.session_state.blended_rate:,.0f}/day")
        
        st.divider()
        
        st.subheader("☁️ Infrastructure Unit Costs")
        pricing = st.session_state.pricing
        
        col1, col2 = st.columns(2)
        with col1:
            pricing.compute_vcpu_hour = st.number_input("Compute (vCPU-hour)", value=float(pricing.compute_vcpu_hour), step=0.01, format="%.3f")
            pricing.storage_gb_month = st.number_input("Storage (GB/month)", value=float(pricing.storage_gb_month), step=0.01, format="%.3f")
        with col2:
            pricing.vector_db_gb_month = st.number_input("Vector DB (GB/month)", value=float(pricing.vector_db_gb_month), step=0.01, format="%.2f")
        
        st.divider()
        
        st.subheader("🧠 LLM API Costs (per 1M tokens)")
        col1, col2 = st.columns(2)
        with col1:
            pricing.llm_input_default = st.number_input("Input", value=float(pricing.llm_input_default), step=0.1)
        with col2:
            pricing.llm_output_default = st.number_input("Output", value=float(pricing.llm_output_default), step=0.1)
        
        if st.button("💾 Save Pricing", type="primary"):
            st.session_state.blended_rate = get_blended_day_rate(st.session_state.roles)
            st.success("✅ Saved!")
            st.rerun()
    
    def render_scope(self):
        """Tab 3: Scope Configuration"""
        st.title("📋 Scope Configuration")
        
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
        st.subheader("📅 Phase Inclusion")
        cols = st.columns(3)
        phase_labels = ["Phase 1: Core", "Phase 2: Advanced", "Phase 3: Next-Gen"]
        
        for col, phase, label in zip(cols, Phase, phase_labels):
            with col:
                st.session_state.phase_included[phase] = st.checkbox(
                    label, 
                    value=st.session_state.phase_included[phase],
                    key=f"phase_include_{phase.value}"
                )
        
        st.markdown("---")
        st.subheader("🔧 Capability Management")
        
        capabilities_by_phase = {phase: [] for phase in Phase}
        for cap in st.session_state.capabilities:
            capabilities_by_phase[cap.phase].append(cap)
        
        for phase in Phase:
            caps_in_phase = capabilities_by_phase[phase]
            
            if caps_in_phase:
                st.markdown(f"**{phase.value}** ({len(caps_in_phase)} capabilities)")
                
                for cap in caps_in_phase:
                    col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                    
                    with col1:
                        st.markdown(f"**{cap.id}. {cap.name}**")
                    
                    with col2:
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
                    
                    with col3:
                        current_option = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
                        st.session_state.capability_options[cap.id] = st.selectbox(
                            "Option",
                            options=list(ImplementationOption),
                            index=list(ImplementationOption).index(current_option),
                            format_func=lambda x: x.value,
                            key=f"impl_select_{cap.id}",
                            label_visibility="collapsed"
                        )
                    
                    with col4:
                        st.session_state.capability_included[cap.id] = st.checkbox(
                            "Include",
                            value=st.session_state.capability_included.get(cap.id, True),
                            key=f"include_checkbox_{cap.id}",
                            label_visibility="collapsed"
                        )
                
                st.markdown("---")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("✅ Include All", use_container_width=True):
                for cap in st.session_state.capabilities:
                    st.session_state.capability_included[cap.id] = True
                st.rerun()
        
        with col2:
            if st.button("❌ Exclude All", use_container_width=True):
                for cap in st.session_state.capabilities:
                    st.session_state.capability_included[cap.id] = False
                st.rerun()
        
        with col3:
            if st.button("🔄 Reset", use_container_width=True):
                SessionManager.load_config_file(st.session_state.current_config_file)
                st.rerun()
        
        with col4:
            if st.button("⚖️ All Balanced", use_container_width=True):
                for cap in st.session_state.capabilities:
                    st.session_state.capability_options[cap.id] = ImplementationOption.BALANCED
                st.rerun()
    
    def render_capability(self, cap: Capability):
        """Render capability detail"""
        col1, col2 = st.columns([4, 1])
        with col1:
            st.title(f"#{cap.id}: {cap.name}")
        with col2:
            st.session_state.capability_included[cap.id] = st.checkbox(
                "Include", 
                value=st.session_state.capability_included.get(cap.id, True),
                key=f"include_{cap.id}"
            )
        
        cols = st.columns(3)
        with cols[0]: st.info(f"**Phase**: {cap.phase.value}")
        with cols[1]: st.info(f"**Domain**: {cap.domain}")
        with cols[2]:
            selected = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
            st.info(f"**Selected**: {selected.value}")
        
        st.markdown("### Description")
        st.markdown(cap.description)
        
        st.markdown("### Key Features")
        for feature in cap.key_features:
            st.markdown(f"- {feature}")
        
        st.divider()
        
        # ADD THIS SECTION - Detailed Estimation Breakdown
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
        # END OF ADDED SECTION
        
        # Implementation options comparison
        st.markdown("### 🔄 Implementation Options")
        
        col1, col2, col3 = st.columns(3)
        current_selection = st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED)
        options = [ImplementationOption.CHEAPEST, ImplementationOption.BALANCED, ImplementationOption.BEST_IN_CLASS]
        columns = [col1, col2, col3]
        
        for col, option in zip(columns, options):
            with col:
                impl = cap.get_option(option)
                costs = self.engine.calc_capability(cap, option)
                
                is_selected = (option == current_selection)
                border_color = "#28a745" if is_selected else "#dee2e6"
                
                st.markdown(f"""
                    <div style='border: 3px solid {border_color}; border-radius: 10px; padding: 15px;'>
                        <h3>{option.value}</h3>
                    </div>
                """, unsafe_allow_html=True)
                
                if st.button(
                    f"{'✅ Selected' if is_selected else '⭕ Select'} {option.value}",
                    key=f"select_{cap.id}_{option.value}",
                    type="primary" if is_selected else "secondary",
                    use_container_width=True
                ):
                    st.session_state.capability_options[cap.id] = option
                    st.rerun()
                
                st.metric("Delivery Cost", f"£{costs['total_delivery_cost']:,.0f}")
                st.metric("Effort Days", f"£{costs['total_effort_days']:.0f}")
                st.metric("Annual License", f"£{costs['annual_license']:,.0f}")
                st.metric("Annual Infra", f"£{costs['annual_infrastructure']:,.0f}")
                
                st.markdown(f"**Tools:** {impl.tools}")
                st.markdown(f"**Complexity:** {impl.complexity.value}")
        def render_phase_summary(self, phase: Phase):
            """Render phase summary"""
            st.title(f"📦 {phase.value} Summary")
            
            if not st.session_state.phase_included.get(phase, True):
                st.warning(f"⚠️ {phase.value} excluded.")
                return
            
            costs = self.engine.calc_phase(phase)
            
            cols = st.columns(4)
            metrics = [
                ("Capabilities", f"{costs['num_capabilities']}", "In phase"),
                ("Effort Days", f"{costs['total_phase_effort_days']:.0f}", "Total"),
                ("Delivery", f"£{costs['total_phase_delivery']:,.0f}", "One-time"),
                ("Annual Run", f"£{costs['license'] + costs['infrastructure']:,.0f}", "Yearly")
            ]
            
            for col, (label, value, help_text) in zip(cols, metrics):
                with col:
                    self.ui.metric_card(label, value, help_text)
            
            st.divider()
            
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
                    'Option': option.value,
                    'Effort': f"{cap_costs['total_effort_days']:.0f}",
                    'Delivery': f"£{cap_costs['total_delivery_cost']:,.0f}",
                    'Annual License': f"£{cap_costs['annual_license']:,.0f}",
                    'Annual Infra': f"£{cap_costs['annual_infrastructure']:,.0f}"
                })
            
            if cap_data:
                self.ui.cost_table(cap_data)
            else:
                st.warning("No capabilities included.")
        
        def render_totals(self):
            """Render total costs summary"""
            st.title("💰 Total Program Costs")
            
            totals = self.engine.calc_total()
            
            st.markdown("### Executive Summary")
            cols = st.columns(4)
            metrics = [
                ("Total Delivery", f"£{totals['total_delivery']:,.0f}", "One-time"),
                ("Total Effort", f"{totals['total_effort_days']:.0f} days", "Person-days"),
                ("Annual Run", f"£{totals['annual_run_cost']:,.0f}", "Year 1"),
                ("Capabilities", f"{len(totals['included_capabilities'])}/{len(st.session_state.capabilities)}", "Included")
            ]
            
            for col, (label, value, help_text) in zip(cols, metrics):
                with col:
                    self.ui.metric_card(label, value, help_text)
            
            st.divider()
            
            st.markdown("### Cost Breakdown")
            breakdown = [
                {'Category': 'One-Time Delivery', 'Cost (£)': f"£{totals['total_delivery']:,.0f}"},
                {'Category': '', 'Cost (£)': ''},
                {'Category': 'Annual Run Costs:', 'Cost (£)': ''},
                {'Category': '  Licensing', 'Cost (£)': f"£{totals['annual_license']:,.0f}"},
                {'Category': '  Infrastructure', 'Cost (£)': f"£{totals['total_annual_infrastructure']:,.0f}"},
                {'Category': '  LLM API', 'Cost (£)': f"£{totals['annual_llm']:,.0f}"},
                {'Category': '  Support & Maintenance', 'Cost (£)': f"£{totals['annual_support']:,.0f}"},
                {'Category': '', 'Cost (£)': ''},
                {'Category': '**TOTAL DELIVERY**', 'Cost (£)': f"**£{totals['total_delivery']:,.0f}**"},
                {'Category': '**TOTAL ANNUAL RUN**', 'Cost (£)': f"**£{totals['annual_run_cost']:,.0f}**"},
                {'Category': '**TOTAL PROGRAM**', 'Cost (£)': f"**£{totals['total_cost']:,.0f}**"}
            ]
            self.ui.cost_table(breakdown)
            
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
    """Navigation controller"""
    
    @staticmethod
    def render_sidebar():
        """Render navigation sidebar"""
        with st.sidebar:
            st.title("📑 Navigation")
            
            # AI Assistant Panel
            render_ai_assistant_panel()
            
            st.markdown("---")
            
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
                           type="primary" if st.session_state.current_tab == idx else "secondary",
                           key=f"nav_btn_{idx}"):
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
                           type="primary" if st.session_state.current_tab == idx else "secondary",
                           key=f"nav_summary_{idx}"):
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
        
        # Check if Excel is available
        if EXCEL_AVAILABLE:
            formats = ["Excel", "CSV", "JSON"]
        else:
            formats = ["CSV", "JSON"]
            st.caption("⚠️ Excel: `pip install xlsxwriter`")
        
        format_choice = st.selectbox("Format", formats, label_visibility="collapsed", key="export_format")
        
        try:
            engine = CostEngine()
            totals = engine.calc_total()
            
            if format_choice == "Excel":
                if st.button("📥 Download Excel", use_container_width=True, type="primary", key="download_excel_btn"):
                    with st.spinner("Generating Excel workbook..."):
                        try:
                            excel_buffer = generate_excel_export(st.session_state, totals)
                            
                            timestamp = datetime.now().strftime('%Y%m%d_%H%M')
                            filename = f"GenAI_Estimation_{timestamp}.xlsx"
                            
                            st.download_button(
                                label="⬇️ Download Excel File",
                                data=excel_buffer,
                                file_name=filename,
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                use_container_width=True,
                                key="excel_download_final"
                            )
                            
                            st.success("✅ Excel generated!")
                            st.caption(f"📊 {filename}")
                            
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
            
            elif format_choice == "CSV":
                summary_df = pd.DataFrame({
                    'Metric': ['Total Delivery', 'Annual Run', 'Total Program'],
                    'Cost (£)': [totals['total_delivery'], totals['annual_run_cost'], totals['total_cost']]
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
                    'configuration_file': st.session_state.current_config_file,
                    'totals': {
                        'total_delivery': totals['total_delivery'],
                        'annual_run_cost': totals['annual_run_cost'],
                        'total_program_cost': totals['total_cost'],
                        'total_effort_days': totals['total_effort_days']
                    },
                    'breakdown': {
                        'annual_license': totals['annual_license'],
                        'annual_infrastructure': totals['total_annual_infrastructure'],
                        'annual_llm': totals['annual_llm'],
                        'annual_support': totals['annual_support']
                    },
                    'included_capabilities': [
                        {
                            'id': cap.id,
                            'name': cap.name,
                            'phase': cap.phase.value,
                            'option': st.session_state.capability_options.get(cap.id, ImplementationOption.BALANCED).value
                        }
                        for cap in totals['included_capabilities']
                    ]
                }
                
                st.download_button(
                    "📥 Download JSON",
                    data=json.dumps(config, indent=2),
                    file_name=f"GenAI_Export_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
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
                if st.button("⬅️ Previous", use_container_width=True, key="nav_prev"):
                    st.session_state.current_tab -= 1
                    st.rerun()
        
        with col2:
            st.markdown(f"<center>Tab {st.session_state.current_tab + 1} / {max_tab + 1}</center>", unsafe_allow_html=True)
        
        with col3:
            if st.session_state.current_tab < max_tab:
                if st.button("Next ➡️", use_container_width=True, key="nav_next"):
                    st.session_state.current_tab += 1
                    st.rerun()

# ============================================================================
# BRANDING
# ============================================================================

def add_branding():
    """Sidebar branding"""
    with st.sidebar:
        st.markdown("### 🤖 GenAI")
        st.markdown("---")

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Application entry point"""
    SessionManager.initialize()
    add_fixed_quick_stats()
    add_branding()
    Navigation.render_sidebar()
    
    # Tab routing
    renderer = TabRenderer()
    tab = st.session_state.current_tab
    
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
    
    st.divider()
    Navigation.render_nav_buttons()
    
    st.markdown("---")
    st.markdown("<center><small>GenAI Estimation Tool v3.4 | 2025</small></center>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()
