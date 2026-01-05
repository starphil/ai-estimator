"""
GenAI Foundational Components - JSON-Driven Estimation Profile
==============================================================
Flexible, data-driven estimation with JSON configuration support.

Author: GenAI Architecture Team
Version: 2.0
Last Updated: 2025
"""

import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum
from pathlib import Path

# ============================================================================
# ENUMS
# ============================================================================

class Complexity(Enum):
    SIMPLE = "Simple"
    MEDIUM = "Medium"
    COMPLEX = "Complex"

class Phase(Enum):
    PHASE_1 = "Phase 1"
    PHASE_2 = "Phase 2"
    PHASE_3 = "Phase 3"

class ImplementationOption(Enum):
    CHEAPEST = "Cheapest"
    BALANCED = "Balanced"
    BEST_IN_CLASS = "Best-in-Class"

# ============================================================================
# DATA MODELS
# ============================================================================

@dataclass
class Role:
    name: str
    day_rate_gbp: float
    description: str = ""
    
    @property
    def annual_rate_gbp(self) -> float:
        return self.day_rate_gbp * 233
    
    @classmethod
    def from_dict(cls, name: str, data: dict) -> 'Role':
        return cls(
            name=name,
            day_rate_gbp=data['day_rate'],
            description=data.get('description', '')
        )

@dataclass
class ScalingFactors:
    """Year-indexed scaling parameters (0=Year1, 1=Year2, 2=Year3)"""
    active_users: List[int]
    requests_per_month: List[int]
    document_corpus_gb: List[int]
    documents_per_day: List[int]
    avg_prompt_tokens: List[int]
    avg_completion_tokens: List[int]
    agent_workflows_per_month: List[int]
    
    def get(self, param: str, year: int) -> int:
        """Get parameter for specific year (1-indexed)"""
        values = getattr(self, param)
        return values[year - 1] if 0 < year <= len(values) else 0
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ScalingFactors':
        return cls(**data)
@dataclass
class PricingRules:
    compute_vcpu_hour: float
    storage_gb_month: float
    vector_db_gb_month: float
    llm_input_default: float
    llm_output_default: float
    support_maintenance_pct: float
    complexity_multipliers: Dict[str, float]
    phase_overheads: Dict[str, int]
    
    # Optional overhead fields
    infrastructure_setup_days: int = 15
    llm_provisioning_days: int = 2
    security_assessment_days: int = 5
    compliance_documentation_days: int = 3
    
    @classmethod
    def from_dict(cls, data: dict) -> 'PricingRules':
        return cls(
            compute_vcpu_hour=data['compute_vcpu_hour'],
            storage_gb_month=data['storage_gb_month'],
            vector_db_gb_month=data['vector_db_gb_month'],
            llm_input_default=data['llm_input_default'],
            llm_output_default=data['llm_output_default'],
            support_maintenance_pct=data['support_maintenance_pct'],
            complexity_multipliers=data['complexity_multipliers'],
            phase_overheads=data['phase_overheads'],
            infrastructure_setup_days=data.get('infrastructure_setup_days', 15),
            llm_provisioning_days=data.get('llm_provisioning_days', 2),
            security_assessment_days=data.get('security_assessment_days', 5),
            compliance_documentation_days=data.get('compliance_documentation_days', 3)
        )

@dataclass
class ImplementationDetails:
    option: ImplementationOption
    tools: str
    deployment: str
    base_effort_days: int
    roles: Dict[str, int]
    annual_license_gbp: float
    base_monthly_infra_gbp: float
    complexity: Complexity
    pros: List[str]
    cons: List[str]
    
    def calculate_effort(self, scaling: ScalingFactors, year: int = 1) -> int:
        """Calculate scaled effort"""
        base = self.base_effort_days
        user_factor = 1 + (scaling.get('active_users', year) / 100000)
        data_factor = 1 + (scaling.get('document_corpus_gb', year) / 10000)
        return int(base * user_factor * data_factor)
    
    def calculate_infra(self, scaling: ScalingFactors, year: int = 1) -> float:
        """Calculate scaled infrastructure"""
        base = self.base_monthly_infra_gbp
        request_factor = 1 + (scaling.get('requests_per_month', year) / 10000000)
        return base * request_factor
    
    @property
    def annual_infra_gbp(self) -> float:
        return self.base_monthly_infra_gbp * 12
    
    def total_effort_cost_gbp(self, roles_dict: Dict[str, Role]) -> float:
        return sum(days * roles_dict[role].day_rate_gbp 
                   for role, days in self.roles.items() 
                   if role in roles_dict)
    
    @classmethod
    def from_dict(cls, option: ImplementationOption, data: dict) -> 'ImplementationDetails':
        return cls(
            option=option,
            tools=data['tools'],
            deployment=data['deployment'],
            base_effort_days=data['base_effort_days'],
            roles=data['roles'],
            annual_license_gbp=data['annual_license_gbp'],
            base_monthly_infra_gbp=data['base_monthly_infra_gbp'],
            complexity=Complexity[data['complexity'].upper()],
            pros=data['pros'],
            cons=data['cons']
        )

@dataclass
class Capability:
    id: int
    name: str
    domain: str
    phase: Phase
    description: str
    key_features: List[str]
    options: Dict[ImplementationOption, ImplementationDetails]
    tech_gaps: List[str] = field(default_factory=list)
    oss_recommendations: List[str] = field(default_factory=list)
    scaling_notes: str = ""
    
    def get_option(self, option: ImplementationOption) -> ImplementationDetails:
        return self.options[option]
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Capability':
        # Parse implementations
        options = {}
        for opt_name, opt_data in data['implementations'].items():
            # Handle different naming conventions
            opt_name_normalized = opt_name.upper().replace('-', '_').replace(' ', '_')
            try:
                option_enum = ImplementationOption[opt_name_normalized]
            except KeyError:
                # Fallback mapping
                if 'CHEAP' in opt_name_normalized:
                    option_enum = ImplementationOption.CHEAPEST
                elif 'BALANC' in opt_name_normalized:
                    option_enum = ImplementationOption.BALANCED
                elif 'BEST' in opt_name_normalized or 'CLASS' in opt_name_normalized:
                    option_enum = ImplementationOption.BEST_IN_CLASS
                else:
                    continue
            
            options[option_enum] = ImplementationDetails.from_dict(option_enum, opt_data)
        
        return cls(
            id=data['id'],
            name=data['name'],
            domain=data['domain'],
            phase=Phase[f"PHASE_{data['phase'].split()[-1]}"],
            description=data['description'],
            key_features=data['key_features'],
            options=options,
            tech_gaps=data.get('tech_gaps', []),
            oss_recommendations=data.get('oss_recommendations', []),
            scaling_notes=data.get('scaling_notes', '')
        )

# ============================================================================
# CONFIGURATION LOADER
# ============================================================================

class ConfigLoader:
    """Load and manage configuration from JSON"""
    
    def __init__(self, config_path: str = "estimation_config.json"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
    
    def _load_config(self) -> dict:
        """Load JSON configuration"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        
        with open(self.config_path, 'r') as f:
            return json.load(f)
    
    def get_roles(self) -> Dict[str, Role]:
        """Load roles from config"""
        roles_data = self.config.get('roles', {})
        return {name: Role.from_dict(name, data) for name, data in roles_data.items()}
    
    def get_pricing_rules(self) -> PricingRules:
        """Load pricing rules from config"""
        return PricingRules.from_dict(self.config.get('pricing_rules', {}))
    
    def get_scaling_defaults(self) -> ScalingFactors:
        """Load default scaling factors"""
        return ScalingFactors.from_dict(self.config.get('scaling_defaults', {}))
    
    def get_capabilities(self) -> List[Capability]:
        """Load all capabilities from config"""
        caps_data = self.config.get('capabilities', [])
        return [Capability.from_dict(cap_data) for cap_data in caps_data]
    
    def save_config(self, config: dict):
        """Save updated configuration"""
        with open(self.config_path, 'w') as f:
            json.dump(config, f, indent=2)
    
    def add_capability(self, capability_dict: dict):
        """Add new capability to config"""
        self.config['capabilities'].append(capability_dict)
        self.save_config(self.config)
    
    def update_capability(self, cap_id: int, updates: dict):
        """Update existing capability"""
        for i, cap in enumerate(self.config['capabilities']):
            if cap['id'] == cap_id:
                self.config['capabilities'][i].update(updates)
                self.save_config(self.config)
                return True
        return False
    
    def move_capability_to_phase(self, cap_id: int, new_phase: str):
        """Move capability to different phase"""
        return self.update_capability(cap_id, {'phase': new_phase})
    
    def delete_capability(self, cap_id: int):
        """Remove capability from config"""
        self.config['capabilities'] = [
            cap for cap in self.config['capabilities'] if cap['id'] != cap_id
        ]
        self.save_config(self.config)

# ============================================================================
# CALCULATION ENGINE
# ============================================================================

class CostCalculator:
    """Centralized cost calculation engine"""
    
    def __init__(self, roles: Dict[str, Role], pricing: PricingRules, scaling: ScalingFactors):
        self.roles = roles
        self.pricing = pricing
        self.scaling = scaling
    
    def calculate_capability_cost(
        self,
        capability: Capability,
        option: ImplementationOption,
        year: int = 1
    ) -> Dict[str, float]:
        """Calculate all costs for a capability"""
        impl = capability.get_option(option)
        
        # Base delivery
        base_effort = impl.calculate_effort(self.scaling, year)
        base_cost = impl.total_effort_cost_gbp(self.roles)
        
        # Overheads (complexity-based)
        complexity_mult = self.pricing.complexity_multipliers[impl.complexity.value]
        overhead_days = int(5 * complexity_mult)
        overhead_cost = overhead_days * self.blended_rate
        
        return {
            'delivery_cost': base_cost + overhead_cost,
            'effort_days': base_effort + overhead_days,
            'annual_license': impl.annual_license_gbp,
            'annual_infrastructure': impl.calculate_infra(self.scaling, year) * 12
        }
    
    def calculate_llm_costs(self, year: int = 1) -> Dict[str, float]:
        """Calculate LLM API costs"""
        requests = self.scaling.get('requests_per_month', year)
        prompt_tokens = self.scaling.get('avg_prompt_tokens', year)
        completion_tokens = self.scaling.get('avg_completion_tokens', year)
        
        input_millions = (requests * prompt_tokens) / 1_000_000
        output_millions = (requests * completion_tokens) / 1_000_000
        
        monthly_cost = (
            input_millions * self.pricing.llm_input_default +
            output_millions * self.pricing.llm_output_default
        )
        
        return {
            'monthly_cost': monthly_cost,
            'annual_cost': monthly_cost * 12
        }
    
    @property
    def blended_rate(self) -> float:
        """Calculate blended day rate"""
        if not self.roles:
            return 800
        return sum(r.day_rate_gbp for r in self.roles.values()) / len(self.roles)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_blended_day_rate(roles: Dict[str, Role]) -> float:
    """
    Calculate blended day rate across all roles.
    
    Args:
        roles: Dictionary of Role objects
    
    Returns:
        Blended day rate in GBP
    """
    if not roles:
        return 800  # Fallback default
    return sum(role.day_rate_gbp for role in roles.values()) / len(roles)

# ============================================================================
# FACTORY FUNCTIONS
# ============================================================================

def load_configuration(config_path: str = "estimation_config.json") -> tuple:
    """
    Load complete codnfiguration from JSON.
    
    Args:
        config_path: Path to JSON configuration file
    
    Returns:
        Tuple of (roles, pricing, scaling, capabilities, loader)
    """
    loader = ConfigLoader(config_path)
    
    roles = loader.get_roles()
    pricing = loader.get_pricing_rules()
    scaling = loader.get_scaling_defaults()
    capabilities = loader.get_capabilities()
    
    return roles, pricing, scaling, capabilities, loader

def create_calculator(
    roles: Dict[str, Role] = None,
    pricing: PricingRules = None,
    scaling: ScalingFactors = None
) -> CostCalculator:
    """
    Create calculator with optional overrides.
    
    Args:
        roles: Dictionary of Role objects (optional)
        pricing: PricingRules object (optional)
        scaling: ScalingFactors object (optional)
    
    Returns:
        CostCalculator instance
    """
    if roles is None or pricing is None or scaling is None:
        roles, pricing, scaling, _, _ = load_configuration()
    
    return CostCalculator(roles, pricing, scaling)

# ============================================================================
# LAZY LOADING
# ============================================================================

_config_loader = None

def get_config_loader() -> ConfigLoader:
    """Singleton config loader"""
    global _config_loader
    if _config_loader is None:
        _config_loader = ConfigLoader()
    return _config_loader

def get_all_capabilities() -> List[Capability]:
    """Load capabilities from JSON"""
    return get_config_loader().get_capabilities()

def get_default_roles() -> Dict[str, Role]:
    """Load roles from JSON"""
    return get_config_loader().get_roles()

def get_default_pricing() -> PricingRules:
    """Load pricing from JSON"""
    return get_config_loader().get_pricing_rules()

def get_default_scaling() -> ScalingFactors:
    """Load scaling defaults from JSON"""
    return get_config_loader().get_scaling_defaults()

# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    # Enums
    'Complexity',
    'Phase',
    'ImplementationOption',
    
    # Data Models
    'Role',
    'ScalingFactors',
    'PricingRules',
    'ImplementationDetails',
    'Capability',
    
    # Loader
    'ConfigLoader',
    
    # Calculator
    'CostCalculator',
    
    # Functions
    'load_configuration',
    'create_calculator',
    'get_config_loader',
    'get_all_capabilities',
    'get_default_roles',
    'get_default_pricing',
    'get_default_scaling',
    'get_blended_day_rate',  # ✅ Added to exports
]
