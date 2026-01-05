"""
GenAI Foundational Components - Estimation Profile (Refactored v3)
=================================================================
Simplified JSON-driven configuration with enhanced scaling calculations.

Author: GenAI Architecture Team
Version: 3.0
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
# BASE MODELS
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
        return cls(name, data['day_rate'], data.get('description', ''))

@dataclass
class ScalingFactors:
    """Year-indexed parameters (list of 3 values) - Year 1 focus"""
    active_users: List[int]
    requests_per_month: List[int]
    document_corpus_gb: List[int]
    documents_per_day: List[int]
    avg_prompt_tokens: List[int]
    avg_completion_tokens: List[int]
    agent_workflows_per_month: List[int]
    
    def get(self, param: str, year: int) -> int:
        """Get value for year (1-3)"""
        values = getattr(self, param)
        return values[year - 1] if 0 < year <= len(values) else values[0]
    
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
        """
        Calculate scaled effort based on user activity and data volume.
        More impactful scaling than previous version.
        """
        base = self.base_effort_days
        active_users = scaling.get('active_users', year)
        corpus_gb = scaling.get('document_corpus_gb', year)
        
        # User scaling - tiered approach (more realistic impact)
        if active_users < 1000:
            user_factor = 1.0
        elif active_users < 5000:
            user_factor = 1.15
        elif active_users < 10000:
            user_factor = 1.30
        elif active_users < 25000:
            user_factor = 1.50
        else:
            user_factor = 1.75
        
        # Data volume scaling - tiered approach
        if corpus_gb < 100:
            data_factor = 1.0
        elif corpus_gb < 500:
            data_factor = 1.10
        elif corpus_gb < 1000:
            data_factor = 1.20
        elif corpus_gb < 2500:
            data_factor = 1.35
        else:
            data_factor = 1.50
        
        # Combined scaling (multiplicative)
        total_factor = user_factor * data_factor
        
        return int(base * total_factor)
    
    def calculate_infra(self, scaling: ScalingFactors, pricing: 'PricingRules', year: int = 1) -> float:
        """
        Calculate comprehensive infrastructure costs including:
        - Compute (based on requests/month)
        - Storage (based on document corpus)
        - Vector DB (based on document corpus)
        """
        requests = scaling.get('requests_per_month', year)
        corpus_gb = scaling.get('document_corpus_gb', year)
        
        # 1. Base infrastructure cost
        base_infra = self.base_monthly_infra_gbp
        
        # 2. Request-based compute scaling
        # Baseline: 1M requests/month
        # Each additional 1M requests adds 15% to compute costs
        baseline_requests = 1_000_000
        request_factor = 1 + ((requests - baseline_requests) / baseline_requests) * 0.15
        request_factor = max(0.5, min(request_factor, 3.0))  # Cap between 0.5x - 3.0x
        
        compute_cost = base_infra * request_factor
        
        # 3. Storage costs (raw data + metadata)
        # Corpus grows 1.5× due to metadata, chunking artifacts
        storage_gb = corpus_gb * 1.5
        storage_cost = storage_gb * pricing.storage_gb_month
        
        # 4. Vector database costs
        # Estimate: 1GB raw data → ~1.3M vectors (768 dims) → ~4GB vector storage
        vector_storage_gb = corpus_gb * 4
        vector_db_cost = vector_storage_gb * pricing.vector_db_gb_month
        
        # 5. Total monthly infrastructure
        total_monthly = compute_cost + storage_cost + vector_db_cost
        
        return total_monthly
    
    @property
    def annual_infra_gbp(self) -> float:
        """Base annual infrastructure (needs scaling calculation for accuracy)"""
        return self.base_monthly_infra_gbp * 12
    
    def total_effort_cost_gbp(self, roles_dict: Dict[str, Role]) -> float:
        """Calculate total effort cost based on role day rates"""
        return sum(days * roles_dict[role].day_rate_gbp for role, days in self.roles.items() if role in roles_dict)
    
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
        options = {}
        for opt_name, opt_data in data['implementations'].items():
            opt_enum = cls._parse_option_enum(opt_name)
            if opt_enum:
                options[opt_enum] = ImplementationDetails.from_dict(opt_enum, opt_data)
        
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
    
    @staticmethod
    def _parse_option_enum(name: str) -> Optional[ImplementationOption]:
        """Parse implementation option name to enum"""
        name_norm = name.upper().replace('-', '_').replace(' ', '_')
        
        if 'CHEAP' in name_norm:
            return ImplementationOption.CHEAPEST
        elif 'BALANC' in name_norm:
            return ImplementationOption.BALANCED
        elif 'BEST' in name_norm or 'CLASS' in name_norm:
            return ImplementationOption.BEST_IN_CLASS
        
        try:
            return ImplementationOption[name_norm]
        except KeyError:
            return None

# ============================================================================
# CONFIG LOADER
# ============================================================================

class ConfigLoader:
    """Load/manage JSON configuration"""
    
    def __init__(self, config_path: str = "estimation_config.json"):
        self.config_path = Path(config_path)
        self.config = self._load()
    
    def _load(self) -> dict:
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config not found: {self.config_path}")
        with open(self.config_path, 'r') as f:
            return json.load(f)
    
    def get_roles(self) -> Dict[str, Role]:
        return {name: Role.from_dict(name, data) for name, data in self.config.get('roles', {}).items()}
    
    def get_pricing_rules(self) -> PricingRules:
        return PricingRules.from_dict(self.config.get('pricing_rules', {}))
    
    def get_scaling_defaults(self) -> ScalingFactors:
        return ScalingFactors.from_dict(self.config.get('scaling_defaults', {}))
    
    def get_capabilities(self) -> List[Capability]:
        return [Capability.from_dict(cap) for cap in self.config.get('capabilities', [])]
    
    def save(self):
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

# ============================================================================
# ENHANCED CALCULATOR
# ============================================================================

class CostCalculator:
    """Enhanced cost calculation engine with comprehensive scaling"""
    
    def __init__(self, roles: Dict[str, Role], pricing: PricingRules, scaling: ScalingFactors):
        self.roles = roles
        self.pricing = pricing
        self.scaling = scaling
    
    @property
    def blended_rate(self) -> float:
        """Calculate blended day rate across all roles"""
        return sum(r.day_rate_gbp for r in self.roles.values()) / len(self.roles) if self.roles else 800
    
    def calculate_storage_costs(self, year: int = 1) -> Dict[str, float]:
        """
        Calculate storage costs based on document corpus.
        This was previously missing from infrastructure calculations.
        """
        corpus_gb = self.scaling.get('document_corpus_gb', year)
        
        # Raw storage (with 1.5× overhead for metadata, chunking artifacts)
        raw_storage_gb = corpus_gb * 1.5
        raw_storage_monthly = raw_storage_gb * self.pricing.storage_gb_month
        
        # Vector database storage
        # Estimate: 1GB raw → ~1.3M vectors (768 dims, 4 bytes/dim) → ~4GB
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
    
    def calculate_compute_costs(self, year: int = 1) -> Dict[str, float]:
        """
        Calculate compute costs based on request volume and active users.
        """
        requests = self.scaling.get('requests_per_month', year)
        active_users = self.scaling.get('active_users', year)
        
        # Estimate compute requirements
        # Baseline: 1M requests needs 10 vCPUs (avg 100 req/sec)
        baseline_vcpus = 10
        vcpus_needed = (requests / 1_000_000) * baseline_vcpus
        
        # Add overhead for concurrent users (connection pooling, session management)
        # Every 1K users needs 2 vCPUs for session management
        user_vcpus = (active_users / 1000) * 2
        
        total_vcpus = vcpus_needed + user_vcpus
        
        # Compute cost (730 hours per month average)
        hours_per_month = 730
        compute_cost_monthly = total_vcpus * hours_per_month * self.pricing.compute_vcpu_hour
        
        return {
            'vcpus_needed': total_vcpus,
            'compute_monthly': compute_cost_monthly,
            'compute_annual': compute_cost_monthly * 12
        }

# ============================================================================
# FACTORY FUNCTIONS
# ============================================================================

def load_configuration(path: str = "estimation_config.json") -> tuple:
    """Load complete configuration"""
    loader = ConfigLoader(path)
    return (
        loader.get_roles(),
        loader.get_pricing_rules(),
        loader.get_scaling_defaults(),
        loader.get_capabilities(),
        loader
    )

def create_calculator(roles=None, pricing=None, scaling=None) -> CostCalculator:
    """Create calculator"""
    if not all([roles, pricing, scaling]):
        roles, pricing, scaling, _, _ = load_configuration()
    return CostCalculator(roles, pricing, scaling)

def get_blended_day_rate(roles: Dict[str, Role]) -> float:
    """Calculate blended rate"""
    return sum(r.day_rate_gbp for r in roles.values()) / len(roles) if roles else 800

# Singleton loader
_loader = None

def get_config_loader() -> ConfigLoader:
    global _loader
    if _loader is None:
        _loader = ConfigLoader()
    return _loader

def get_all_capabilities() -> List[Capability]:
    return get_config_loader().get_capabilities()

# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
    'Complexity', 'Phase', 'ImplementationOption',
    'Role', 'ScalingFactors', 'PricingRules', 'ImplementationDetails', 'Capability',
    'ConfigLoader', 'CostCalculator',
    'load_configuration', 'create_calculator', 'get_blended_day_rate',
    'get_config_loader', 'get_all_capabilities'
]