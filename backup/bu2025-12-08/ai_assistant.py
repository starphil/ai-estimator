"""
AI Assistant Module for GenAI Estimator
Uses instruction-based modifications to avoid large JSON responses
"""

import json
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from typing import Tuple
import time
import os

class PromptLoader:
    """Load prompts from external files"""
    
    @staticmethod
    def load_prompt(prompt_name: str, **kwargs) -> str:
        """Load and format prompt from file"""
        prompt_file = f"prompts/{prompt_name}.txt"
        
        try:
            with open(prompt_file, 'r', encoding='utf-8') as f:
                prompt_template = f.read()
            
            result = prompt_template
            for key, value in kwargs.items():
                placeholder = "{" + key + "}"
                result = result.replace(placeholder, str(value))
            
            return result
        except FileNotFoundError:
            raise Exception(f"Prompt file not found: {prompt_file}")
        except Exception as e:
            raise Exception(f"Error loading prompt: {str(e)}")


class BedrockClient:
    """AWS Bedrock client - optimized with instruction-based modifications"""
    
    def __init__(self):
        self.client = None
        self.model_id = None
        self.region = None
        self.prompt_loader = PromptLoader()
        self.max_retries = 3
        self.retry_delay = 2
        self.read_timeout = 120
        self.connect_timeout = 10
    
    def _refresh_credentials(self):
        """Refresh AWS credentials"""
        try:
            print("   🔄 Refreshing credentials...")
            session = boto3.Session()
            credentials = session.get_credentials()
            if credentials:
                credentials.get_frozen_credentials()
            
            self.client = boto3.client(
                service_name='bedrock-runtime',
                region_name=self.region,
                config=boto3.session.Config(
                    retries={'max_attempts': 3, 'mode': 'adaptive'},
                    connect_timeout=self.connect_timeout,
                    read_timeout=self.read_timeout
                )
            )
            print("   ✅ Refreshed")
            return True
        except Exception as e:
            print(f"   ❌ Failed: {e}")
            return False
    
    def _get_available_claude_models(self):
        """Get Claude models (Global first)"""
        return [
            'global.anthropic.claude-sonnet-4-5-20250929-v1:0',
            'global.anthropic.claude-haiku-4-5-20251001-v1:0',
            'eu.anthropic.claude-sonnet-4-5-20250929-v1:0',
            'eu.anthropic.claude-haiku-4-5-20251001-v1:0',
            'anthropic.claude-sonnet-4-5-20250929-v1:0',
            'anthropic.claude-3-7-sonnet-20250219-v1:0',
        ]
    
    def _test_model(self, model_id: str) -> bool:
        """Test model availability"""
        try:
            body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 10,
                "messages": [{"role": "user", "content": "test"}],
                "temperature": 1.0
            })
            response = self.client.invoke_model(modelId=model_id, body=body)
            response_body = json.loads(response['body'].read())
            return 'content' in response_body and len(response_body['content']) > 0
        except:
            return False
    
    def _find_working_model(self) -> Tuple[bool, str]:
        """Find working model"""
        print(f"\n🔍 Finding Claude model in {self.region}...")
        for model_id in self._get_available_claude_models():
            print(f"   Testing: {self._get_model_display_name(model_id)}")
            if self._test_model(model_id):
                print(f"   ✅ Available\n")
                return True, model_id
        print(f"   ❌ None available\n")
        return False, None
        
    def initialize(self, region: str = None) -> Tuple[bool, str]:
        """Initialize Bedrock"""
        try:
            if region is None:
                region = 'eu-west-2'
            self.region = region
            os.makedirs('prompts', exist_ok=True)
            
            self.client = boto3.client(
                service_name='bedrock-runtime',
                region_name=region,
                config=boto3.session.Config(
                    retries={'max_attempts': 3, 'mode': 'adaptive'},
                    connect_timeout=self.connect_timeout,
                    read_timeout=self.read_timeout
                )
            )
            
            success, model_id = self._find_working_model()
            if not success:
                return False, "No models available. Enable in AWS Console."
            
            self.model_id = model_id
            return True, f"Connected: {self._get_model_display_name(model_id)}"
        except Exception as e:
            return False, f"Failed: {e}"
    
    def _get_model_display_name(self, model_id: str) -> str:
        """Get friendly name"""
        if 'global.anthropic.claude-sonnet-4-5' in model_id:
            return "Claude Sonnet 4.5 (Global)"
        elif 'global.anthropic.claude-haiku-4-5' in model_id:
            return "Claude Haiku 4.5 (Global)"
        elif 'eu.anthropic.claude-sonnet-4-5' in model_id:
            return "Claude Sonnet 4.5 (EU)"
        elif 'claude-sonnet-4-5' in model_id:
            return "Claude Sonnet 4.5"
        elif '3-7-sonnet' in model_id:
            return "Claude 3.7 Sonnet"
        return model_id
    
    def get_model_info(self) -> str:
        """Get model info"""
        if not self.model_id:
            return "Not connected"
        return self._get_model_display_name(self.model_id)
    
    def modify_config_from_chat(self, json_content: str, user_request: str) -> Tuple[bool, str]:
        """Modify config using instruction-based approach"""
        try:
            parsed = json.loads(json_content)
            
            print(f"\n🤖 Processing: {user_request[:80]}...")
            print(f"📊 Config: {len(parsed['capabilities'])} capabilities")
            
            # Create summary for AI
            summary = {
                'roles': list(parsed['roles'].keys()),
                'pricing_fields': list(parsed['pricing_rules'].keys()),
                'scaling_fields': list(parsed['scaling_defaults'].keys()),
                'capabilities': [
                    {'id': c['id'], 'name': c['name'], 'phase': c['phase']}
                    for c in parsed['capabilities']
                ],
                'sample_values': {
                    'sample_role_rate': list(parsed['roles'].values())[0].get('day_rate', 1000),
                    'sample_scaling': parsed['scaling_defaults']['active_users'][0] if 'active_users' in parsed['scaling_defaults'] else 5000,
                    'sample_pricing': parsed['pricing_rules'].get('compute_vcpu_hour', 0.1)
                }
            }
            
            # Create instruction prompt
            prompt = f"""Analyze this request and return modification instructions as JSON.

CONFIG SUMMARY:
{json.dumps(summary, indent=2)}

USER REQUEST: {user_request}

Return JSON with ONE of these formats:

1. Effort changes: {{"modify_type": "effort", "percentage_change": 20}}
2. Pricing changes: {{"modify_type": "pricing", "percentage_change": -15}}
3. Role rate changes: {{"modify_type": "roles", "percentage_change": 10}}
4. Scaling changes: {{"modify_type": "scaling", "field": "active_users", "index": 0, "value": 50000}}
5. Exclude capability: {{"modify_type": "capability", "capability_id": 5, "action": "exclude"}}
6. Change option: {{"modify_type": "capability", "capability_id": 3, "action": "change_option", "option": "Cheapest"}}
7. Exclude phase: {{"modify_type": "phase", "phase_name": "Phase 3: Next-Gen (M13-18)", "action": "exclude"}}

Output JSON starting with opening brace:"""
            
            print(f"📤 Requesting instructions...")
            response = self._invoke_model(prompt, max_tokens=1000)
            
            print(f"📥 Response: {response[:200]}...")
            
            instructions = self._extract_instructions(response)
            print(f"📋 Instructions: {instructions}")
            
            print(f"🔧 Applying...")
            modified = self._apply_instructions(parsed, instructions)
            
            json_str = json.dumps(modified, indent=2)
            print(f"✅ Complete\n")
            return True, json_str
            
        except Exception as e:
            import traceback
            print(f"❌ Error:\n{traceback.format_exc()}")
            return False, f"Error: {str(e)}"
    
    def _extract_instructions(self, response: str) -> dict:
        """Extract instruction JSON"""
        response = response.strip()
        
        if 'json' in response.lower():
            parts = response.split('```')
            for part in parts:
                part = part.strip()
                if part.startswith('json'):
                    part = part[4:].strip()
                if part.startswith('{'):
                    response = part
                    break
        
        start = response.find('{')
        end = response.rfind('}')
        
        if start >= 0 and end >= 0:
            json_str = response[start:end+1]
            return json.loads(json_str)
        
        raise Exception("No valid instruction JSON found")
    
    def _apply_instructions(self, config: dict, instructions: dict) -> dict:
        """Apply modification instructions"""
        modify_type = instructions.get('modify_type')
        
        if modify_type == 'effort':
            pct = instructions.get('percentage_change', 0)
            mult = 1 + (pct / 100)
            print(f"   Effort: {pct:+.0f}% (×{mult:.2f})")
            
            changes_made = 0
            for cap in config['capabilities']:
                for impl_name, impl_data in cap.get('implementations', {}).items():
                    if isinstance(impl_data, dict) and 'base_effort_days' in impl_data:
                        old = impl_data['base_effort_days']
                        impl_data['base_effort_days'] = int(old * mult)
                        changes_made += 1
                        
                        if 'roles' in impl_data and isinstance(impl_data['roles'], dict):
                            for role in impl_data['roles']:
                                impl_data['roles'][role] = int(impl_data['roles'][role] * mult)
            
            print(f"   ✅ Modified {changes_made} implementations")
            return config
        
        elif modify_type == 'pricing':
            pct = instructions.get('percentage_change', 0)
            mult = 1 + (pct / 100)
            print(f"   Pricing: {pct:+.0f}% (×{mult:.2f})")
            
            for key, value in config['pricing_rules'].items():
                if isinstance(value, (int, float)) and key != 'support_maintenance_pct':
                    old = value
                    config['pricing_rules'][key] = round(value * mult, 3)
                    print(f"   {key}: {old} → {config['pricing_rules'][key]}")
            
            return config
        
        elif modify_type == 'roles':
            pct = instructions.get('percentage_change', 0)
            mult = 1 + (pct / 100)
            print(f"   Roles: {pct:+.0f}% (×{mult:.2f})")
            
            for role_name, role_data in config['roles'].items():
                if 'day_rate' in role_data:
                    old = role_data['day_rate']
                    role_data['day_rate'] = int(role_data['day_rate'] * mult)
                    print(f"   {role_name}: £{old} → £{role_data['day_rate']}")
            
            return config
        
        elif modify_type == 'scaling':
            field = instructions.get('field')
            index = instructions.get('index', 0)
            value = instructions.get('value')
            
            print(f"   Scaling: {field}[{index}] = {value}")
            
            if field in config['scaling_defaults']:
                old = config['scaling_defaults'][field][index]
                config['scaling_defaults'][field][index] = value
                print(f"   {field}: {old} → {value}")
            
            return config
        
        elif modify_type == 'capability':
            cap_id = instructions.get('capability_id')
            action = instructions.get('action')
            
            if action == 'exclude':
                print(f"   Excluding capability {cap_id}")
                if '_metadata' in config and 'selected_capabilities' in config['_metadata']:
                    for cap_meta in config['_metadata']['selected_capabilities']:
                        if cap_meta['id'] == cap_id:
                            cap_meta['included'] = False
                            print(f"   ✅ Capability {cap_id} excluded")
            
            elif action == 'change_option':
                option = instructions.get('option', 'Balanced')
                print(f"   Capability {cap_id} → {option}")
                if '_metadata' in config and 'selected_capabilities' in config['_metadata']:
                    for cap_meta in config['_metadata']['selected_capabilities']:
                        if cap_meta['id'] == cap_id:
                            cap_meta['implementation_option'] = option
                            print(f"   ✅ Capability {cap_id} changed to {option}")
            
            return config
        
        elif modify_type == 'phase':
            phase = instructions.get('phase_name')
            action = instructions.get('action')
            
            if action == 'exclude':
                print(f"   Excluding {phase}")
                if '_metadata' in config and 'phases_included' in config['_metadata']:
                    if phase in config['_metadata']['phases_included']:
                        config['_metadata']['phases_included'][phase] = False
                        print(f"   ✅ {phase} excluded")
            
            return config
        
        else:
            print(f"   ⚠️  Unknown type: {modify_type}")
            return config
    
    def _invoke_model(self, prompt: str, max_tokens: int = 4096) -> str:
        """Invoke model with retry"""
        if not self.client or not self.model_id:
            raise Exception("Not connected")
        
        for attempt in range(self.max_retries):
            try:
                body = json.dumps({
                    "anthropic_version": "bedrock-2023-05-31",
                    "max_tokens": max_tokens,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.7
                })
                
                print(f"   Attempt {attempt + 1}/{self.max_retries}...")
                
                response = self.client.invoke_model(modelId=self.model_id, body=body)
                response_body = json.loads(response['body'].read())
                
                if 'content' not in response_body or len(response_body['content']) == 0:
                    raise Exception("Empty response")
                
                print(f"   ✅ Success")
                return response_body['content'][0]['text']
                
            except ClientError as e:
                error_code = e.response['Error']['Code']
                
                if error_code == 'ThrottlingException' and attempt < self.max_retries - 1:
                    wait = self.retry_delay * (attempt + 1)
                    print(f"   ⏳ Throttled, waiting {wait}s...")
                    time.sleep(wait)
                    continue
                
                elif error_code == 'AccessDeniedException':
                    raise Exception("Access denied. Enable models in AWS Console.")
                
                raise Exception(f"{error_code}: {e.response['Error'].get('Message', '')}")
            
            except Exception as e:
                if 'timeout' in str(e).lower() and attempt < self.max_retries - 1:
                    wait = 5 * (attempt + 1)
                    print(f"   ⏳ Timeout, waiting {wait}s...")
                    time.sleep(wait)
                    continue
                raise
        
        raise Exception("Failed after retries")
    
    def _get_model_display_name(self, model_id: str) -> str:
        """Friendly name"""
        if 'global' in model_id and 'sonnet-4-5' in model_id:
            return "Claude Sonnet 4.5 (Global)"
        elif 'global' in model_id and 'haiku-4-5' in model_id:
            return "Claude Haiku 4.5 (Global)"
        elif 'eu' in model_id and 'sonnet-4-5' in model_id:
            return "Claude Sonnet 4.5 (EU)"
        return model_id
    
    def get_model_info(self) -> str:
        """Get info"""
        return self._get_model_display_name(self.model_id) if self.model_id else "Not connected"