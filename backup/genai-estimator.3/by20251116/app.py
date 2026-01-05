
"""
GenAI Foundational Components - Streamlit Estimation Tool (v3.3)
========================================================================
Compact, flexible estimation interface with dynamic configuration.
Now with AI-powered configuration editing using AWS Bedrock Claude Sonnet 4.5
Optimized for AWS Cloud9 environment (uses IAM role credentials)

Author: GenAI Architecture Team
Version: 3.3
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
from typing import Dict, List, Optional
import json
import os
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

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
# PROMPT LOADER
# ============================================================================

class PromptLoader:
    """Load prompts from external files"""
    
    @staticmethod
    def load_prompt(prompt_name: str, **kwargs) -> str:
        """Load and format prompt from file"""
        prompt_file = f"prompts/{prompt_name}.txt"
        
        try:
            with open(prompt_file, 'r', encoding='utf-8') as f:
                prompt_template = f.read()
            return prompt_template.format(**kwargs)
        except FileNotFoundError:
            raise Exception(f"Prompt file not found: {prompt_file}")
        except KeyError as e:
            raise Exception(f"Missing prompt parameter: {e}")
        except Exception as e:
            raise Exception(f"Error loading prompt: {str(e)}")

# ============================================================================
# AWS BEDROCK CLIENT (FIXED)
# ============================================================================

class BedrockClient:
    """AWS Bedrock client for Claude (Cloud9 optimized)"""
    
    def __init__(self):
        self.client = None
        self.model_id = None
        self.region = None
        self.prompt_loader = PromptLoader()
    
    def _get_available_claude_models(self):
        """Get list of available Claude models in priority order"""
        return [
            'us.anthropic.claude-sonnet-4-5-v2:0',
            'us.anthropic.claude-sonnet-4-5-v1:0',
            'anthropic.claude-sonnet-4-5-20250929-v1:0',
            'us.anthropic.claude-3-5-sonnet-20241022-v2:0',
            'anthropic.claude-3-5-sonnet-20241022-v2:0',
            'us.anthropic.claude-3-5-sonnet-20240620-v1:0',
            'anthropic.claude-3-5-sonnet-20240620-v1:0',
        ]
    
    def _test_model(self, model_id: str) -> bool:
        """Test if a model is available"""
        try:
            test_body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 10,
                "messages": [{"role": "user", "content": "Hi"}]
            })
            
            self.client.invoke_model(modelId=model_id, body=test_body)
            return True
        except Exception:
            return False
    
    def _find_working_model(self) -> tuple:
        """Find first working Claude model"""
        models_to_try = self._get_available_claude_models()
        
        for model_id in models_to_try:
            if self._test_model(model_id):
                return True, model_id
        
        return False, None
        
    def initialize(self, region: str = None):
        """Initialize Bedrock client using IAM role (Cloud9)"""
        try:
            if region is None:
                try:
                    import requests
                    region = requests.get(
                        'http://169.254.169.254/latest/meta-data/placement/region',
                        timeout=1
                    ).text
                except:
                    region = 'us-east-1'
            
            self.region = region
            self.client = boto3.client('bedrock-runtime', region_name=region)
            
            success, model_id = self._find_working_model()
            
            if not success:
                return False, f"No Claude models available in {region}. Check model access in Bedrock Console."
            
            self.model_id = model_id
            model_name = self._get_model_display_name(model_id)
            
            return True, f"Connected to {region} using {model_name}"
            
        except NoCredentialsError:
            return False, "No AWS credentials found. Ensure your Cloud9 instance has proper IAM role."
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'AccessDeniedException':
                return False, "Access denied. Ensure IAM role has 'bedrock:InvokeModel' permission."
            elif error_code == 'UnrecognizedClientException':
                return False, f"Bedrock not available in {region}. Try us-east-1, us-west-2, or eu-west-1."
            else:
                return False, f"AWS Error: {e.response['Error']['Message']}"
        except Exception as e:
            return False, f"Connection failed: {str(e)}"
    
    def _get_model_display_name(self, model_id: str) -> str:
        """Get friendly display name for model"""
        if '4-5' in model_id or '4.5' in model_id:
            return "Claude Sonnet 4.5"
        elif '3-5' in model_id or '3.5' in model_id:
            if 'v2' in model_id:
                return "Claude 3.5 Sonnet v2"
            else:
                return "Claude 3.5 Sonnet"
        else:
            return model_id
    
    def get_model_info(self) -> str:
        """Get current model information"""
        if not self.model_id:
            return "No model selected"
        return f"{self._get_model_display_name(self.model_id)} ({self.model_id})"
    
    def validate_json(self, json_content: str) -> tuple:
        """Validate JSON structure"""
        try:
            parsed = json.loads(json_content)
            prompt = self.prompt_loader.load_prompt(
                'validation_prompt',
                json_content=json.dumps(parsed, indent=2)[:10000]
            )
            response = self._invoke_model(prompt)
            return True, response
        except json.JSONDecodeError as e:
            return False, f"Invalid JSON syntax at line {e.lineno}: {str(e)}"
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def suggest_improvements(self, json_content: str, user_request: str) -> tuple:
        """Suggest improvements to configuration"""
        try:
            parsed = json.loads(json_content)
            summary = {
                'num_capabilities': len(parsed.get('capabilities', [])),
                'num_roles': len(parsed.get('roles', {})),
                'scaling_users': parsed.get('scaling_defaults', {}).get('active_users', []),
                'total_effort': sum(
                    c.get('implementations', {}).get('Balanced', {}).get('base_effort_days', 0)
                    for c in parsed.get('capabilities', [])
                )
            }
            
            prompt = self.prompt_loader.load_prompt(
                'improvement_prompt',
                num_capabilities=summary['num_capabilities'],
                num_roles=summary['num_roles'],
                scaling_users=summary['scaling_users'],
                total_effort=summary['total_effort'],
                json_content=json.dumps(parsed, indent=2)[:8000],
                user_request=user_request
            )
            response = self._invoke_model(prompt)
            return True, response
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def auto_fix_json(self, json_content: str) -> tuple:
        """Attempt to automatically fix JSON issues"""
        try:
            prompt = self.prompt_loader.load_prompt(
                'autofix_prompt',
                json_content=json_content[:10000]
            )
            response = self._invoke_model(prompt, max_tokens=15000)
            json_str = self._extract_json_from_response(response)
            parsed = json.loads(json_str)
            return True, json_str
        except json.JSONDecodeError as e:
            return False, f"Auto-fix incomplete. JSON still invalid at line {e.lineno}: {str(e)}"
        except Exception as e:
            return False, f"Auto-fix failed: {str(e)}"
    
    def chat_about_config(self, json_content: str, conversation_history: List[Dict], user_message: str) -> tuple:
        """Interactive chat about configuration"""
        try:
            parsed = json.loads(json_content)
            config_summary = {
                'num_capabilities': len(parsed.get('capabilities', [])),
                'sample_roles': ', '.join(list(parsed.get('roles', {}).keys())[:5]),
                'scaling_keys': ', '.join(list(parsed.get('scaling_defaults', {}).keys())),
                'phases': ', '.join(list(set(c.get('phase', 'Unknown') for c in parsed.get('capabilities', []))))
            }
            
            conv_history = ""
            for msg in conversation_history[-8:]:
                conv_history += f"\n{msg['role'].capitalize()}: {msg['content'][:200]}"
            
            prompt = self.prompt_loader.load_prompt(
                'chat_prompt',
                num_capabilities=config_summary['num_capabilities'],
                sample_roles=config_summary['sample_roles'],
                scaling_keys=config_summary['scaling_keys'],
                phases=config_summary['phases'],
                conversation_history=conv_history,
                user_message=user_message
            )
            response = self._invoke_model(prompt, max_tokens=2000)
            return True, response
        except Exception as e:
            return False, f"Chat error: {str(e)}"
    
    def generate_config_from_description(self, description: str, base_config: Optional[str] = None) -> tuple:
        """Generate configuration from description"""
        try:
            if base_config:
                prompt = self.prompt_loader.load_prompt(
                    'generate_modify_prompt',
                    description=description,
                    base_config=base_config[:5000]
                )
            else:
                prompt = self.prompt_loader.load_prompt(
                    'generate_scratch_prompt',
                    description=description
                )
            
            response = self._invoke_model(prompt, max_tokens=20000)
            json_str = self._extract_json_from_response(response)
            parsed = json.loads(json_str)
            
            required = ['roles', 'pricing_rules', 'scaling_defaults', 'capabilities']
            missing = [r for r in required if r not in parsed]
            if missing:
                return False, f"Generated config missing required fields: {', '.join(missing)}"
            
            return True, json_str
        except json.JSONDecodeError as e:
            return False, f"Generated invalid JSON at line {e.lineno}: {str(e)}"
        except Exception as e:
            return False, f"Generation failed: {str(e)}"
    
    def _extract_json_from_response(self, response: str) -> str:
        """Extract JSON from AI response"""
        if "```json" in response:
            json_str = response.split("```json")[1].split("```")[0].strip()
        elif "```" in response:
            json_str = response.split("```")[1].split("```")[0].strip()
        else:
            json_str = response.strip()
        
        if json_str.startswith('{'):
            json_str = '{' + json_str.split('{', 1)[1]
        if json_str.endswith('}'):
            json_str = json_str.rsplit('}', 1)[0] + '}'
        
        return json_str
    
    def _invoke_model(self, prompt: str, max_tokens: int = 4096) -> str:
        """Invoke Bedrock model"""
        if not self.client or not self.model_id:
            raise Exception("Bedrock client not initialized. Click 'Connect to Bedrock' first.")
        
        try:
            body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "top_p": 0.9
            })
            
            response = self.client.invoke_model(modelId=self.model_id, body=body)
            response_body = json.loads(response['body'].read())
            return response_body['content'][0]['text']
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == 'ThrottlingException':
                raise Exception("Rate limit exceeded. Please wait and try again.")
            elif error_code == 'ModelNotReadyException':
                raise Exception("Model is loading. Please wait 30 seconds and try again.")
            elif error_code == 'ValidationException':
                success, new_model = self._find_working_model()
                if success and new_model != self.model_id:
                    self.model_id = new_model
                    return self._invoke_model(prompt, max_tokens)
                raise Exception("Model validation failed. Try reconnecting.")
            else:
                raise Exception(f"Bedrock API error: {e.response['Error']['Message']}")
        except Exception as e:
            raise Exception(f"Model invocation failed: {str(e)}")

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
            'ai_chat_history': [],
            'show_ai_panel': False,
            'capability_included': {},
            'capability_options': {},
            'phase_included': {},
            'cost_types_included': {}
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
# AI ASSISTANT PANEL (FIXED - No Nested Expanders)
# ============================================================================

def render_ai_assistant_panel():
    """Render AI Assistant as collapsible sidebar panel"""
    
    with st.expander("🤖 AI Configuration Assistant", expanded=st.session_state.get('show_ai_panel', False)):
        
        if not st.session_state.bedrock_connected:
            st.markdown("### 🔐 Connect to AWS Bedrock")
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                region = st.selectbox(
                    "Region",
                    ["us-east-1", "us-west-2", "eu-west-1", "eu-central-1"],
                    key="bedrock_region_select"
                )
            
            with col2:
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
                            st.markdown("---")
                            st.markdown("**💡 Troubleshooting:**")
                            st.markdown("""
                            1. **No models available**: Go to AWS Console → Bedrock → Model access
                            2. **Access Denied**: Check IAM role has `bedrock:InvokeModel` permission
                            3. **Region Not Supported**: Try us-east-1
                            """)
        
        else:
            model_info = st.session_state.bedrock_client.get_model_info()
            st.success(f"✅ {model_info}")
            
            ai_tab = st.radio(
                "Feature",
                ["💬 Chat", "✅ Validate", "💡 Improve", "🎨 Generate"],
                horizontal=True,
                label_visibility="collapsed",
                key="ai_feature_tab"
            )
            
            st.markdown("---")
            
            if ai_tab == "💬 Chat":
                render_chat_compact()
            elif ai_tab == "✅ Validate":
                render_validate_compact()
            elif ai_tab == "💡 Improve":
                render_improve_compact()
            else:
                render_generate_compact()

def render_chat_compact():
    """Compact chat interface"""
    try:
        with open(st.session_state.current_config_file, 'r') as f:
            current_json = f.read()
    except:
        current_json = "{}"
    
    user_message = st.text_input("Ask about config", key="chat_input_compact")
    
    if st.button("📤 Send", use_container_width=True, key="chat_send_btn"):
        if user_message:
            st.session_state.ai_chat_history.append({'role': 'user', 'content': user_message})
            
            with st.spinner("Thinking..."):
                try:
                    success, response = st.session_state.bedrock_client.chat_about_config(
                        current_json, st.session_state.ai_chat_history, user_message
                    )
                    if success:
                        st.session_state.ai_chat_history.append({'role': 'assistant', 'content': response})
                        st.rerun()
                    else:
                        st.error(response)
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    if st.session_state.ai_chat_history:
        st.markdown("**Recent Messages:**")
        for msg in st.session_state.ai_chat_history[-3:]:
            if msg['role'] == 'user':
                st.markdown(f"**You:** {msg['content'][:100]}...")
            else:
                st.markdown(f"**AI:** {msg['content'][:200]}...")
        
        if st.button("🗑️ Clear History", key="clear_chat"):
            st.session_state.ai_chat_history = []
            st.rerun()

def render_validate_compact():
    """Compact validation"""
    if st.button("🔍 Validate Config", use_container_width=True, key="validate_btn"):
        try:
            with open(st.session_state.current_config_file, 'r') as f:
                current_json = f.read()
            
            with st.spinner("Validating..."):
                success, result = st.session_state.bedrock_client.validate_json(current_json)
                if success:
                    st.success("✅ Validation Complete")
                    st.markdown(result)
                else:
                    st.error(result)
        except Exception as e:
            st.error(f"Error: {str(e)}")

def render_improve_compact():
    """Compact improvement suggestions"""
    user_request = st.text_area("What to improve?", height=80, key="improve_request_compact")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("💰 Cut costs", key="quick_cost"):
            st.session_state.improve_quick_request = "Reduce total costs by 20%"
            st.rerun()
    with col2:
        if st.button("⚡ Speed up", key="quick_speed"):
            st.session_state.improve_quick_request = "Optimize for faster delivery"
            st.rerun()
    with col3:
        if st.button("📈 Scale up", key="quick_scale"):
            st.session_state.improve_quick_request = "Scale to 100K users"
            st.rerun()
    
    if 'improve_quick_request' in st.session_state and st.session_state.improve_quick_request:
        user_request = st.session_state.improve_quick_request
        st.info(f"Quick request: {user_request}")
    
    if st.button("✨ Get Suggestions", use_container_width=True, key="improve_btn"):
        if user_request:
            try:
                with open(st.session_state.current_config_file, 'r') as f:
                    current_json = f.read()
                
                with st.spinner("Analyzing..."):
                    success, suggestions = st.session_state.bedrock_client.suggest_improvements(
                        current_json, user_request
                    )
                    if success:
                        st.success("💡 AI Recommendations:")
                        st.markdown(suggestions)
                    else:
                        st.error(suggestions)
                
                if 'improve_quick_request' in st.session_state:
                    st.session_state.improve_quick_request = ""
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")
        else:
            st.warning("Please describe what you'd like to improve")

def render_generate_compact():
    """Compact generation"""
    description = st.text_area("Describe desired config", height=80, key="generate_desc_compact", 
                               placeholder="E.g., 'Create a cost-optimized config for 10,000 users'")
    
    if st.button("🚀 Generate", use_container_width=True, key="generate_btn"):
        if description:
            with st.spinner("Generating (30-60 seconds)..."):
                try:
                    success, generated_json = st.session_state.bedrock_client.generate_config_from_description(description)
                    
                    if success:
                        st.success("✅ Config Generated!")
                        st.markdown("**Preview:**")
                        st.code(generated_json[:500] + "\n...(truncated)", language="json")
                        
                        save_filename = st.text_input(
                            "Save as", 
                            value=f"generated_{datetime.now().strftime('%Y%m%d_%H%M')}.json", 
                            key="gen_filename"
                        )
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button("💾 Save", use_container_width=True, key="save_gen"):
                                try:
                                    with open(save_filename, 'w') as f:
                                        f.write(json.dumps(json.loads(generated_json), indent=2))
                                    st.success(f"✅ Saved to {save_filename}")
                                except Exception as e:
                                    st.error(f"Save failed: {str(e)}")
                        
                        with col2:
                            if st.button("🔄 Load", use_container_width=True, key="load_gen"):
                                try:
                                    with open(save_filename, 'w') as f:
                                        f.write(json.dumps(json.loads(generated_json), indent=2))
                                    SessionManager.load_config_file(save_filename)
                                    st.success("✅ Config loaded!")
                                    st.balloons()
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Load failed: {str(e)}")
                    else:
                        st.error(generated_json)
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("⚠️ Please provide a description")

# ============================================================================
# TAB RENDERERS (COMPLETE)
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
                st.metric("Effort Days", f"{costs['total_effort_days']:.0f}")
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
        
        format_choice = st.selectbox("Format", ["CSV", "JSON"], label_visibility="collapsed", key="export_format")
        
        try:
            engine = CostEngine()
            totals = engine.calc_total()
            
            if format_choice == "CSV":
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
    st.markdown("<center><small>GenAI Estimation Tool v3.3 | 2025</small></center>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()
