{
  "roles": {
    "GenAI Architect": {
      "day_rate": 1200,
      "description": "Solution design, technology selection, architecture governance"
    },
    "ML Engineer": {
      "day_rate": 900,
      "description": "Model integration, prompt engineering, RAG pipeline development"
    },
    "Data Engineer": {
      "day_rate": 800,
      "description": "Data pipelines, ingestion, transformation, data quality"
    },
    "Platform Engineer": {
      "day_rate": 850,
      "description": "Infrastructure, Kubernetes, cloud services, scalability"
    },
    "MLOps Engineer": {
      "day_rate": 900,
      "description": "CI/CD, model deployment, monitoring, cost optimization"
    },
    "Backend Developer": {
      "day_rate": 700,
      "description": "API development, integration, service development"
    },
    "QA/Test Engineer": {
      "day_rate": 650,
      "description": "Test automation, quality assurance, performance testing"
    },
    "Technical Product Owner": {
      "day_rate": 950,
      "description": "Requirements, prioritization, stakeholder management"
    },
    "DevOps Engineer": {
      "day_rate": 800,
      "description": "CI/CD, infrastructure as code, deployment automation"
    },
    "Security Engineer": {
      "day_rate": 950,
      "description": "Security assessment, compliance, RAI implementation"
    }
  },
  "pricing_rules": {
    "compute_vcpu_hour": 0.08,
    "storage_gb_month": 0.02,
    "vector_db_gb_month": 0.15,
    "llm_input_default": 2.5,
    "llm_output_default": 10.0,
    "support_maintenance_pct": 0.15,
    "infrastructure_setup_days": 15,
    "security_assessment_days": 10,
    "compliance_documentation_days": 8,
    "complexity_multipliers": {
      "Simple": 1.0,
      "Medium": 1.5,
      "Complex": 2.5
    },
    "phase_overheads": {
      "Phase 1": 25,
      "Phase 2": 35
    }
  },
  "scaling_defaults": {
    "active_users": [5000, 15000, 35000],
    "requests_per_month": [1000000, 4000000, 10000000],
    "document_corpus_gb": [500, 2000, 5000],
    "documents_per_day": [10000, 40000, 100000],
    "avg_prompt_tokens": [2000, 2500, 3000],
    "avg_completion_tokens": [500, 600, 750],
    "agent_workflows_per_month": [50000, 200000, 500000]
  },
  "capabilities": [
    {
      "id": 1,
      "name": "Cleansing and Filtering",
      "capability_type": "MVP",
      "domain": "Data Ingestion",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "Data cleansing and filtering patterns for ingestion pipelines including noise removal, field standardization, and RegEx-based processing",
      "key_features": [
        "Data quality rules definition",
        "Noise removal algorithms",
        "Field format standardization",
        "RegEx-based filtering",
        "Quality metrics dashboard"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Cloud Dataflow with Cloud Storage and BigQuery",
          "deployment": "GCP managed services",
          "base_effort_days": 12,
          "roles": {
            "Data Engineer": 8,
            "ML Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 200,
          "complexity": "Simple",
          "pros": ["GCP native", "No additional licensing", "Reusable patterns"],
          "cons": ["Basic features", "Manual rule creation"]
        },
        "Balanced": {
          "tools": "Cloud Dataflow with Cloud Storage and BigQuery and Data Quality",
          "deployment": "GCP managed services with monitoring",
          "base_effort_days": 18,
          "roles": {
            "Data Engineer": 12,
            "ML Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350,
          "complexity": "Medium",
          "pros": ["GCP native", "Automated quality checks", "Reusable patterns"],
          "cons": ["Requires enforcement", "Initial setup complexity"]
        },
        "Best-in-Class": {
          "tools": "Cloud Dataflow with Cloud Storage and BigQuery and Data Quality and Dataplex",
          "deployment": "GCP managed services with full governance",
          "base_effort_days": 25,
          "roles": {
            "Data Engineer": 16,
            "ML Engineer": 9
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Medium",
          "pros": ["Full quality framework", "Automated validation", "Data lineage"],
          "cons": ["Higher effort", "More complex setup"]
        }
      },
      "dependencies": [],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Processing scales linearly with document volume"
    },
    {
      "id": 2,
      "name": "Metadata Tagging Framework",
      "capability_type": "MVP",
      "domain": "Data Ingestion",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "Metadata tagging standards and automation for structured and unstructured data, aligned with Darwin deliverables but adjusted for GenAI requirements",
      "key_features": [
        "Tagging taxonomy definition",
        "Auto-tagging rules engine",
        "Unstructured data support",
        "Quality validation",
        "Darwin integration"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Dataplex with BigQuery",
          "deployment": "GCP managed metadata",
          "base_effort_days": 10,
          "roles": {
            "Data Engineer": 6,
            "ML Engineer": 3,
            "GenAI Architect": 1
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 150,
          "complexity": "Simple",
          "pros": ["Native metadata management", "Integrated with BigQuery"],
          "cons": ["Basic auto-tagging", "Limited ML capabilities"]
        },
        "Balanced": {
          "tools": "Dataplex with BigQuery and Cloud Functions",
          "deployment": "GCP managed with automation",
          "base_effort_days": 15,
          "roles": {
            "Data Engineer": 9,
            "ML Engineer": 4,
            "GenAI Architect": 2
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 250,
          "complexity": "Simple",
          "pros": ["Automated tagging", "GCP native", "Darwin compatible"],
          "cons": ["Adoption enforcement needed"]
        },
        "Best-in-Class": {
          "tools": "Dataplex with BigQuery and Cloud Functions and Vertex AI",
          "deployment": "GCP managed with ML tagging",
          "base_effort_days": 22,
          "roles": {
            "Data Engineer": 12,
            "ML Engineer": 7,
            "GenAI Architect": 3
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 400,
          "complexity": "Medium",
          "pros": ["ML-powered tagging", "High accuracy", "Unstructured support"],
          "cons": ["Higher effort", "Model maintenance"]
        }
      },
      "dependencies": [1],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Tagging costs scale with document volume"
    },
    {
      "id": 3,
      "name": "NLP Processing and Entity Extraction",
      "capability_type": "MVP",
      "domain": "Data Ingestion",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "Text extraction, language detection, preprocessing, and document parsing with entity extraction capabilities for call transcripts and plain text",
      "key_features": [
        "Language detection",
        "Text normalization",
        "Named entity recognition",
        "Document parsing",
        "Call transcript processing"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Cloud Natural Language API with Custom Python",
          "deployment": "Serverless",
          "base_effort_days": 15,
          "roles": {
            "ML Engineer": 10,
            "Data Engineer": 5
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 300,
          "complexity": "Simple",
          "pros": ["Low cost", "Quick setup", "Call transcript ready"],
          "cons": ["Limited customization", "API rate limits"]
        },
        "Balanced": {
          "tools": "Vertex AI with Cloud Natural Language API",
          "deployment": "Managed GCP services",
          "base_effort_days": 22,
          "roles": {
            "ML Engineer": 14,
            "Data Engineer": 8
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Simple",
          "pros": ["GCP native", "Pre-trained models", "Good for plain text"],
          "cons": ["API costs at scale"]
        },
        "Best-in-Class": {
          "tools": "Vertex AI with Custom NLP models",
          "deployment": "Custom models with managed serving",
          "base_effort_days": 32,
          "roles": {
            "ML Engineer": 22,
            "Data Engineer": 10
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 750,
          "complexity": "Medium",
          "pros": ["Full customization", "Domain specific models"],
          "cons": ["Higher effort", "Model maintenance"]
        }
      },
      "dependencies": [1],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "NLP API costs 1 GBP per 1000 text records"
    },
    {
      "id": 4,
      "name": "Semantic Chunking",
      "capability_type": "MVP",
      "domain": "Data Ingestion",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "Intelligent semantic chunking framework for RAG optimization, separate from Darwin responsibilities",
      "key_features": [
        "Semantic boundary detection",
        "Configurable chunk sizes",
        "Overlap management",
        "Metadata preservation",
        "RAG optimization"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Custom Python with Cloud Functions",
          "deployment": "Serverless",
          "base_effort_days": 12,
          "roles": {
            "ML Engineer": 8,
            "Data Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 150,
          "complexity": "Simple",
          "pros": ["Low cost", "Simple implementation"],
          "cons": ["Basic features", "Manual optimization"]
        },
        "Balanced": {
          "tools": "LangChain with Custom logic and Vertex AI",
          "deployment": "Cloud Run with Dataflow",
          "base_effort_days": 18,
          "roles": {
            "ML Engineer": 12,
            "Data Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 300,
          "complexity": "Simple",
          "pros": ["Flexible strategies", "RAG optimized", "Low cost"],
          "cons": ["OSS approval for LangChain", "Tuning required"]
        },
        "Best-in-Class": {
          "tools": "Custom ML chunking with Vertex AI",
          "deployment": "Managed with ML optimization",
          "base_effort_days": 26,
          "roles": {
            "ML Engineer": 18,
            "Data Engineer": 8
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Medium",
          "pros": ["Best quality", "Adaptive chunking"],
          "cons": ["Higher effort", "Model maintenance"]
        }
      },
      "dependencies": [3],
      "tech_gaps": [],
      "oss_recommendations": ["LangChain"],
      "scaling_notes": "Processing scales linearly with document volume"
    },
    {
      "id": 5,
      "name": "PII Redaction",
      "capability_type": "MVP",
      "domain": "Data Ingestion",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "Legally required PII detection and redaction service with entity separation capabilities",
      "key_features": [
        "PII detection patterns",
        "Automatic redaction",
        "Entity type separation",
        "Audit logging",
        "Compliance reporting"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Cloud DLP with Custom filters",
          "deployment": "Serverless",
          "base_effort_days": 18,
          "roles": {
            "Security Engineer": 10,
            "ML Engineer": 6,
            "Backend Developer": 2
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 300,
          "complexity": "Medium",
          "pros": ["GCP native", "Basic compliance"],
          "cons": ["Limited patterns", "Manual rules"]
        },
        "Balanced": {
          "tools": "Cloud DLP with Vertex AI Safety",
          "deployment": "Managed GCP services",
          "base_effort_days": 25,
          "roles": {
            "Security Engineer": 14,
            "ML Engineer": 8,
            "Backend Developer": 3
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Medium",
          "pros": ["GCP native", "Comprehensive coverage", "Compliance ready"],
          "cons": ["Custom rules needed", "Latency impact"]
        },
        "Best-in-Class": {
          "tools": "Cloud DLP with Vertex AI Safety and Custom ML",
          "deployment": "Enterprise with ML",
          "base_effort_days": 35,
          "roles": {
            "Security Engineer": 18,
            "ML Engineer": 12,
            "Backend Developer": 5
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 800,
          "complexity": "Medium",
          "pros": ["Best coverage", "Adaptive filtering", "Full compliance"],
          "cons": ["Higher effort", "Model maintenance"]
        }
      },
      "dependencies": [3],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "PII detection costs 0.002 GBP per KB"
    },
    {
      "id": 6,
      "name": "Vector Store MVP",
      "capability_type": "MVP",
      "domain": "Vectorization",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "Production vector database for semantic search and retrieval starting with pgVector with flexibility to deploy on GCP",
      "key_features": [
        "Sub 100ms p95 search latency",
        "Metadata filtering",
        "Multi-tenancy support",
        "Real-time index updates",
        "BigQuery and Neo4j compatibility"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "pgVector on Cloud SQL",
          "deployment": "Managed PostgreSQL",
          "base_effort_days": 30,
          "roles": {
            "ML Engineer": 16,
            "Data Engineer": 10,
            "Platform Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 800,
          "complexity": "Medium",
          "pros": ["Flexible deployment", "Cost effective", "SQL familiar"],
          "cons": ["Limited scale", "Manual optimization"]
        },
        "Balanced": {
          "tools": "Vertex AI Vector Search with Memorystore",
          "deployment": "Fully managed GCP",
          "base_effort_days": 38,
          "roles": {
            "ML Engineer": 22,
            "Data Engineer": 12,
            "Platform Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1400,
          "complexity": "Medium",
          "pros": ["Fully managed", "Auto scaling", "Good performance"],
          "cons": ["Limited hybrid search", "Regional constraints"]
        },
        "Best-in-Class": {
          "tools": "BigQuery Vector Search with Vertex AI",
          "deployment": "Unified GCP data platform",
          "base_effort_days": 45,
          "roles": {
            "ML Engineer": 26,
            "Data Engineer": 14,
            "Platform Engineer": 5
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 2200,
          "complexity": "Medium",
          "pros": ["Unified with BigQuery", "SQL interface", "Native hybrid search"],
          "cons": ["Higher infrastructure cost", "Complex pricing"]
        }
      },
      "dependencies": [4],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "500GB corpus equals approximately 4TB vector storage"
    },
    {
      "id": 7,
      "name": "Embedding Service",
      "capability_type": "MVP",
      "domain": "Vectorization",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "High performance embedding generation service for semantic search with focus on model selection and implementation patterns",
      "key_features": [
        "Multi-model embedding support",
        "Automatic batching",
        "Intelligent caching",
        "Model versioning",
        "Model selection framework"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Vertex AI Text Embeddings API with Cloud Functions",
          "deployment": "Serverless",
          "base_effort_days": 15,
          "roles": {
            "ML Engineer": 10,
            "Platform Engineer": 5
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 400,
          "complexity": "Simple",
          "pros": ["Low cost", "Simple setup"],
          "cons": ["No caching", "Cold starts"]
        },
        "Balanced": {
          "tools": "Vertex AI Text Embeddings API with Memorystore",
          "deployment": "Fully managed GCP",
          "base_effort_days": 20,
          "roles": {
            "ML Engineer": 14,
            "Platform Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 650,
          "complexity": "Medium",
          "pros": ["Fully managed", "Auto scaling", "Caching reduces costs"],
          "cons": ["API costs", "Regional constraints"]
        },
        "Best-in-Class": {
          "tools": "Multi-model embeddings with Advanced caching",
          "deployment": "GKE with optimization",
          "base_effort_days": 28,
          "roles": {
            "ML Engineer": 18,
            "Platform Engineer": 10
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1000,
          "complexity": "Medium",
          "pros": ["Best performance", "Model flexibility"],
          "cons": ["Higher cost", "More complexity"]
        }
      },
      "dependencies": [4],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Embeddings cost 0.025 GBP per 1M tokens"
    },
    {
      "id": 8,
      "name": "Prompt Caching",
      "capability_type": "MVP",
      "domain": "Vectorization",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "Multi-tier caching for LLM responses to reduce costs and latency with potential to save up to 75% on input tokens",
      "key_features": [
        "Exact match caching",
        "Semantic similarity caching",
        "Configurable TTL",
        "Cost savings analytics",
        "75% token savings potential"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Memorystore for Redis with Custom matching",
          "deployment": "Managed Redis",
          "base_effort_days": 18,
          "roles": {
            "ML Engineer": 12,
            "Backend Developer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350,
          "complexity": "Medium",
          "pros": ["Fully approved", "Good performance", "Cost effective"],
          "cons": ["Custom semantic matching", "Manual tuning"]
        },
        "Balanced": {
          "tools": "Memorystore with BigQuery Vector Search",
          "deployment": "Fully managed GCP",
          "base_effort_days": 22,
          "roles": {
            "ML Engineer": 14,
            "Backend Developer": 8
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 550,
          "complexity": "Medium",
          "pros": ["Native GCP", "Excellent semantic matching", "Unified platform"],
          "cons": ["Two systems to manage", "Vector cache overhead"]
        },
        "Best-in-Class": {
          "tools": "Memorystore with Vertex AI Context Caching",
          "deployment": "Fully managed with native features",
          "base_effort_days": 28,
          "roles": {
            "ML Engineer": 18,
            "Backend Developer": 10
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 900,
          "complexity": "Medium",
          "pros": ["Native prompt caching", "Best integration", "Automatic optimization"],
          "cons": ["Highest cost", "Newer service"]
        }
      },
      "dependencies": [6],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Target 40 to 60 percent hit rate for 75% cost savings"
    },
    {
      "id": 9,
      "name": "RAG Orchestration Framework",
      "capability_type": "MVP",
      "domain": "Orchestration",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "End-to-end retrieval augmented generation pipeline for GenAI applications",
      "key_features": [
        "Multi-stage retrieval pipeline",
        "Dynamic prompt assembly",
        "Token budget management",
        "Model fallback chains",
        "Streaming response support"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "LangChain with FastAPI and Cloud Run",
          "deployment": "Serverless with OSS",
          "base_effort_days": 45,
          "roles": {
            "ML Engineer": 28,
            "Backend Developer": 12,
            "Platform Engineer": 5
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 700,
          "complexity": "Medium",
          "pros": ["No licensing", "Flexible", "Community support"],
          "cons": ["OSS approval needed", "Higher maintenance"]
        },
        "Balanced": {
          "tools": "Vertex AI with Cloud Functions and LangChain",
          "deployment": "Fully managed GCP with framework",
          "base_effort_days": 55,
          "roles": {
            "ML Engineer": 35,
            "Backend Developer": 14,
            "Platform Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1200,
          "complexity": "Medium",
          "pros": ["Balanced cost and features", "Native GCP", "Good observability"],
          "cons": ["OSS approval for LangChain", "Moderate complexity"]
        },
        "Best-in-Class": {
          "tools": "Vertex AI Agent Builder with Vertex AI Search",
          "deployment": "Fully managed enterprise",
          "base_effort_days": 65,
          "roles": {
            "ML Engineer": 40,
            "Backend Developer": 18,
            "Platform Engineer": 7
          },
          "annual_license_gbp": 60000,
          "base_monthly_infra_gbp": 2200,
          "complexity": "Medium",
          "pros": ["Fastest time to value", "Full support", "Low code"],
          "cons": ["Highest cost", "GCP lock-in"]
        }
      },
      "dependencies": [6, 7],
      "tech_gaps": [],
      "oss_recommendations": ["LangChain"],
      "scaling_notes": "RAG queries represent 70 to 80 percent of LLM requests"
    },
    {
      "id": 10,
      "name": "Agentic AI Framework",
      "capability_type": "MVP",
      "domain": "Agentic AI",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "Framework for building AI agents with tool use and planning capabilities",
      "key_features": [
        "Tool and function calling",
        "ReAct-style planning",
        "Memory management",
        "Safety guardrails",
        "Multi-step reasoning"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "LangGraph with Vertex AI and Cloud Functions",
          "deployment": "Serverless with OSS",
          "base_effort_days": 55,
          "roles": {
            "ML Engineer": 35,
            "Backend Developer": 14,
            "Platform Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 750,
          "complexity": "Complex",
          "pros": ["Highly flexible", "No licensing", "Full customization"],
          "cons": ["OSS approval needed", "Complex development"]
        },
        "Balanced": {
          "tools": "Vertex AI Agent Builder with LangGraph",
          "deployment": "Managed GCP with extensions",
          "base_effort_days": 70,
          "roles": {
            "ML Engineer": 45,
            "Backend Developer": 18,
            "Platform Engineer": 7
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1100,
          "complexity": "Complex",
          "pros": ["Native GCP integration", "Faster development", "Proven patterns"],
          "cons": ["OSS approval for LangGraph", "Moderate complexity"]
        },
        "Best-in-Class": {
          "tools": "Vertex AI Agent Builder Enterprise with Extensions",
          "deployment": "Fully managed enterprise",
          "base_effort_days": 85,
          "roles": {
            "ML Engineer": 55,
            "Backend Developer": 22,
            "Platform Engineer": 8
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1800,
          "complexity": "Complex",
          "pros": ["Fastest deployment", "Full support", "Built-in safety"],
          "cons": ["Highest cost", "GCP lock-in"]
        }
      },
      "dependencies": [9],
      "tech_gaps": [],
      "oss_recommendations": ["LangGraph"],
      "scaling_notes": "Tool execution adds 200 to 500ms per step"
    },
    {
      "id": 11,
      "name": "Tools Integration",
      "capability_type": "MVP",
      "domain": "Agentic AI",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "Integration framework for agent tools with access guardrails and protocol selection",
      "key_features": [
        "Standardized tool interface",
        "Tool discovery and registration",
        "Access guardrails",
        "Sandboxed execution",
        "Tool versioning"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Custom tool framework with Cloud Run",
          "deployment": "Serverless custom",
          "base_effort_days": 35,
          "roles": {
            "ML Engineer": 18,
            "Backend Developer": 12,
            "Platform Engineer": 5
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350,
          "complexity": "Complex",
          "pros": ["Flexible", "Low cost"],
          "cons": ["Custom development", "Protocol selection needed"]
        },
        "Balanced": {
          "tools": "Custom MCP implementation with Cloud Run",
          "deployment": "Serverless with registry",
          "base_effort_days": 45,
          "roles": {
            "ML Engineer": 24,
            "Backend Developer": 15,
            "Platform Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Complex",
          "pros": ["Standardized interface", "Easy tool addition", "Good isolation"],
          "cons": ["MCP is evolving", "Custom implementation"]
        },
        "Best-in-Class": {
          "tools": "MCP framework with Cloud Run and Security",
          "deployment": "Enterprise with security",
          "base_effort_days": 55,
          "roles": {
            "ML Engineer": 30,
            "Backend Developer": 18,
            "Platform Engineer": 7
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 750,
          "complexity": "Complex",
          "pros": ["Best security", "Full standardization"],
          "cons": ["Highest effort", "Complex setup"]
        }
      },
      "dependencies": [10],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Tool library grows over time"
    },
    {
      "id": 12,
      "name": "Semantic Data Layer AtScale",
      "capability_type": "MVP",
      "domain": "Semantic Layer",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "Configure AtScale semantic layer for BI and analytics linked to GenAI, including technology evaluation and vendor selection",
      "key_features": [
        "Semantic model design",
        "Metric definitions",
        "Dimension hierarchies",
        "BI tool integration",
        "GenAI semantic alignment"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "AtScale evaluation and basic configuration",
          "deployment": "Configuration only",
          "base_effort_days": 40,
          "roles": {
            "Data Engineer": 22,
            "GenAI Architect": 10,
            "Backend Developer": 8
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 0,
          "complexity": "Medium",
          "pros": ["Technology evaluation included", "Basic setup"],
          "cons": ["Limited models", "No population"]
        },
        "Balanced": {
          "tools": "AtScale with vendor evaluation",
          "deployment": "Full model configuration",
          "base_effort_days": 60,
          "roles": {
            "Data Engineer": 32,
            "GenAI Architect": 16,
            "Backend Developer": 12
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 0,
          "complexity": "Complex",
          "pros": ["Foundation for Conv BI", "Semantic consistency", "Vendor selection"],
          "cons": ["Model complexity", "Population not included"]
        },
        "Best-in-Class": {
          "tools": "AtScale with full optimization",
          "deployment": "Enterprise semantic layer",
          "base_effort_days": 80,
          "roles": {
            "Data Engineer": 42,
            "GenAI Architect": 22,
            "Backend Developer": 16
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 0,
          "complexity": "Complex",
          "pros": ["Full semantic coverage", "Optimized performance"],
          "cons": ["Highest effort", "Population not included"]
        }
      },
      "dependencies": [],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Technology and vendor selection only - population not included"
    },
    {
      "id": 13,
      "name": "Ops Model",
      "capability_type": "MVP",
      "domain": "Gen AI Ops",
      "phase": "Phase 1",
      "period": "Q1-Q2 26",
      "description": "Comprehensive operations model including logging, security, RAI, budget control, prompt management, evaluation, QA tools, and policy enforcement",
      "key_features": [
        "Logging and observability",
        "Security controls",
        "RAI framework",
        "Budget and cost controls",
        "Prompt management and evaluation",
        "QA tooling",
        "Policy enforcement"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Cloud Operations Suite with Custom policies",
          "deployment": "GCP native",
          "base_effort_days": 35,
          "roles": {
            "MLOps Engineer": 16,
            "Security Engineer": 10,
            "DevOps Engineer": 6,
            "QA/Test Engineer": 3
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Medium",
          "pros": ["GCP native", "Basic coverage", "Cost effective"],
          "cons": ["Manual processes", "Limited automation"]
        },
        "Balanced": {
          "tools": "Cloud Operations Suite with Vertex AI Safety and Custom tooling",
          "deployment": "Managed GCP with extensions",
          "base_effort_days": 48,
          "roles": {
            "MLOps Engineer": 22,
            "Security Engineer": 14,
            "DevOps Engineer": 8,
            "QA/Test Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 900,
          "complexity": "Medium",
          "pros": ["Comprehensive coverage", "Good automation", "Policy enforcement"],
          "cons": ["Custom development needed"]
        },
        "Best-in-Class": {
          "tools": "Cloud Operations with Vertex AI RAI and Enterprise tooling",
          "deployment": "Fully managed enterprise",
          "base_effort_days": 65,
          "roles": {
            "MLOps Engineer": 30,
            "Security Engineer": 18,
            "DevOps Engineer": 12,
            "QA/Test Engineer": 5
          },
          "annual_license_gbp": 25000,
          "base_monthly_infra_gbp": 1500,
          "complexity": "Complex",
          "pros": ["Full coverage", "Enterprise support", "Best automation"],
          "cons": ["Highest cost", "Complex setup"]
        }
      },
      "dependencies": [9, 10],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Ops overhead grows with platform complexity"
    },
    {
      "id": 14,
      "name": "Multimodal Content Ingestion",
      "capability_type": "Target",
      "domain": "Data Ingestion",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Enterprise document processing pipeline with multi-format support including PDF, DOCX, HTML and images",
      "key_features": [
        "Multi-format parsing including PDF DOCX HTML",
        "Intelligent semantic chunking",
        "Automatic metadata extraction",
        "Quality validation",
        "Image and diagram processing"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Cloud Storage with Cloud Functions and Document AI",
          "deployment": "Serverless GCP",
          "base_effort_days": 40,
          "roles": {
            "Data Engineer": 24,
            "ML Engineer": 12,
            "Platform Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 600,
          "complexity": "Medium",
          "pros": ["No licensing costs", "Serverless", "Flexible"],
          "cons": ["Custom chunking logic", "Manual tuning"]
        },
        "Balanced": {
          "tools": "Document AI with Dataflow and BigQuery",
          "deployment": "Managed GCP services",
          "base_effort_days": 52,
          "roles": {
            "Data Engineer": 30,
            "ML Engineer": 16,
            "Platform Engineer": 6
          },
          "annual_license_gbp": 18000,
          "base_monthly_infra_gbp": 950,
          "complexity": "Medium",
          "pros": ["Best in class parsing", "Handles complex layouts", "Proven patterns"],
          "cons": ["Third party API dependency", "Per page costs"]
        },
        "Best-in-Class": {
          "tools": "Document AI Enterprise with Dataflow and BigQuery",
          "deployment": "Fully managed GCP Enterprise",
          "base_effort_days": 65,
          "roles": {
            "Data Engineer": 38,
            "ML Engineer": 20,
            "Platform Engineer": 7
          },
          "annual_license_gbp": 35000,
          "base_monthly_infra_gbp": 1800,
          "complexity": "Complex",
          "pros": ["Enterprise SLA", "Custom processors", "Advanced OCR"],
          "cons": ["Highest cost", "Enterprise agreement needed"]
        }
      },
      "dependencies": [1],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Document AI costs 1.50 GBP per 1000 pages"
    },
    {
      "id": 15,
      "name": "New Data Sources Integration",
      "capability_type": "Target",
      "domain": "Data Ingestion",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Identify and connect new data sources for GenAI platform expansion",
      "key_features": [
        "Data source inventory",
        "Connection patterns",
        "Schema documentation",
        "Access provisioning",
        "Incremental loading"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Cloud Storage with Pub/Sub and BigQuery",
          "deployment": "GCP native connectivity",
          "base_effort_days": 20,
          "roles": {
            "Data Engineer": 14,
            "Platform Engineer": 4,
            "Security Engineer": 2
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 300,
          "complexity": "Simple",
          "pros": ["GCP native", "Scalable connectors"],
          "cons": ["Manual configuration", "Limited connectors"]
        },
        "Balanced": {
          "tools": "Cloud Storage with Pub/Sub and BigQuery and Dataflow",
          "deployment": "GCP native connectivity",
          "base_effort_days": 28,
          "roles": {
            "Data Engineer": 18,
            "Platform Engineer": 6,
            "Security Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Medium",
          "pros": ["GCP native", "Scalable connectors", "Stream support"],
          "cons": ["Incremental ongoing effort"]
        },
        "Best-in-Class": {
          "tools": "Cloud Storage with Pub/Sub and BigQuery and Dataflow and Data Fusion",
          "deployment": "GCP managed ETL",
          "base_effort_days": 38,
          "roles": {
            "Data Engineer": 24,
            "Platform Engineer": 8,
            "Security Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 800,
          "complexity": "Medium",
          "pros": ["Visual ETL", "Many connectors", "Enterprise ready"],
          "cons": ["Higher complexity"]
        }
      },
      "dependencies": [1],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Incremental effort per data source"
    },
    {
      "id": 16,
      "name": "Vector Store Target",
      "capability_type": "Target",
      "domain": "Vectorization",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Enhanced vector store with advanced features and optimizations beyond MVP",
      "key_features": [
        "Advanced indexing algorithms",
        "Multi-vector support",
        "Improved query performance",
        "Cost optimization",
        "Advanced hybrid search"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "BigQuery Vector Search with Optimization",
          "deployment": "Managed GCP",
          "base_effort_days": 22,
          "roles": {
            "ML Engineer": 14,
            "Data Engineer": 6,
            "Platform Engineer": 2
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 2000,
          "complexity": "Medium",
          "pros": ["Lower cost", "Good improvement"],
          "cons": ["Limited acceleration"]
        },
        "Balanced": {
          "tools": "BigQuery Vector Search Enterprise with BI Engine",
          "deployment": "Fully managed with acceleration",
          "base_effort_days": 30,
          "roles": {
            "ML Engineer": 18,
            "Data Engineer": 8,
            "Platform Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 2800,
          "complexity": "Medium",
          "pros": ["Best performance", "In-memory acceleration", "Enterprise SLA"],
          "cons": ["Highest infrastructure cost"]
        },
        "Best-in-Class": {
          "tools": "BigQuery Enterprise with BI Engine and Custom optimization",
          "deployment": "Enterprise with full optimization",
          "base_effort_days": 40,
          "roles": {
            "ML Engineer": 24,
            "Data Engineer": 12,
            "Platform Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 4000,
          "complexity": "Complex",
          "pros": ["Maximum performance", "Full customization"],
          "cons": ["Highest cost", "Complex tuning"]
        }
      },
      "dependencies": [6],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "BI Engine adds 2000 GBP per month"
    },
    {
      "id": 17,
      "name": "Reranker",
      "capability_type": "Target",
      "domain": "Orchestration",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Advanced reranking using cross-encoders for improved retrieval relevance",
      "key_features": [
        "Cross-encoder reranking",
        "LLM-as-judge option",
        "Configurable strategies",
        "Quality evaluation"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Custom cross-encoder with Cloud Run",
          "deployment": "Custom model serving",
          "base_effort_days": 28,
          "roles": {
            "ML Engineer": 18,
            "MLOps Engineer": 7,
            "Platform Engineer": 3
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 450,
          "complexity": "Medium",
          "pros": ["Cost effective", "Customizable models"],
          "cons": ["OSS approval needed", "Model management"]
        },
        "Balanced": {
          "tools": "Vertex AI Ranking API with Custom LLM reranker",
          "deployment": "Fully managed with extension",
          "base_effort_days": 35,
          "roles": {
            "ML Engineer": 22,
            "MLOps Engineer": 9,
            "Platform Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 700,
          "complexity": "Medium",
          "pros": ["High quality results", "Managed infrastructure", "Flexible fallback"],
          "cons": ["API usage costs", "Latency overhead"]
        },
        "Best-in-Class": {
          "tools": "Vertex AI Ranking API with Gemini Pro reranking",
          "deployment": "Fully managed enterprise",
          "base_effort_days": 42,
          "roles": {
            "ML Engineer": 26,
            "MLOps Engineer": 12,
            "Platform Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1200,
          "complexity": "Medium",
          "pros": ["Best accuracy", "Fully managed", "Enterprise SLA"],
          "cons": ["Highest cost", "LLM costs"]
        }
      },
      "dependencies": [9],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Applied to 30 to 40 percent of queries"
    },
    {
      "id": 18,
      "name": "GraphRAG",
      "capability_type": "Target",
      "domain": "Graph Analytics",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Unified retrieval combining vector search with knowledge graph traversal",
      "key_features": [
        "Vector plus graph retrieval",
        "Multi-hop reasoning",
        "Explainable results",
        "Dynamic subgraph extraction"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "BigQuery Vector with Spanner Graph",
          "deployment": "GCP unified with custom code",
          "base_effort_days": 55,
          "roles": {
            "ML Engineer": 32,
            "Data Engineer": 18,
            "Platform Engineer": 5
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1800,
          "complexity": "Complex",
          "pros": ["Fully approved GCP", "SQL interface", "Unified billing"],
          "cons": ["Complex integration", "Limited graph query language"]
        },
        "Balanced": {
          "tools": "BigQuery Vector Search with Spanner Graph and Vertex AI",
          "deployment": "Managed multi-platform",
          "base_effort_days": 70,
          "roles": {
            "ML Engineer": 40,
            "Data Engineer": 24,
            "Platform Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 2400,
          "complexity": "Complex",
          "pros": ["GCP native", "Good integration"],
          "cons": ["Multi-platform complexity"]
        },
        "Best-in-Class": {
          "tools": "BigQuery Enterprise with Vertex AI and Custom GraphRAG",
          "deployment": "Fully managed GCP enterprise",
          "base_effort_days": 85,
          "roles": {
            "ML Engineer": 48,
            "Data Engineer": 30,
            "Platform Engineer": 7
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 3500,
          "complexity": "Complex",
          "pros": ["Fully approved stack", "Best GCP integration", "Enterprise SLA"],
          "cons": ["Highest cost", "Custom framework needed"]
        }
      },
      "dependencies": [27, 9],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "GraphRAG used for 30 to 40 percent of complex queries"
    },
    {
      "id": 19,
      "name": "Model Selection Gateway",
      "capability_type": "Target",
      "domain": "Orchestration",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Unified gateway for multi-model LLM access with intelligent routing",
      "key_features": [
        "Multi-provider routing",
        "Cost-based selection",
        "Automatic fallbacks",
        "Usage analytics"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Cloud Functions with Vertex AI Model Garden",
          "deployment": "Serverless GCP",
          "base_effort_days": 30,
          "roles": {
            "ML Engineer": 16,
            "Backend Developer": 10,
            "Platform Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Medium",
          "pros": ["Approved stack", "Flexible", "Cost effective"],
          "cons": ["Custom routing needed", "Limited analytics"]
        },
        "Balanced": {
          "tools": "Apigee API Gateway with Vertex AI",
          "deployment": "Enterprise API management",
          "base_effort_days": 40,
          "roles": {
            "ML Engineer": 20,
            "Backend Developer": 14,
            "Platform Engineer": 6
          },
          "annual_license_gbp": 50000,
          "base_monthly_infra_gbp": 1000,
          "complexity": "Medium",
          "pros": ["Enterprise features", "Advanced analytics", "Policy enforcement"],
          "cons": ["Apigee licensing", "Setup complexity"]
        },
        "Best-in-Class": {
          "tools": "Apigee with Vertex AI Agent Builder",
          "deployment": "Fully managed enterprise",
          "base_effort_days": 50,
          "roles": {
            "ML Engineer": 26,
            "Backend Developer": 18,
            "Platform Engineer": 6
          },
          "annual_license_gbp": 50000,
          "base_monthly_infra_gbp": 1500,
          "complexity": "Complex",
          "pros": ["Full governance", "Best monitoring", "ML optimized routing"],
          "cons": ["Highest cost", "Complex setup"]
        }
      },
      "dependencies": [9],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Intelligent routing reduces LLM costs 25 to 35 percent"
    },
    {
      "id": 20,
      "name": "Agent Memory",
      "capability_type": "Target",
      "domain": "Agentic AI",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Persistent memory systems for agent context and learning - no immediate use case identified",
      "key_features": [
        "Short-term conversation memory",
        "Long-term knowledge storage",
        "Memory retrieval and summarization",
        "Cross-session persistence"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Firestore with Custom memory manager",
          "deployment": "Managed Firestore",
          "base_effort_days": 22,
          "roles": {
            "ML Engineer": 12,
            "Backend Developer": 7,
            "Data Engineer": 3
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 300,
          "complexity": "Medium",
          "pros": ["Simple storage", "Low cost"],
          "cons": ["Limited retrieval", "No vector search"]
        },
        "Balanced": {
          "tools": "Firestore with BigQuery Vector Search",
          "deployment": "Managed GCP services",
          "base_effort_days": 30,
          "roles": {
            "ML Engineer": 16,
            "Backend Developer": 10,
            "Data Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Medium",
          "pros": ["Scalable storage", "Fast retrieval", "Flexible schemas"],
          "cons": ["Memory management complexity", "Cost at scale"]
        },
        "Best-in-Class": {
          "tools": "Firestore with BigQuery and Vertex AI memory features",
          "deployment": "Enterprise with native features",
          "base_effort_days": 40,
          "roles": {
            "ML Engineer": 22,
            "Backend Developer": 12,
            "Data Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 800,
          "complexity": "Complex",
          "pros": ["Best retrieval", "Automatic summarization"],
          "cons": ["Higher cost", "Complex setup"]
        }
      },
      "dependencies": [10],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Memory storage grows with user interactions - no immediate use case"
    },
    {
      "id": 21,
      "name": "Virtualization Starburst",
      "capability_type": "Target",
      "domain": "Semantic Layer",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Data virtualization layer using Starburst - not in scope for GenAI but included for completeness",
      "key_features": [
        "Starburst configuration",
        "Data source connectors",
        "Query optimization",
        "Access policies"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Starburst existing license",
          "deployment": "Configuration only",
          "base_effort_days": 15,
          "roles": {
            "Data Engineer": 10,
            "Platform Engineer": 4,
            "GenAI Architect": 1
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 0,
          "complexity": "Simple",
          "pros": ["Existing investment", "Quick setup"],
          "cons": ["Basic configuration", "Not GenAI scope"]
        },
        "Balanced": {
          "tools": "Starburst existing license",
          "deployment": "Configuration with optimization",
          "base_effort_days": 20,
          "roles": {
            "Data Engineer": 12,
            "Platform Engineer": 6,
            "GenAI Architect": 2
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 0,
          "complexity": "Medium",
          "pros": ["Federated data access", "Existing investment"],
          "cons": ["Configuration complexity", "Not GenAI scope"]
        },
        "Best-in-Class": {
          "tools": "Starburst existing license with full optimization",
          "deployment": "Production-ready configuration",
          "base_effort_days": 28,
          "roles": {
            "Data Engineer": 16,
            "Platform Engineer": 8,
            "GenAI Architect": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 0,
          "complexity": "Medium",
          "pros": ["Optimized queries", "Full connector setup"],
          "cons": ["Higher effort", "Not GenAI scope"]
        }
      },
      "dependencies": [],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Not in scope for GenAI - leverages existing Starburst license"
    },
    {
      "id": 22,
      "name": "Sky Data Marketplace",
      "capability_type": "Target",
      "domain": "Semantic Layer",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Unified marketplace for data products prompts and AI assets",
      "key_features": [
        "Asset discovery",
        "Usage analytics",
        "Access management",
        "Quality ratings"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Dataplex with BigQuery",
          "deployment": "Managed with custom frontend",
          "base_effort_days": 35,
          "roles": {
            "Backend Developer": 18,
            "Data Engineer": 12,
            "Platform Engineer": 5
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Medium",
          "pros": ["Lower cost", "Basic discovery"],
          "cons": ["Limited features", "Custom UI needed"]
        },
        "Balanced": {
          "tools": "Dataplex with Custom UI and BigQuery",
          "deployment": "Managed GCP with custom layer",
          "base_effort_days": 48,
          "roles": {
            "Backend Developer": 24,
            "Data Engineer": 16,
            "Platform Engineer": 8
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 700,
          "complexity": "Medium",
          "pros": ["Unified discovery", "Self-service access", "Usage tracking"],
          "cons": ["Custom UI development", "Governance complexity"]
        },
        "Best-in-Class": {
          "tools": "Dataplex with Advanced UI and Analytics",
          "deployment": "Enterprise marketplace",
          "base_effort_days": 65,
          "roles": {
            "Backend Developer": 32,
            "Data Engineer": 22,
            "Platform Engineer": 11
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1000,
          "complexity": "Complex",
          "pros": ["Best UX", "Full analytics"],
          "cons": ["Highest effort"]
        }
      },
      "dependencies": [23, 24],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Asset count grows over time"
    },
    {
      "id": 23,
      "name": "Prompt Catalog",
      "capability_type": "Target",
      "domain": "Semantic Layer",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Centralized prompt template repository with versioning and testing",
      "key_features": [
        "Template versioning",
        "Variable substitution",
        "A/B testing",
        "Performance analytics"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Cloud Storage with Firestore",
          "deployment": "GCP native minimal",
          "base_effort_days": 25,
          "roles": {
            "ML Engineer": 16,
            "Backend Developer": 9
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 200,
          "complexity": "Simple",
          "pros": ["Simple", "Low cost", "Version controlled"],
          "cons": ["Basic features", "Custom UI needed"]
        },
        "Balanced": {
          "tools": "Vertex AI Prompt Management with Firestore",
          "deployment": "Managed GCP with framework",
          "base_effort_days": 32,
          "roles": {
            "ML Engineer": 20,
            "Backend Developer": 12
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350,
          "complexity": "Simple",
          "pros": ["Native GCP features", "Good A/B testing", "Moderate cost"],
          "cons": ["OSS approval for LangChain"]
        },
        "Best-in-Class": {
          "tools": "Vertex AI Generative AI Studio with Prompt Optimizer",
          "deployment": "Fully managed",
          "base_effort_days": 40,
          "roles": {
            "ML Engineer": 26,
            "Backend Developer": 14
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Medium",
          "pros": ["Auto optimization", "Native analytics", "Lowest maintenance"],
          "cons": ["Higher cost", "Less flexibility"]
        }
      },
      "dependencies": [],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "50 templates growing to 300 over time"
    },
    {
      "id": 24,
      "name": "Agent Catalog",
      "capability_type": "Target",
      "domain": "Semantic Layer",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Catalog for discovering and deploying AI agents",
      "key_features": [
        "Agent discovery",
        "Deployment templates",
        "Usage analytics",
        "Version management"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Artifact Registry with Firestore",
          "deployment": "Simple with registry",
          "base_effort_days": 22,
          "roles": {
            "Backend Developer": 14,
            "ML Engineer": 6,
            "Platform Engineer": 2
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 250,
          "complexity": "Simple",
          "pros": ["Low cost", "Basic catalog"],
          "cons": ["Limited features"]
        },
        "Balanced": {
          "tools": "Custom catalog with Artifact Registry and Firestore",
          "deployment": "Serverless with registry",
          "base_effort_days": 30,
          "roles": {
            "Backend Developer": 18,
            "ML Engineer": 9,
            "Platform Engineer": 3
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 400,
          "complexity": "Medium",
          "pros": ["Self-service agents", "Template reuse", "Governance"],
          "cons": ["Custom development", "Catalog maintenance"]
        },
        "Best-in-Class": {
          "tools": "Advanced catalog with Full governance",
          "deployment": "Enterprise catalog",
          "base_effort_days": 42,
          "roles": {
            "Backend Developer": 24,
            "ML Engineer": 13,
            "Platform Engineer": 5
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 600,
          "complexity": "Medium",
          "pros": ["Best governance", "Full analytics"],
          "cons": ["Higher effort"]
        }
      },
      "dependencies": [10],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Agent catalog 10 to 50 agents"
    },
    {
      "id": 25,
      "name": "Feature Model Store",
      "capability_type": "Target",
      "domain": "Data Science",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Centralized feature and model storage with versioning",
      "key_features": [
        "Feature versioning",
        "Model lineage",
        "Feature serving",
        "Data validation"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Vertex AI Feature Store with BigQuery",
          "deployment": "Managed minimal",
          "base_effort_days": 28,
          "roles": {
            "ML Engineer": 16,
            "Data Engineer": 8,
            "MLOps Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 600,
          "complexity": "Simple",
          "pros": ["Quick setup", "Basic features"],
          "cons": ["Limited serving options"]
        },
        "Balanced": {
          "tools": "Vertex AI Feature Store with Model Registry",
          "deployment": "Fully managed GCP",
          "base_effort_days": 38,
          "roles": {
            "ML Engineer": 22,
            "Data Engineer": 12,
            "MLOps Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 800,
          "complexity": "Medium",
          "pros": ["Native integration", "Low-latency serving", "Lineage tracking"],
          "cons": ["Storage costs", "Feature engineering overhead"]
        },
        "Best-in-Class": {
          "tools": "Vertex AI Feature Store with Advanced serving",
          "deployment": "Enterprise with optimization",
          "base_effort_days": 50,
          "roles": {
            "ML Engineer": 28,
            "Data Engineer": 16,
            "MLOps Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1200,
          "complexity": "Complex",
          "pros": ["Best serving", "Full optimization"],
          "cons": ["Higher cost", "Complex setup"]
        }
      },
      "dependencies": [28, 29],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Feature storage grows with entities and features"
    },
    {
      "id": 26,
      "name": "Conversational BI and Text2SQL",
      "capability_type": "Target",
      "domain": "Conversational Tooling",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Natural language interface to business data with automatic SQL generation, facilitated by Agent framework",
      "key_features": [
        "Natural language to SQL",
        "Context-aware queries",
        "Visualization recommendations",
        "Query explanation",
        "Agent facilitation"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "BigQuery with Vertex AI and Custom NL2SQL",
          "deployment": "GCP native custom",
          "base_effort_days": 45,
          "roles": {
            "ML Engineer": 22,
            "Backend Developer": 12,
            "Data Engineer": 11
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1000,
          "complexity": "Complex",
          "pros": ["Fully approved", "Cost effective", "Full control"],
          "cons": ["Custom NL2SQL", "70 to 75 percent accuracy", "High maintenance"]
        },
        "Balanced": {
          "tools": "BigQuery with Vertex AI Gemini and Looker",
          "deployment": "Fully managed GCP with BI",
          "base_effort_days": 58,
          "roles": {
            "ML Engineer": 28,
            "Backend Developer": 16,
            "Data Engineer": 14
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1400,
          "complexity": "Complex",
          "pros": ["Native integration", "80 to 85 percent accuracy", "Enterprise dashboards"],
          "cons": ["Looker licensing separate", "Semantic layer setup"]
        },
        "Best-in-Class": {
          "tools": "BigQuery with Gemini Pro and Looker and BI Engine",
          "deployment": "Fully managed with acceleration",
          "base_effort_days": 72,
          "roles": {
            "ML Engineer": 36,
            "Backend Developer": 20,
            "Data Engineer": 16
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 2200,
          "complexity": "Complex",
          "pros": ["Best accuracy 85 to 90 percent", "Fastest deployment", "Native features"],
          "cons": ["Highest cost", "Looker licensing separate"]
        }
      },
      "dependencies": [12, 18, 28],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "BI queries represent 5 to 10 percent of GenAI requests"
    },
    {
      "id": 27,
      "name": "Knowledge Graph",
      "capability_type": "Target",
      "domain": "Graph Analytics",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Graph database for entities and relationships enabling advanced reasoning",
      "key_features": [
        "Entity relationship storage",
        "Ontology management",
        "Graph traversal",
        "Provenance tracking"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Spanner Graph with BigQuery",
          "deployment": "GCP native",
          "base_effort_days": 45,
          "roles": {
            "ML Engineer": 22,
            "Data Engineer": 18,
            "Platform Engineer": 5
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1400,
          "complexity": "Complex",
          "pros": ["GCP native", "No licensing", "SQL compatible"],
          "cons": ["Less mature graph features"]
        },
        "Balanced": {
          "tools": "Spanner Graph with BigQuery and Vertex AI",
          "deployment": "Managed GCP with ML",
          "base_effort_days": 60,
          "roles": {
            "ML Engineer": 30,
            "Data Engineer": 24,
            "Platform Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1800,
          "complexity": "Complex",
          "pros": ["GCP native", "Good integration", "Enterprise SLA"],
          "cons": ["Graph query limitations"]
        },
        "Best-in-Class": {
          "tools": "Spanner Graph Enterprise with full optimization",
          "deployment": "Fully managed GCP enterprise",
          "base_effort_days": 78,
          "roles": {
            "ML Engineer": 38,
            "Data Engineer": 32,
            "Platform Engineer": 8
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 2800,
          "complexity": "Complex",
          "pros": ["Fully approved GCP stack", "SQL interface", "Enterprise SLA"],
          "cons": ["Highest infra cost"]
        }
      },
      "dependencies": [],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Year 2 500K nodes and 2M edges"
    },
    {
      "id": 28,
      "name": "ML AutoML Platform",
      "capability_type": "Target",
      "domain": "Data Science",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Platform for traditional ML and AutoML capabilities",
      "key_features": [
        "AutoML training",
        "Custom model development",
        "Feature engineering",
        "Model registry"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Vertex AI AutoML with Workbench",
          "deployment": "Managed minimal",
          "base_effort_days": 30,
          "roles": {
            "ML Engineer": 18,
            "Data Engineer": 8,
            "MLOps Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1000,
          "complexity": "Simple",
          "pros": ["Quick setup", "AutoML capabilities"],
          "cons": ["Limited customization"]
        },
        "Balanced": {
          "tools": "Vertex AI AutoML with Workbench and Feature Store",
          "deployment": "Fully managed GCP",
          "base_effort_days": 42,
          "roles": {
            "ML Engineer": 26,
            "Data Engineer": 12,
            "MLOps Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1500,
          "complexity": "Medium",
          "pros": ["Native GCP", "AutoML capabilities", "Integrated tools"],
          "cons": ["Training costs", "Some limitations vs custom"]
        },
        "Best-in-Class": {
          "tools": "Vertex AI with Custom ML platform",
          "deployment": "Enterprise ML platform",
          "base_effort_days": 58,
          "roles": {
            "ML Engineer": 36,
            "Data Engineer": 16,
            "MLOps Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 2200,
          "complexity": "Complex",
          "pros": ["Full flexibility", "Best tooling"],
          "cons": ["Higher effort", "More complexity"]
        }
      },
      "dependencies": [],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Training costs scale with compute"
    },
    {
      "id": 29,
      "name": "Evaluation Framework",
      "capability_type": "Target",
      "domain": "Data Science",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Comprehensive model evaluation and benchmarking framework",
      "key_features": [
        "Multi-metric evaluation",
        "A/B testing",
        "Statistical significance",
        "Regression testing"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Vertex AI Experiments with BigQuery",
          "deployment": "Managed minimal",
          "base_effort_days": 22,
          "roles": {
            "ML Engineer": 14,
            "MLOps Engineer": 6,
            "QA/Test Engineer": 2
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 300,
          "complexity": "Simple",
          "pros": ["Low cost", "Basic coverage"],
          "cons": ["Limited metrics", "Manual benchmarks"]
        },
        "Balanced": {
          "tools": "Vertex AI Experiments with Custom metrics and BigQuery",
          "deployment": "Managed with custom extensions",
          "base_effort_days": 32,
          "roles": {
            "ML Engineer": 20,
            "MLOps Engineer": 9,
            "QA/Test Engineer": 3
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500,
          "complexity": "Medium",
          "pros": ["Native experiments", "Good visualization", "CI/CD integration"],
          "cons": ["Custom metrics needed", "Benchmark curation"]
        },
        "Best-in-Class": {
          "tools": "Vertex AI with Advanced evaluation and Custom ML",
          "deployment": "Enterprise with ML",
          "base_effort_days": 45,
          "roles": {
            "ML Engineer": 28,
            "MLOps Engineer": 13,
            "QA/Test Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 700,
          "complexity": "Complex",
          "pros": ["Best coverage", "Predictive quality"],
          "cons": ["Higher effort"]
        }
      },
      "dependencies": [28],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Evaluation frequency continuous for deployed models"
    },
    {
      "id": 30,
      "name": "Model Fine-tuning LLM",
      "capability_type": "Target",
      "domain": "Data Science",
      "phase": "Phase 2",
      "period": "Q3-Q4 26",
      "description": "Pipeline for supervised fine-tuning of LLMs for domain specialization",
      "key_features": [
        "Supervised fine-tuning",
        "Training data management",
        "Hyperparameter optimization",
        "Model evaluation"
      ],
      "implementations": {
        "Cheapest": {
          "tools": "Vertex AI Training with Custom scripts",
          "deployment": "Managed training custom code",
          "base_effort_days": 48,
          "roles": {
            "ML Engineer": 32,
            "MLOps Engineer": 12,
            "Data Engineer": 4
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 2500,
          "complexity": "Complex",
          "pros": ["Full control", "Cost effective for small models"],
          "cons": ["High GPU costs", "Custom evaluation needed"]
        },
        "Balanced": {
          "tools": "Vertex AI Model Tuning with Pipelines",
          "deployment": "Fully managed tuning service",
          "base_effort_days": 62,
          "roles": {
            "ML Engineer": 40,
            "MLOps Engineer": 16,
            "Data Engineer": 6
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 4000,
          "complexity": "Complex",
          "pros": ["Native GCP", "Managed infrastructure", "Built-in evaluation"],
          "cons": ["High GPU costs", "Limited model architectures"]
        },
        "Best-in-Class": {
          "tools": "Vertex AI Model Tuning Enterprise with AutoML",
          "deployment": "Fully managed with optimization",
          "base_effort_days": 78,
          "roles": {
            "ML Engineer": 50,
            "MLOps Engineer": 20,
            "Data Engineer": 8
          },
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 6000,
          "complexity": "Complex",
          "pros": ["Best automation", "Enterprise support", "Fastest iteration"],
          "cons": ["Highest cost", "Premium compute required"]
        }
      },
      "dependencies": [28, 25],
      "tech_gaps": [],
      "oss_recommendations": [],
      "scaling_notes": "Training requires 10 to 50 GPU hours per run"
    }
  ],
  "_metadata": {
    "last_modified": "2025-01-15T10:00:00.000000",
    "profile_name": "GenAI Platform - MVP and Target Phases",
    "description": "Estimation profile with Phase 1 (Required for MVP) and Phase 2 (Not Required for MVP) capabilities",
    "selected_capabilities": [
      {"id": 1, "name": "Cleansing and Filtering", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 2, "name": "Metadata Tagging Framework", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 3, "name": "NLP Processing and Entity Extraction", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 4, "name": "Semantic Chunking", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 5, "name": "PII Redaction", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 6, "name": "Vector Store MVP", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 7, "name": "Embedding Service", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 8, "name": "Prompt Caching", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 9, "name": "RAG Orchestration Framework", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 10, "name": "Agentic AI Framework", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 11, "name": "Tools Integration", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 12, "name": "Semantic Data Layer AtScale", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 13, "name": "Ops Model", "included": true, "capability_type": "MVP", "implementation_option": "Balanced"},
      {"id": 14, "name": "Multimodal Content Ingestion", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 15, "name": "New Data Sources Integration", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 16, "name": "Vector Store Target", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 17, "name": "Reranker", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 18, "name": "GraphRAG", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 19, "name": "Model Selection Gateway", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 20, "name": "Agent Memory", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 21, "name": "Virtualization Starburst", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 22, "name": "Sky Data Marketplace", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 23, "name": "Prompt Catalog", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 24, "name": "Agent Catalog", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 25, "name": "Feature Model Store", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 26, "name": "Conversational BI and Text2SQL", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 27, "name": "Knowledge Graph", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 28, "name": "ML AutoML Platform", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 29, "name": "Evaluation Framework", "included": true, "capability_type": "Target", "implementation_option": "Balanced"},
      {"id": 30, "name": "Model Fine-tuning LLM", "included": true, "capability_type": "Target", "implementation_option": "Balanced"}
    ],
    "phases_included": {
      "Phase 1": true,
      "Phase 2": true
    },
    "cost_types_included": {
      "delivery": true,
      "licensing": true,
      "infrastructure": true,
      "llm_api": true,
      "support_maintenance": true
    },
    "phase_summary": {
      "Phase 1": {
        "name": "Required for MVP",
        "capabilities": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13],
        "description": "Core GenAI platform capabilities required for minimum viable product delivery"
      },
      "Phase 2": {
        "name": "Not Required for MVP",
        "capabilities": [14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30],
        "description": "Advanced capabilities for platform enhancement and expansion post-MVP"
      }
    }
  }
}
