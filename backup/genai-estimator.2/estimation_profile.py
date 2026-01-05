"""
GenAI Foundational Components - Estimation Profile Module
=========================================================
This module contains all estimation parameters, rates, and configuration profiles.
Separated from main app for easy maintenance and profile switching.

Author: GenAI Architecture Team
Version: 1.0
Last Updated: 2025
"""

from dataclasses import dataclass, field
from typing import Dict, List, Tuple
from enum import Enum

# ============================================================================
# ENUMS AND CONSTANTS
# ============================================================================

class Complexity(Enum):
    """Complexity levels for capabilities"""
    SIMPLE = "Simple"
    MEDIUM = "Medium"
    COMPLEX = "Complex"

class Phase(Enum):
    """Project phases"""
    PHASE_1 = "Phase 1"
    PHASE_2 = "Phase 2"
    PHASE_3 = "Phase 3"

class ImplementationOption(Enum):
    """Implementation approach options"""
    CHEAPEST = "Cheapest"
    BALANCED = "Balanced"
    BEST_IN_CLASS = "Best-in-Class"

# ============================================================================
# ROLE DEFINITIONS AND RATES
# ============================================================================

@dataclass
class Role:
    """Definition of a project role with associated rates"""
    name: str
    day_rate_gbp: float
    annual_rate_gbp: float
    description: str = ""
    
    def __post_init__(self):
        """Calculate annual rate if not provided (233 working days/year)"""
        if self.annual_rate_gbp == 0:
            self.annual_rate_gbp = self.day_rate_gbp * 233

# Standard role definitions with UK market rates
ROLES = {
    "GenAI Architect": Role("GenAI Architect", 1200, 280000, "Solution design, technology selection, architecture governance"),
    "ML Engineer": Role("ML Engineer", 900, 210000, "Model integration, prompt engineering, RAG pipeline development"),
    "Data Engineer": Role("Data Engineer", 800, 187000, "Data pipelines, ingestion, transformation, data quality"),
    "Platform Engineer": Role("Platform Engineer", 850, 198000, "Infrastructure, Kubernetes, cloud services, scalability"),
    "MLOps Engineer": Role("MLOps Engineer", 900, 210000, "CI/CD, model deployment, monitoring, cost optimization"),
    "Backend Developer": Role("Backend Developer", 700, 164000, "API development, integration, service development"),
    "QA/Test Engineer": Role("QA/Test Engineer", 650, 152000, "Test automation, quality assurance, performance testing"),
    "Technical Product Owner": Role("Technical Product Owner", 950, 222000, "Requirements, prioritization, stakeholder management"),
    "DevOps Engineer": Role("DevOps Engineer", 800, 187000, "CI/CD, infrastructure as code, deployment automation"),
}

# ============================================================================
# SCALING FACTORS (INPUT PARAMETERS)
# ============================================================================

@dataclass
class ScalingFactors:
    """
    Input parameters that scale the solution.
    These drive infrastructure, API costs, and complexity.
    """
    # User and request volumes
    active_users_year1: int = 5000
    active_users_year2: int = 15000
    active_users_year3: int = 35000
    
    requests_per_month_year1: int = 2000000
    requests_per_month_year2: int = 8000000
    requests_per_month_year3: int = 20000000
    
    # Data volumes
    document_corpus_gb_year1: int = 500
    document_corpus_gb_year2: int = 2000
    document_corpus_gb_year3: int = 5000
    
    documents_ingested_per_day_year1: int = 10000
    documents_ingested_per_day_year2: int = 40000
    documents_ingested_per_day_year3: int = 100000
    
    # Technical parameters
    vector_dimensions: int = 1536
    avg_vectors_per_query_year1: int = 10
    avg_vectors_per_query_year2: int = 15
    avg_vectors_per_query_year3: int = 20
    
    complex_query_pct_year1: float = 0.20
    complex_query_pct_year2: float = 0.30
    complex_query_pct_year3: float = 0.40
    
    # Agent and workflow parameters
    agent_workflows_per_month_year1: int = 0
    agent_workflows_per_month_year2: int = 100000
    agent_workflows_per_month_year3: int = 500000
    
    knowledge_graph_nodes_year1: int = 0
    knowledge_graph_nodes_year2: int = 500000
    knowledge_graph_nodes_year3: int = 2000000
    
    model_variants_year1: int = 3
    model_variants_year2: int = 6
    model_variants_year3: int = 10
    
    # Token usage
    avg_prompt_tokens_year1: int = 2000
    avg_prompt_tokens_year2: int = 2500
    avg_prompt_tokens_year3: int = 3000
    
    avg_completion_tokens_year1: int = 500
    avg_completion_tokens_year2: int = 600
    avg_completion_tokens_year3: int = 750
    
    # Performance targets
    uptime_sla_year1: float = 0.995
    uptime_sla_year2: float = 0.999
    uptime_sla_year3: float = 0.9995

# ============================================================================
# PRICING FACTORS (UNIT COSTS)
# ============================================================================

@dataclass
class InfrastructurePricing:
    """Cloud infrastructure unit costs (monthly)"""
    compute_vcpu_hour_gbp: float = 0.08
    gpu_a100_hour_gbp: float = 2.50
    storage_gb_month_gbp: float = 0.02
    vector_db_gb_month_gbp: float = 0.15
    network_gb_egress_gbp: float = 0.08
    managed_service_baseline_gbp: float = 500

@dataclass
class LLMPricing:
    """LLM API costs per 1M tokens (GBP)"""
    gpt4_turbo_input: float = 8.00
    gpt4_turbo_output: float = 24.00
    gpt35_turbo_input: float = 0.40
    gpt35_turbo_output: float = 1.20
    claude3_opus_input: float = 12.00
    claude3_opus_output: float = 60.00
    claude3_sonnet_input: float = 2.40
    claude3_sonnet_output: float = 12.00
    llama3_70b_input: float = 0.60
    llama3_70b_output: float = 0.80
    
    # Default model for calculations (Sonnet - balanced)
    default_input: float = 2.40
    default_output: float = 12.00

@dataclass
class OverheadPricing:
    """Project overhead costs"""
    # One-time setup costs (person-days) - REDUCED
    infrastructure_setup_days: int = 15
    llm_provisioning_days: int = 2
    security_assessment_days: int = 5
    compliance_documentation_days: int = 3
    
    # Per-capability overheads (person-days) - REDUCED
    integration_testing_simple: int = 1
    integration_testing_medium: int = 2
    integration_testing_complex: int = 3
    
    production_acceptance_days: int = 3
    
    platform_integration_simple: int = 1
    platform_integration_medium: int = 3
    platform_integration_complex: int = 5
    
    # Per-phase overheads (person-days) - REDUCED
    performance_testing_phase1: int = 3
    performance_testing_phase2: int = 3
    performance_testing_phase3: int = 4
    
    # Support and maintenance (% of delivery cost)
    support_maintenance_pct: float = 0.20

# ============================================================================
# CAPABILITY DEFINITIONS
# ============================================================================


# Add after the OverheadPricing class definition, before ImplementationDetails

@dataclass
class EffortScalingRules:
    """Rules for calculating effort based on scaling factors"""
    
    # Base effort multipliers per complexity
    base_effort_simple: int = 20
    base_effort_medium: int = 40
    base_effort_complex: int = 80
    
    # Scaling multipliers
    data_volume_multiplier: float = 0.15  # Per 1000 GB
    user_volume_multiplier: float = 0.10  # Per 10K users
    integration_complexity_multiplier: float = 0.20  # Per integration point
    
    def calculate_base_effort(self, complexity: Complexity, scaling: ScalingFactors, year: int = 1) -> int:
        """Calculate base effort days based on complexity and scaling"""
        if complexity == Complexity.SIMPLE:
            base = self.base_effort_simple
        elif complexity == Complexity.MEDIUM:
            base = self.base_effort_medium
        else:
            base = self.base_effort_complex
        
        # Get year-specific volumes
        if year == 1:
            data_gb = scaling.document_corpus_gb_year1
            users = scaling.active_users_year1
        elif year == 2:
            data_gb = scaling.document_corpus_gb_year2
            users = scaling.active_users_year2
        else:
            data_gb = scaling.document_corpus_gb_year3
            users = scaling.active_users_year3
        
        # Apply scaling factors
        data_factor = 1 + (data_gb / 1000) * self.data_volume_multiplier
        user_factor = 1 + (users / 10000) * self.user_volume_multiplier
        
        return int(base * data_factor * user_factor)

@dataclass
class InfraScalingRules:
    """Rules for calculating infrastructure costs based on scaling factors"""
    
    # Base infrastructure costs (monthly)
    base_compute_simple: float = 200
    base_compute_medium: float = 500
    base_compute_complex: float = 1000
    
    # Scaling multipliers
    request_volume_multiplier: float = 0.0001  # Per 1M requests/month
    data_storage_multiplier: float = 0.50  # Per 1000 GB
    
    def calculate_monthly_infra(
        self, 
        complexity: Complexity, 
        scaling: ScalingFactors, 
        year: int = 1,
        has_gpu: bool = False,
        is_managed: bool = False
    ) -> float:
        """Calculate monthly infrastructure cost"""
        if complexity == Complexity.SIMPLE:
            base = self.base_compute_simple
        elif complexity == Complexity.MEDIUM:
            base = self.base_compute_medium
        else:
            base = self.base_compute_complex
        
        # Get year-specific volumes
        if year == 1:
            requests = scaling.requests_per_month_year1
            data_gb = scaling.document_corpus_gb_year1
        elif year == 2:
            requests = scaling.requests_per_month_year2
            data_gb = scaling.document_corpus_gb_year2
        else:
            requests = scaling.requests_per_month_year3
            data_gb = scaling.document_corpus_gb_year3
        
        # Apply scaling
        request_factor = 1 + (requests / 1_000_000) * self.request_volume_multiplier
        storage_factor = 1 + (data_gb / 1000) * self.data_storage_multiplier
        
        monthly_cost = base * request_factor * storage_factor
        
        # GPU premium
        if has_gpu:
            monthly_cost *= 2.0
        
        # Managed service premium
        if is_managed:
            monthly_cost *= 1.5
        
        return monthly_cost

@dataclass
class LicenseScalingRules:
    """Rules for calculating license costs based on scaling factors"""
    
    # Base license costs (annual) per user tier
    base_license_per_1k_users: float = 1000
    
    # Managed service base costs
    managed_service_base: float = 5000
    
    def calculate_annual_license(
        self,
        scaling: ScalingFactors,
        year: int = 1,
        requires_license: bool = True,
        is_managed: bool = False,
        license_type: str = "user_based"  # or "flat_rate"
    ) -> float:
        """Calculate annual license cost"""
        if not requires_license:
            return 0
        
        if license_type == "flat_rate":
            return self.managed_service_base if is_managed else 0
        
        # User-based licensing
        if year == 1:
            users = scaling.active_users_year1
        elif year == 2:
            users = scaling.active_users_year2
        else:
            users = scaling.active_users_year3
        
        license_cost = (users / 1000) * self.base_license_per_1k_users
        
        if is_managed:
            license_cost += self.managed_service_base
        
        return license_cost

@dataclass
class ImplementationDetails:
    """Details for one implementation option of a capability"""
    option: ImplementationOption
    tools: str
    deployment: str
    effort_days: int
    roles: Dict[str, int]  # Role name -> days
    annual_license_gbp: float
    monthly_infra_gbp: float
    pros: List[str]
    cons: List[str]
    complexity: Complexity = Complexity.MEDIUM
    
    # New platform-specific factors
    chunking_strategy: str = "Standard"  # For document ingestion
    embedding_model: str = "Standard"  # For embedding service
    
    def annual_infra_gbp(self) -> float:
        """Calculate annual infrastructure cost"""
        return self.monthly_infra_gbp * 12
    
    def total_effort_cost_gbp(self) -> float:
        """Calculate total effort cost based on roles"""
        total = 0
        for role_name, days in self.roles.items():
            if role_name in ROLES:
                total += days * ROLES[role_name].day_rate_gbp
        return total

@dataclass
class Capability:
    """
    Definition of a GenAI foundational capability.
    Each capability has 3 implementation options and belongs to a phase.
    """
    id: int
    name: str
    domain: str
    phase: Phase
    description: str
    key_features: List[str]
    
    # Three implementation options
    option_a: ImplementationDetails
    option_b: ImplementationDetails
    option_c: ImplementationDetails
    
    # Technology gaps and recommendations
    approved_tech: List[str] = field(default_factory=list)
    tech_gaps: List[str] = field(default_factory=list)
    oss_recommendations: List[str] = field(default_factory=list)
    
    # Scaling impact notes
    scaling_notes: str = ""
    
    def get_option(self, option: ImplementationOption) -> ImplementationDetails:
        """Get implementation details for specified option"""
        if option == ImplementationOption.CHEAPEST:
            return self.option_a
        elif option == ImplementationOption.BALANCED:
            return self.option_b
        else:
            return self.option_c

# ============================================================================
# CAPABILITY CATALOG
# ============================================================================

def get_all_capabilities() -> List[Capability]:
    """
    Returns the complete catalog of 17 foundational capabilities.
    This is the master definition used throughout the application.
    """
    
    capabilities = []
    
    # ========================================================================
    # CAPABILITY #1: RAG Pipeline Orchestration
    # ========================================================================
    capabilities.append(Capability(
        id=1,
        name="RAG Pipeline Orchestration",
        domain="Orchestration",
        phase=Phase.PHASE_1,
        description="End-to-end orchestration layer managing retrieval workflows, ranking strategies, prompt assembly, and generation with intelligent fallbacks.",
        key_features=[
            "Multi-stage retrieval pipeline (query → retrieve → rerank → generate)",
            "Hybrid search orchestration (vector + BM25 fusion)",
            "Dynamic prompt assembly with context optimization",
            "Model fallback chains and error recovery",
            "Request/response validation and transformation"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="LangChain + custom Python orchestration",
            deployment="Self-managed on Kubernetes",
            effort_days=85,
            roles={"ML Engineer": 55, "Backend Developer": 20, "Platform Engineer": 10},
            annual_license_gbp=0,
            monthly_infra_gbp=400,
            pros=["No licensing", "Full control", "Community support"],
            cons=["Higher maintenance", "Limited enterprise features", "DIY observability"],
            complexity=Complexity.MEDIUM
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Cloud Composer (Airflow managed) + Vertex AI",
            deployment="Fully managed GCP services",
            effort_days=70,
            roles={"ML Engineer": 40, "Platform Engineer": 20, "Backend Developer": 10},
            annual_license_gbp=25000,
            monthly_infra_gbp=1100,
            pros=["Native GCP integration", "Enterprise support", "Approved stack"],
            cons=["Higher cost", "Requires approval for prompt orchestration layer"],
            complexity=Complexity.MEDIUM
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Databricks GenAI or Azure AI Foundry",
            deployment="Fully managed with enterprise SLAs",
            effort_days=80,
            roles={"ML Engineer": 50, "Platform Engineer": 30},
            annual_license_gbp=60000,
            monthly_infra_gbp=2000,
            pros=["Enterprise support", "Auto-scaling", "Integrated governance"],
            cons=["Highest cost", "Potential vendor lock-in"],
            complexity=Complexity.MEDIUM
        ),
        approved_tech=["Cloud Composer", "Vertex AI", "Cloud Functions"],
        tech_gaps=["Prompt orchestration framework"],
        oss_recommendations=["LangChain", "LangGraph"],
        scaling_notes="Compute scales linearly with request volume. Complexity increases cost 30% for multi-hop queries."
    ))
    
    # ========================================================================
    # CAPABILITY #2: Document Ingestion & Chunking
    # ========================================================================
    capabilities.append(Capability(
        id=2,
        name="Document Ingestion & Chunking",
        domain="Data Layer",
        phase=Phase.PHASE_1,
        description="Automated pipeline for ingesting multi-format documents, extracting text/metadata, normalizing content, and applying intelligent chunking strategies.",
        key_features=[
            "Multi-format parsing (PDF, DOCX, HTML, JSON, OCR)",
            "Semantic chunking with overlap and boundary detection",
            "Metadata enrichment (source, timestamp, permissions)",
            "Data quality validation and cleansing",
            "Incremental update handling"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Cloud Storage + Cloud Dataflow + Custom Python parsers",
            deployment="Self-managed on GCP",
            effort_days=65,
            roles={"Data Engineer": 35, "ML Engineer": 20, "Platform Engineer": 10},
            annual_license_gbp=15000,
            monthly_infra_gbp=600,
            pros=["No OSS dependencies", "GCP native"],
            cons=["Poor format support", "High maintenance", "Limited OCR"],
            complexity=Complexity.MEDIUM,
            chunking_strategy="Fixed-length"
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Cloud Storage + Cloud Dataflow + Cloud Dataproc + Unstructured.io",
            deployment="Managed GCP + OSS parsing",
            effort_days=50,
            roles={"Data Engineer": 25, "ML Engineer": 15, "Platform Engineer": 10},
            annual_license_gbp=18000,
            monthly_infra_gbp=750,
            pros=["Best parsing quality", "Handles complex formats", "Scalable"],
            cons=["OSS approval required"],
            complexity=Complexity.MEDIUM,
            chunking_strategy="Semantic"
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Azure Document Intelligence + Databricks Delta Live Tables",
            deployment="Fully managed with auto-scaling",
            effort_days=60,
            roles={"Data Engineer": 30, "Platform Engineer": 30},
            annual_license_gbp=35000,
            monthly_infra_gbp=1800,
            pros=["Advanced OCR", "Auto-chunking", "Lineage tracking"],
            cons=["Highest cost", "Cloud-specific"],
            complexity=Complexity.MEDIUM,
            chunking_strategy="Adaptive"
        ),
        approved_tech=["Cloud Storage", "Cloud Dataflow", "Cloud Dataproc", "Secret Manager"],
        tech_gaps=["Document parsing library", "Content cleansing"],
        oss_recommendations=["Unstructured.io", "Apache Tika", "spaCy"],
        scaling_notes="Processing cost: £0.002 per document. Storage: 1.5× raw document size. OCR adds £0.015 per page."
    ))
    
    # ========================================================================
    # CAPABILITY #3: Vector Database + Index
    # ========================================================================
    capabilities.append(Capability(
        id=3,
        name="Vector Database + Index",
        domain="Retrieval & Indexing",
        phase=Phase.PHASE_1,
        description="High-performance vector database with ANN indexing for semantic search. Supports hybrid search, filtered queries, and multi-tenancy.",
        key_features=[
            "ANN search with sub-100ms p95 latency",
            "Hybrid search (vector + BM25 fusion)",
            "Metadata filtering and multi-tenancy",
            "Real-time indexing and updates",
            "Backup, replication, disaster recovery"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Qdrant or Milvus on Kubernetes",
            deployment="Self-managed cluster (3-5 nodes)",
            effort_days=50,
            roles={"ML Engineer": 20, "Platform Engineer": 25, "Data Engineer": 5},
            annual_license_gbp=0,
            monthly_infra_gbp=600,
            pros=["No licensing", "Full control", "Good performance"],
            cons=["Ops overhead", "Manual scaling", "DIY HA"],
            complexity=Complexity.MEDIUM
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="BigQuery Vector Search + Cloud Dataproc",
            deployment="Fully managed BigQuery",
            effort_days=40,
            roles={"ML Engineer": 15, "Data Engineer": 15, "Platform Engineer": 10},
            annual_license_gbp=20000,
            monthly_infra_gbp=1200,
            pros=["Native GCP", "Unified data platform", "SQL interface", "Approved"],
            cons=["Newer feature", "Hybrid search requires custom code"],
            complexity=Complexity.MEDIUM
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Azure AI Search or AWS OpenSearch with vector engine",
            deployment="Fully managed with enterprise SLA",
            effort_days=50,
            roles={"ML Engineer": 20, "Platform Engineer": 30},
            annual_license_gbp=45000,
            monthly_infra_gbp=3500,
            pros=["Native cloud integration", "Advanced security", "Compliance"],
            cons=["Highest cost", "Vendor lock-in"],
            complexity=Complexity.MEDIUM
        ),
        approved_tech=["BigQuery", "Cloud Dataproc"],
        tech_gaps=["Hybrid search (BM25)"],
        oss_recommendations=["Custom BM25 implementation"],
        scaling_notes="Storage: Vectors × dimensions × 4 bytes × 1.3 (index overhead). Year 1: 500GB corpus → ~650M vectors → 4TB vector storage."
    ))
    
    # ========================================================================
    # CAPABILITY #4: Embedding Service
    # ========================================================================
    capabilities.append(Capability(
        id=4,
        name="Embedding Service",
        domain="Retrieval & Indexing",
        phase=Phase.PHASE_1,
        description="Scalable service for generating vector embeddings from text, code, and images with automatic batching and caching.",
        key_features=[
            "Multi-modal embeddings (text, code, image)",
            "Batch processing with dynamic sizing",
            "Model versioning and A/B testing",
            "Embedding cache for deduplication",
            "GPU acceleration and auto-scaling"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Sentence-Transformers on GPU instances",
            deployment="Kubernetes with GPU node pools",
            effort_days=40,
            roles={"ML Engineer": 25, "MLOps Engineer": 15},
            annual_license_gbp=0,
            monthly_infra_gbp=1000,
            pros=["No API costs", "Data privacy", "Customizable"],
            cons=["GPU management", "Model updates", "Scaling complexity"],
            complexity=Complexity.MEDIUM,
            embedding_model="Simple (Word2Vec/GloVe)"
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Vertex AI Text Embeddings API",
            deployment="Fully managed Vertex AI",
            effort_days=20,
            roles={"ML Engineer": 12, "Platform Engineer": 8},
            annual_license_gbp=12000,
            monthly_infra_gbp=400,
            pros=["Fully managed", "Approved", "Multilingual", "Auto-scaling"],
            cons=["API costs scale with volume"],
            complexity=Complexity.SIMPLE,
            embedding_model="Medium (BERT/Sentence-BERT)"
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Azure OpenAI or AWS Bedrock (Titan Embeddings)",
            deployment="Fully managed with enterprise SLA",
            effort_days=30,
            roles={"ML Engineer": 20, "Platform Engineer": 10},
            annual_license_gbp=25000,
            monthly_infra_gbp=500,
            pros=["Zero ops", "Enterprise support", "Compliance"],
            cons=["Highest total cost", "Vendor dependency"],
            complexity=Complexity.SIMPLE,
            embedding_model="Complex (Custom/Fine-tuned)"
        ),
        approved_tech=["Vertex AI", "TensorFlow"],
        tech_gaps=[],
        oss_recommendations=[],
        scaling_notes="Year 1: 10K docs/day × 2K tokens = 600M tokens/month. GPU: 1× A100 processes ~50K embeddings/hour."
    ))
    
    # ========================================================================
    # CAPABILITY #5: Reranker
    # ========================================================================
    capabilities.append(Capability(
        id=5,
        name="Reranker",
        domain="Retrieval & Indexing",
        phase=Phase.PHASE_2,
        description="Advanced reranking service using cross-encoders or LLM-based scoring to improve relevance beyond vector similarity.",
        key_features=[
            "Cross-encoder reranking models",
            "LLM-as-judge scoring option",
            "Configurable rerank depth (top-k)",
            "Score fusion strategies",
            "A/B testing framework"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Sentence-Transformers cross-encoder on CPU",
            deployment="Self-hosted service",
            effort_days=30,
            roles={"ML Engineer": 20, "Backend Developer": 10},
            annual_license_gbp=0,
            monthly_infra_gbp=200,
            pros=["No licensing", "Good quality", "Fast inference"],
            cons=["Limited to text", "Manual model updates"],
            complexity=Complexity.MEDIUM
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Vertex AI Ranking API",
            deployment="Fully managed",
            effort_days=25,
            roles={"ML Engineer": 15, "Backend Developer": 10},
            annual_license_gbp=10000,
            monthly_infra_gbp=300,
            pros=["Fully managed", "Approved", "High quality"],
            cons=["API costs", "Regional availability"],
            complexity=Complexity.MEDIUM
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="GPT-4 Turbo for reranking + cross-encoder fallback",
            deployment="Orchestrated hybrid approach",
            effort_days=80,
            roles={"ML Engineer": 50, "MLOps Engineer": 30},
            annual_license_gbp=0,
            monthly_infra_gbp=800,
            pros=["Best relevance", "Explainable", "Adaptive"],
            cons=["Highest cost", "Latency overhead"],
            complexity=Complexity.COMPLEX
        ),
        approved_tech=["Vertex AI"],
        tech_gaps=["Search ranking optimization"],
        oss_recommendations=["Sentence-Transformers cross-encoder"],
        scaling_notes="Reranking applied to 30% of complex queries. Adds 200-500ms latency. Cost scales with query volume."
    ))
    
    # ========================================================================
    # CAPABILITY #6: Model Selection Gateway
    # ========================================================================
    capabilities.append(Capability(
        id=6,
        name="Model Selection Gateway",
        domain="Serving & Governance",
        phase=Phase.PHASE_1,
        description="Unified API gateway providing single endpoint for multiple LLM providers with intelligent routing and quota management.",
        key_features=[
            "Multi-provider routing and failover",
            "Policy-based model selection (cost, latency, capability)",
            "Rate limiting and quota management",
            "API key rotation and security",
            "Usage analytics and cost allocation"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="LiteLLM + Kong Gateway",
            deployment="Self-managed on Kubernetes",
            effort_days=45,
            roles={"ML Engineer": 20, "Backend Developer": 15, "DevOps Engineer": 10},
            annual_license_gbp=0,
            monthly_infra_gbp=300,
            pros=["No licensing", "Flexible routing", "Community support"],
            cons=["Manual provider integration", "DIY monitoring"],
            complexity=Complexity.MEDIUM
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Cloud API Gateway + Cloud Functions + Vertex AI",
            deployment="Fully managed GCP",
            effort_days=35,
            roles={"ML Engineer": 15, "Backend Developer": 12, "Platform Engineer": 8},
            annual_license_gbp=12000,
            monthly_infra_gbp=600,
            pros=["Fully approved stack", "Native GCP integration"],
            cons=["Custom routing logic required"],
            complexity=Complexity.MEDIUM
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Azure API Management + AI Gateway",
            deployment="Fully managed with enterprise SLA",
            effort_days=40,
            roles={"ML Engineer": 20, "Platform Engineer": 20},
            annual_license_gbp=40000,
            monthly_infra_gbp=2000,
            pros=["Enterprise security", "Compliance", "Native cloud integration"],
            cons=["Highest cost", "Cloud-specific"],
            complexity=Complexity.MEDIUM
        ),
        approved_tech=["Cloud Functions", "Vertex AI", "Cloud IAM"],
        tech_gaps=[],
        oss_recommendations=[],
        scaling_notes="Gateway overhead: ~5ms per request. Intelligent routing can reduce LLM costs by 30-40%."
    ))
    
    # ========================================================================
    # CAPABILITY #7: Prompt Library
    # ========================================================================
    capabilities.append(Capability(
        id=7,
        name="Prompt Library",
        domain="Orchestration",
        phase=Phase.PHASE_1,
        description="Centralized repository for prompt templates with versioning, variable substitution, and optimization tools.",
        key_features=[
            "Template versioning and rollback",
            "Variable injection and validation",
            "Few-shot example management",
            "Prompt chaining and composition",
            "A/B testing and analytics"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Cloud Storage + Firestore + Jinja2",
            deployment="GCP-native",
            effort_days=40,
            roles={"ML Engineer": 25, "Backend Developer": 15},
            annual_license_gbp=8000,
            monthly_infra_gbp=250,
            pros=["Approved infrastructure", "Simple"],
            cons=["Custom UI needed", "Limited features"],
            complexity=Complexity.SIMPLE
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Cloud Storage + Firestore + LangChain PromptTemplate",
            deployment="GCP + OSS framework",
            effort_days=30,
            roles={"ML Engineer": 20, "Backend Developer": 10},
            annual_license_gbp=8000,
            monthly_infra_gbp=300,
            pros=["Rich prompt features", "Community support"],
            cons=["OSS approval required"],
            complexity=Complexity.SIMPLE
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Vertex AI Generative AI Studio",
            deployment="Fully managed",
            effort_days=40,
            roles={"ML Engineer": 25, "Platform Engineer": 15},
            annual_license_gbp=20000,
            monthly_infra_gbp=400,
            pros=["Fully managed", "Native", "Approved"],
            cons=["Limited features vs. specialized tools"],
            complexity=Complexity.SIMPLE
        ),
        approved_tech=[],
        tech_gaps=["Prompt templating", "Prompt orchestration"],
        oss_recommendations=["Jinja2", "LangChain"],
        scaling_notes="Library grows to 200-500 templates by Year 2. Optimized prompts reduce token usage by 20-30%."
    ))
    
    # ========================================================================
    # CAPABILITY #8: Agent Framework
    # ========================================================================
    capabilities.append(Capability(
        id=8,
        name="Agent Framework",
        domain="Orchestration",
        phase=Phase.PHASE_2,
        description="Framework for building autonomous agents with tool use, planning, memory, and safety controls.",
        key_features=[
            "Tool/function calling with validation",
            "Planning and reasoning (ReAct, Chain-of-Thought)",
            "Short and long-term memory",
            "Safety sandboxes and guardrails",
            "Human-in-the-loop workflows"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="LangGraph + custom tools",
            deployment="Self-managed on Kubernetes",
            effort_days=75,
            roles={"ML Engineer": 50, "Backend Developer": 20, "Platform Engineer": 5},
            annual_license_gbp=0,
            monthly_infra_gbp=500,
            pros=["Full control", "Extensible", "No licensing"],
            cons=["Complex development", "Limited pre-built tools"],
            complexity=Complexity.COMPLEX
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Vertex AI + Cloud Workflows + Firestore + LangGraph",
            deployment="GCP + OSS framework",
            effort_days=60,
            roles={"ML Engineer": 35, "Backend Developer": 15, "Platform Engineer": 10},
            annual_license_gbp=18000,
            monthly_infra_gbp=1100,
            pros=["Proven patterns", "Faster development", "State management"],
            cons=["OSS approval required"],
            complexity=Complexity.COMPLEX
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Azure AI Agent Service or AWS Bedrock Agents",
            deployment="Fully managed with enterprise SLA",
            effort_days=80,
            roles={"ML Engineer": 50, "Platform Engineer": 30},
            annual_license_gbp=50000,
            monthly_infra_gbp=2500,
            pros=["Enterprise support", "Compliance", "Integrated security"],
            cons=["Highest cost", "Vendor lock-in"],
            complexity=Complexity.COMPLEX
        ),
        approved_tech=["Vertex AI", "Cloud Functions", "Firestore", "Cloud Workflows"],
        tech_gaps=["Agent framework"],
        oss_recommendations=["LangGraph", "AutoGen"],
        scaling_notes="Agent workflows: 0 (Phase 1) → 100K/month (Phase 2) → 500K/month (Phase 3). Average 5 LLM calls per workflow."
    ))
    
    # ========================================================================
    # CAPABILITY #9: Knowledge Graph
    # ========================================================================
    capabilities.append(Capability(
        id=9,
        name="Knowledge Graph",
        domain="Data Storage, Retrieval and Reasoning",
        phase=Phase.PHASE_2,
        description="Graph database storing entities, relationships, and ontologies for structured knowledge representation and reasoning.",
        key_features=[
            "Entity and relationship extraction",
            "Ontology management and inference",
            "Graph traversal and pattern matching",
            "Integration with vector search",
            "Graph algorithms (PageRank, community detection)"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Neo4j Community Edition on Kubernetes",
            deployment="Self-managed cluster",
            effort_days=60,
            roles={"ML Engineer": 20, "Data Engineer": 30, "Platform Engineer": 10},
            annual_license_gbp=0,
            monthly_infra_gbp=600,
            pros=["No licensing", "Powerful query language", "Mature ecosystem"],
            cons=["Manual scaling", "Limited enterprise features", "Not approved"],
            complexity=Complexity.COMPLEX
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Neo4j on GKE + Cloud Storage",
            deployment="Managed Neo4j on GCP",
            effort_days=50,
            roles={"ML Engineer": 20, "Data Engineer": 20, "Platform Engineer": 10},
            annual_license_gbp=20000,
            monthly_infra_gbp=1400,
            pros=["Mature graph DB", "Rich query language", "Good performance"],
            cons=["Requires approval", "Self-managed"],
            complexity=Complexity.COMPLEX
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Azure Cosmos DB (Gremlin API) or TigerGraph Cloud",
            deployment="Fully managed with enterprise SLA",
            effort_days=100,
            roles={"ML Engineer": 40, "Data Engineer": 40, "Platform Engineer": 20},
            annual_license_gbp=60000,
            monthly_infra_gbp=4000,
            pros=["Multi-model support", "Global distribution", "Advanced analytics"],
            cons=["Highest cost", "Complex pricing"],
            complexity=Complexity.COMPLEX
        ),
        approved_tech=[],
        tech_gaps=["Knowledge graph integration"],
        oss_recommendations=["Neo4j", "Apache AGE"],
        scaling_notes="Year 2: 500K nodes, 2M edges. Year 3: 2M nodes, 10M edges. Storage: ~100 bytes per node/edge."
    ))
    
    # ========================================================================
    # CAPABILITY #10: Control, Observability & Monitoring
    # ========================================================================
    capabilities.append(Capability(
        id=10,
        name="Control, Observability & Monitoring",
        domain="Governance",
        phase=Phase.PHASE_2,
        description="Comprehensive observability platform covering metrics, logs, traces, and cost tracking with quality evaluation.",
        key_features=[
            "Distributed tracing (request → retrieval → generation)",
            "Quality metrics (relevance, hallucination, toxicity)",
            "Cost tracking and attribution",
            "Performance monitoring (latency, throughput)",
            "Alerting and incident management"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Prometheus + Grafana + Jaeger + custom evaluators",
            deployment="Self-managed on Kubernetes",
            effort_days=50,
            roles={"MLOps Engineer": 25, "DevOps Engineer": 20, "ML Engineer": 5},
            annual_license_gbp=0,
            monthly_infra_gbp=400,
            pros=["No licensing", "Full control", "Extensible"],
            cons=["Complex setup", "Manual integration", "DIY LLM evaluation"],
            complexity=Complexity.MEDIUM
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Grafana + Prometheus + Cloud Monitoring + Cloud Logging",
            deployment="Managed + self-hosted Grafana",
            effort_days=40,
            roles={"MLOps Engineer": 20, "DevOps Engineer": 15, "ML Engineer": 5},
            annual_license_gbp=15000,
            monthly_infra_gbp=1000,
            pros=["Mostly approved", "Comprehensive", "Good integration"],
            cons=["Gaps require custom development or OSS approval"],
            complexity=Complexity.MEDIUM
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Azure Monitor + Application Insights or Databricks Lakehouse Monitoring",
            deployment="Fully managed with native integration",
            effort_days=50,
            roles={"MLOps Engineer": 30, "Platform Engineer": 20},
            annual_license_gbp=50000,
            monthly_infra_gbp=2500,
            pros=["Native cloud integration", "Compliance", "Advanced analytics"],
            cons=["Highest cost", "Platform-specific"],
            complexity=Complexity.MEDIUM
        ),
        approved_tech=["Grafana/Prometheus", "Secret Manager", "Cloud Storage"],
        tech_gaps=["LLM evaluation framework", "Model monitoring", "FinOps tooling"],
        oss_recommendations=["RAGAS", "DeepEval", "Evidently AI"],
        scaling_notes="Telemetry volume scales with request count. Evaluation: 5-10% of requests. 30-day retention for traces."
    ))
    
    # ========================================================================
    # CAPABILITY #11: Prompt/Response Caching
    # ========================================================================
    capabilities.append(Capability(
        id=11,
        name="Prompt/Response Caching",
        domain="Orchestration",
        phase=Phase.PHASE_2,
        description="Multi-tier caching system using exact match and semantic similarity to reduce LLM calls.",
        key_features=[
            "Exact match caching (prompt hash)",
            "Semantic similarity caching (embedding-based)",
            "TTL and invalidation policies",
            "Cache hit rate monitoring",
            "Performance analytics"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Redis + custom semantic matching",
            deployment="Self-managed Redis cluster",
            effort_days=30,
            roles={"ML Engineer": 18, "Backend Developer": 12},
            annual_license_gbp=0,
            monthly_infra_gbp=200,
            pros=["Simple", "Fast", "No licensing"],
            cons=["Manual semantic matching", "Limited analytics"],
            complexity=Complexity.SIMPLE
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Memorystore for Redis + BigQuery Vector Search",
            deployment="Fully managed",
            effort_days=30,
            roles={"ML Engineer": 18, "Backend Developer": 12},
            annual_license_gbp=10000,
            monthly_infra_gbp=600,
            pros=["Approved", "High performance", "Managed", "Full semantic + exact caching"],
            cons=["Higher complexity", "Dual systems"],
            complexity=Complexity.MEDIUM
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="GPTCache or Azure AI Cache",
            deployment="Fully managed with native LLM integration",
            effort_days=30,
            roles={"ML Engineer": 20, "Backend Developer": 10},
            annual_license_gbp=25000,
            monthly_infra_gbp=1500,
            pros=["Optimized for GenAI", "Advanced similarity", "Best hit rates"],
            cons=["Highest cost", "Vendor dependency", "Not approved"],
            complexity=Complexity.MEDIUM
        ),
        approved_tech=["Google Memory Store"],
        tech_gaps=["Semantic similarity caching", "Cache management"],
        oss_recommendations=["Custom cache logic"],
        scaling_notes="Cache storage: 5-10% of total request volume. Reduces latency and API load."
    ))
    
    # ========================================================================
    # CAPABILITY #12: Enhanced Agent Orchestration
    # ========================================================================
    capabilities.append(Capability(
        id=12,
        name="Enhanced Agent Orchestration",
        domain="Orchestration",
        phase=Phase.PHASE_3,
        description="Advanced multi-agent coordination with autonomous decision-making, self-correction loops, and collaborative workflows.",
        key_features=[
            "Multi-agent coordination and communication",
            "Autonomous task delegation",
            "Self-correction and reflection loops",
            "Consensus mechanisms",
            "Advanced safety and oversight"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="AutoGen + LangGraph with custom orchestration",
            deployment="Self-managed on Kubernetes",
            effort_days=90,
            roles={"ML Engineer": 60, "Backend Developer": 25, "Platform Engineer": 5},
            annual_license_gbp=0,
            monthly_infra_gbp=750,
            pros=["Full flexibility", "Cutting-edge capabilities", "No licensing"],
            cons=["High complexity", "Experimental features", "Extensive testing needed"],
            complexity=Complexity.COMPLEX
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="CrewAI or Semantic Kernel with managed components",
            deployment="Hybrid (managed + self-hosted)",
            effort_days=60,
            roles={"ML Engineer": 35, "Backend Developer": 15, "MLOps Engineer": 10},
            annual_license_gbp=15000,
            monthly_infra_gbp=1000,
            pros=["Pre-built patterns", "Community support", "Moderate cost"],
            cons=["Evolving ecosystem", "Some limitations"],
            complexity=Complexity.COMPLEX
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Azure AI Multi-Agent Service or custom enterprise build",
            deployment="Managed with enterprise support",
            effort_days=150,
            roles={"ML Engineer": 90, "Backend Developer": 40, "Platform Engineer": 20},
            annual_license_gbp=75000,
            monthly_infra_gbp=3500,
            pros=["Enterprise support", "Compliance", "Integrated governance"],
            cons=["Highest cost", "Emerging technology"],
            complexity=Complexity.COMPLEX
        ),
        approved_tech=[],
        tech_gaps=["Multi-agent framework"],
        oss_recommendations=["AutoGen", "LangGraph", "CrewAI"],
        scaling_notes="Multi-agent workflows: 10-20% of total agent volume. Average 15 LLM calls per workflow. 30% coordination overhead."
    ))
    
    # ========================================================================
    # CAPABILITY #13: Advanced GraphRAG
    # ========================================================================
    capabilities.append(Capability(
        id=13,
        name="Advanced GraphRAG",
        domain="Retrieval & Reasoning",
        phase=Phase.PHASE_3,
        description="Unified retrieval combining semantic search with graph traversal for explainable reasoning with minimal human oversight.",
        key_features=[
            "Unified vector + graph retrieval",
            "Reasoning path extraction and explanation",
            "Multi-hop query execution",
            "Provenance and lineage tracking",
            "Automated graph maintenance"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Existing vector DB + graph DB with custom orchestration",
            deployment="Self-managed integration layer",
            effort_days=70,
            roles={"ML Engineer": 40, "Data Engineer": 25, "Platform Engineer": 5},
            annual_license_gbp=0,
            monthly_infra_gbp=250,
            pros=["Leverages existing systems", "No new licensing"],
            cons=["Complex integration", "Manual optimization"],
            complexity=Complexity.COMPLEX
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Microsoft GraphRAG or LlamaIndex with graph support",
            deployment="Hybrid deployment",
            effort_days=50,
            roles={"ML Engineer": 25, "Data Engineer": 15, "MLOps Engineer": 10},
            annual_license_gbp=10000,
            monthly_infra_gbp=750,
            pros=["Pre-built patterns", "Good documentation", "Active development"],
            cons=["Moderate cost", "Evolving framework"],
            complexity=Complexity.COMPLEX
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Neo4j + Vector Search or custom enterprise solution",
            deployment="Fully integrated platform",
            effort_days=120,
            roles={"ML Engineer": 60, "Data Engineer": 40, "Platform Engineer": 20},
            annual_license_gbp=50000,
            monthly_infra_gbp=3000,
            pros=["Optimized performance", "Enterprise support", "Best explainability"],
            cons=["Highest cost", "Complex deployment"],
            complexity=Complexity.COMPLEX
        ),
        approved_tech=[],
        tech_gaps=["GraphRAG framework"],
        oss_recommendations=["Microsoft GraphRAG", "LlamaIndex"],
        scaling_notes="GraphRAG applied to 40% of complex queries (Year 3). Average 3× more expensive than pure vector search."
    ))
    
    # ========================================================================
    # CAPABILITY #14: Continuous Learning & Optimization
    # ========================================================================
    capabilities.append(Capability(
        id=14,
        name="Continuous Learning & Optimization",
        domain="Governance",
        phase=Phase.PHASE_3,
        description="Automated feedback loops capturing user interactions and performance metrics to continuously improve system behavior.",
        key_features=[
            "Automated feedback collection",
            "Reinforcement learning from human feedback (RLHF)",
            "Adaptive model routing based on performance",
            "Automated prompt optimization",
            "Continuous evaluation and benchmarking"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Custom Python pipeline + MLflow for tracking",
            deployment="Self-managed on existing infrastructure",
            effort_days=60,
            roles={"ML Engineer": 40, "Data Engineer": 15, "MLOps Engineer": 5},
            annual_license_gbp=0,
            monthly_infra_gbp=300,
            pros=["Full control", "No licensing", "Tailored to needs"],
            cons=["Manual optimization", "Limited automation"],
            complexity=Complexity.COMPLEX
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="Weights & Biases + Evidently AI + custom loops",
            deployment="Hybrid (managed monitoring + self-hosted optimization)",
            effort_days=40,
            roles={"ML Engineer": 22, "Data Engineer": 10, "MLOps Engineer": 8},
            annual_license_gbp=12000,
            monthly_infra_gbp=600,
            pros=["Good tooling", "Faster deployment", "Community support"],
            cons=["Moderate cost", "Some manual intervention"],
            complexity=Complexity.COMPLEX
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Databricks MLflow + AutoML or Azure ML with automated retraining",
            deployment="Fully managed with automated pipelines",
            effort_days=100,
            roles={"ML Engineer": 60, "MLOps Engineer": 40},
            annual_license_gbp=60000,
            monthly_infra_gbp=2500,
            pros=["Full automation", "Enterprise support", "Integrated governance"],
            cons=["Highest cost", "Platform-specific"],
            complexity=Complexity.COMPLEX
        ),
        approved_tech=[],
        tech_gaps=["Feedback loop framework", "Model monitoring"],
        oss_recommendations=["MLflow", "Evidently AI", "Weights & Biases"],
        scaling_notes="Feedback collection: 10% of requests. Model retraining: Monthly → Weekly. Optimization yields 15-25% improvement."
    ))
    
    # ========================================================================
    # CAPABILITY #15: Semantic BI Layer
    # ========================================================================
    capabilities.append(Capability(
        id=15,
        name="Semantic BI Layer",
        domain="Retrieval & Reasoning",
        phase=Phase.PHASE_3,
        description="Natural language interface to business intelligence data, enabling conversational analytics with data governance.",
        key_features=[
            "Natural language to SQL translation",
            "Context-aware query generation",
            "Data visualization recommendations",
            "Access control and data governance",
            "Conversational follow-up queries"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Vanna.ai + custom integration with data warehouse",
            deployment="Self-managed service",
            effort_days=50,
            roles={"ML Engineer": 20, "Data Engineer": 25, "Backend Developer": 5},
            annual_license_gbp=0,
            monthly_infra_gbp=250,
            pros=["No licensing", "Flexible integration", "Good for structured data"],
            cons=["Limited to SQL", "Manual schema management"],
            complexity=Complexity.MEDIUM
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="ThoughtSpot or Tableau with GenAI integration",
            deployment="Managed BI platform with AI layer",
            effort_days=30,
            roles={"ML Engineer": 15, "Data Engineer": 15},
            annual_license_gbp=20000,
            monthly_infra_gbp=750,
            pros=["Pre-built BI features", "Good UX", "Faster deployment"],
            cons=["Moderate cost", "BI platform dependency"],
            complexity=Complexity.MEDIUM
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Microsoft Fabric with Copilot or Databricks AI/BI",
            deployment="Fully managed with native integration",
            effort_days=80,
            roles={"ML Engineer": 40, "Data Engineer": 30, "Platform Engineer": 10},
            annual_license_gbp=70000,
            monthly_infra_gbp=2500,
            pros=["Native cloud integration", "Governance", "Best UX"],
            cons=["Highest cost", "Platform lock-in"],
            complexity=Complexity.MEDIUM
        ),
        approved_tech=[],
        tech_gaps=["NL2SQL framework"],
        oss_recommendations=["Vanna.ai"],
        scaling_notes="BI queries: 5-10% of total request volume. Reduces analyst workload by 40-50%."
    ))
    
    # ========================================================================
    # CAPABILITY #16: Autonomous Multiagent Systems
    # ========================================================================
    capabilities.append(Capability(
        id=16,
        name="Autonomous Multiagent Systems",
        domain="Orchestration",
        phase=Phase.PHASE_3,
        description="Fully autonomous multi-agent systems capable of complex task decomposition and adaptive coordination without human intervention.",
        key_features=[
            "Autonomous task decomposition",
            "Parallel agent execution",
            "Dynamic resource allocation",
            "Conflict resolution mechanisms",
            "Performance-based agent selection"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="AutoGen + custom orchestration",
            deployment="Self-managed experimental platform",
            effort_days=100,
            roles={"ML Engineer": 65, "Backend Developer": 30, "Platform Engineer": 5},
            annual_license_gbp=0,
            monthly_infra_gbp=1000,
            pros=["Cutting-edge capabilities", "Full control", "No licensing"],
            cons=["High risk", "Experimental", "Extensive testing"],
            complexity=Complexity.COMPLEX
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="LangGraph Cloud Multi-Agent or Fixie.ai",
            deployment="Managed with custom extensions",
            effort_days=70,
            roles={"ML Engineer": 40, "Backend Developer": 20, "MLOps Engineer": 10},
            annual_license_gbp=20000,
            monthly_infra_gbp=1250,
            pros=["Faster deployment", "Some support", "Moderate cost"],
            cons=["Evolving technology", "Limited enterprise features"],
            complexity=Complexity.COMPLEX
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Custom-built on enterprise platform (Azure/AWS)",
            deployment="Fully managed with enterprise support",
            effort_days=180,
            roles={"ML Engineer": 100, "Backend Developer": 50, "Platform Engineer": 30},
            annual_license_gbp=80000,
            monthly_infra_gbp=4000,
            pros=["Tailored to needs", "Enterprise support", "Full governance"],
            cons=["Highest cost", "Longest development time"],
            complexity=Complexity.COMPLEX
        ),
        approved_tech=[],
        tech_gaps=["Autonomous multi-agent framework"],
        oss_recommendations=["AutoGen", "LangGraph"],
        scaling_notes="Autonomous workflows: 20% of agent volume (Year 3). Average 25 LLM calls per workflow. Reduces human intervention by 70-80%."
    ))
    
    # ========================================================================
    # CAPABILITY #17: Budget Guardrails + Alerts
    # ========================================================================
    capabilities.append(Capability(
        id=17,
        name="Budget Guardrails + Alerts",
        domain="Governance",
        phase=Phase.PHASE_3,
        description="Real-time cost monitoring and control system with automated budget enforcement and predictive alerting.",
        key_features=[
            "Real-time cost tracking and attribution",
            "Budget quotas and automatic throttling",
            "Predictive cost alerting",
            "Cost optimization recommendations",
            "Chargeback and showback reporting"
        ],
        option_a=ImplementationDetails(
            option=ImplementationOption.CHEAPEST,
            tools="Custom dashboard + cloud cost APIs",
            deployment="Self-managed monitoring",
            effort_days=30,
            roles={"ML Engineer": 15, "Backend Developer": 12, "DevOps Engineer": 3},
            annual_license_gbp=0,
            monthly_infra_gbp=100,
            pros=["No licensing", "Tailored to needs", "Simple"],
            cons=["Manual threshold management", "Limited automation"],
            complexity=Complexity.SIMPLE
        ),
        option_b=ImplementationDetails(
            option=ImplementationOption.BALANCED,
            tools="CloudHealth or Vantage + custom GenAI extensions",
            deployment="Managed cost platform with integrations",
            effort_days=20,
            roles={"ML Engineer": 10, "DevOps Engineer": 10},
            annual_license_gbp=9000,
            monthly_infra_gbp=250,
            pros=["Good cloud integration", "Automated alerts", "Faster deployment"],
            cons=["Moderate cost", "Limited GenAI-specific features"],
            complexity=Complexity.SIMPLE
        ),
        option_c=ImplementationDetails(
            option=ImplementationOption.BEST_IN_CLASS,
            tools="Azure Cost Management + AI extensions or Databricks Cost Control",
            deployment="Fully managed with native integration",
            effort_days=50,
            roles={"ML Engineer": 25, "Platform Engineer": 25},
            annual_license_gbp=35000,
            monthly_infra_gbp=800,
            pros=["Native cloud integration", "Predictive analytics", "Best automation"],
            cons=["Highest cost", "Platform-specific"],
            complexity=Complexity.SIMPLE
        ),
        approved_tech=[],
        tech_gaps=["FinOps & Quota Management"],
        oss_recommendations=["Cloud Billing API + custom"],
        scaling_notes="Prevents cost overruns (target: <5% budget variance). Automated throttling during peak usage."
    ))
    
    return capabilities

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def calculate_llm_costs(
    scaling: ScalingFactors,
    pricing: LLMPricing,
    year: int = 1  # Default to Year 1
) -> Dict[str, float]:
    """
    Calculate LLM API costs for a given year based on scaling factors.
    
    Args:
        scaling: ScalingFactors object with usage parameters
        pricing: LLMPricing object with unit costs
        year: Year number (1, 2, or 3) - defaults to 1
    
    Returns:
        Dictionary with cost breakdown
    """
    # Get year-specific parameters
    if year == 1:
        requests = scaling.requests_per_month_year1
        prompt_tokens = scaling.avg_prompt_tokens_year1
        completion_tokens = scaling.avg_completion_tokens_year1
        agent_workflows = scaling.agent_workflows_per_month_year1
        docs_ingested = scaling.documents_ingested_per_day_year1
    elif year == 2:
        requests = scaling.requests_per_month_year2
        prompt_tokens = scaling.avg_prompt_tokens_year2
        completion_tokens = scaling.avg_completion_tokens_year2
        agent_workflows = scaling.agent_workflows_per_month_year2
        docs_ingested = scaling.documents_ingested_per_day_year2
    else:
        requests = scaling.requests_per_month_year3
        prompt_tokens = scaling.avg_prompt_tokens_year3
        completion_tokens = scaling.avg_completion_tokens_year3
        agent_workflows = scaling.agent_workflows_per_month_year3
        docs_ingested = scaling.documents_ingested_per_day_year3
    
    # Calculate embedding costs (documents ingested)
    embedding_tokens_millions = (docs_ingested * 30 * prompt_tokens) / 1_000_000
    embedding_cost_monthly = embedding_tokens_millions * 0.1  # Vertex AI embedding cost
    
    # Calculate generation costs (user requests)
    input_tokens_millions = (requests * prompt_tokens) / 1_000_000
    output_tokens_millions = (requests * completion_tokens) / 1_000_000
    
    generation_cost_monthly = (
        input_tokens_millions * pricing.default_input +
        output_tokens_millions * pricing.default_output
    )
    
    # Calculate agent workflow costs (5 LLM calls per workflow average)
    agent_cost_monthly = 0
    if agent_workflows > 0:
        agent_tokens_millions = (agent_workflows * 5 * (prompt_tokens + completion_tokens)) / 1_000_000
        agent_cost_monthly = agent_tokens_millions * ((pricing.default_input + pricing.default_output) / 2)
    
    # Calculate total
    total_monthly = embedding_cost_monthly + generation_cost_monthly + agent_cost_monthly
    
    return {
        "embedding_cost_monthly": embedding_cost_monthly,
        "generation_cost_monthly": generation_cost_monthly,
        "agent_cost_monthly": agent_cost_monthly,
        "total_monthly": total_monthly,
        "annual_cost": total_monthly * 12
    }

def calculate_infrastructure_costs(
    scaling: ScalingFactors,
    pricing: InfrastructurePricing,
    year: int,
    selected_capabilities: List[Capability],
    capability_options: Dict[int, ImplementationOption]
) -> Dict[str, float]:
    """
    Calculate infrastructure costs based on selected capabilities and scaling.
    
    Args:
        scaling: ScalingFactors object
        pricing: InfrastructurePricing object
        year: Year number (1, 2, or 3)
        selected_capabilities: List of selected Capability objects
        capability_options: Dict mapping capability ID to selected option
    
    Returns:
        Dictionary with infrastructure cost breakdown
    """
    # Sum up monthly infrastructure costs from selected capabilities with their chosen options
    total_monthly = 0
    for cap in selected_capabilities:
        option = capability_options.get(cap.id, ImplementationOption.BALANCED)
        impl = cap.get_option(option)
        total_monthly += impl.monthly_infra_gbp
    
    return {
        "monthly_cost": total_monthly,
        "annual_cost": total_monthly * 12
    }

def get_blended_day_rate() -> float:
    """
    Calculate blended day rate across all roles for overhead calculations.
    
    Returns:
        Blended day rate in GBP
    """
    total_rate = sum(role.day_rate_gbp for role in ROLES.values())
    return total_rate / len(ROLES)

# ============================================================================
# DEFAULT INSTANCES
# ============================================================================

# Create default instances for easy import
DEFAULT_SCALING = ScalingFactors()
DEFAULT_INFRA_PRICING = InfrastructurePricing()
DEFAULT_LLM_PRICING = LLMPricing()
DEFAULT_OVERHEAD_PRICING = OverheadPricing()
BLENDED_DAY_RATE = 800  # Approximate blended rate for overhead calculations
DEFAULT_EFFORT_SCALING = EffortScalingRules()
DEFAULT_INFRA_SCALING = InfraScalingRules()
DEFAULT_LICENSE_SCALING = LicenseScalingRules()