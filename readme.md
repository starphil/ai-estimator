{
  "_metadata": {
    "version": "4.3",
    "platform": "Sky GenAI Platform",
    "description": "Risk-based estimation for Sky GenAI Platform - MVP, Target, and Use Case Delivery Phases - Enterprise-Ready OSS-First on Cloud Run",
    "last_updated": "2025-01-15",
    "profile_name": "Sky GenAI Platform - Enterprise OSS-First Cloud Run",
    "rate_card_version": "2025-01",
    "design_principles": [
      "Prefer enterprise-ready OSS components deployable to Cloud Run",
      "Re-use existing Neo4j Enterprise licenses",
      "Avoid new managed service licensing where practical",
      "Containerized deployments for portability",
      "Production-grade reliability and support"
    ],
    "existing_licenses": {
      "neo4j": "Enterprise (existing license)",
      "power_bi": "Existing deployment",
      "tableau": "Existing deployment"
    },
    "phases_summary": {
      "Phase 1": "MVP - Core platform capabilities",
      "Phase 2": "Target - Advanced features and enhancements",
      "Phase 3": "Use Case Delivery - Production deployments"
    }
  },
  "roles": {
    "Head of Engineering": {"day_rate": 712.50},
    "Programme Manager": {"day_rate": 547.50},
    "Delivery Manager": {"day_rate": 547.50},
    "Technical Analyst": {"day_rate": 650.00},
    "Principal Engineer": {"day_rate": 525.00},
    "Developer": {"day_rate": 400.00},
    "Platform Engineer": {"day_rate": 412.50},
    "Scrum Master": {"day_rate": 405.00},
    "Senior Architect": {"day_rate": 622.50},
    "Architect": {"day_rate": 622.50},
    "AI Governance Lead": {"day_rate": 525.00},
    "Ops Resource": {"day_rate": 450.00},
    "Product Owner": {"day_rate": 525.00},
    "Data Scientist Lead": {"day_rate": 585.00},
    "Senior Data Scientist": {"day_rate": 435.00},
    "Data Scientist": {"day_rate": 315.00},
    "Senior ML Engineer": {"day_rate": 413.00}
  },
  "pricing_rules": {
    "risk_multipliers": {
      "Low Level of Risk": 1.0,
      "Average Level of Risk": 1.5,
      "High Level of Risk": 2.0
    }
  },
  "capabilities": [
    {
      "id": 1,
      "name": "Cleansing and Filtering",
      "domain": "Data Ingestion",
      "phase": "Phase 1",
      "description": "Data cleansing and filtering patterns for ingestion pipelines",
      "implementations": {
        "low_risk": {
          "tools": "dbt Core + Great Expectations + Python scripts",
          "deployment": "Cloud Run Jobs + Cloud SQL",
          "base_effort_days": 80,
          "roles": {"Senior Data Scientist": 25, "Data Scientist": 35, "Platform Engineer": 15, "Technical Analyst": 5},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 250
        },
        "average_risk": {
          "tools": "Apache Beam + Great Expectations + dbt",
          "deployment": "Cloud Run Jobs with Pub/Sub triggers",
          "base_effort_days": 100,
          "roles": {"Senior Data Scientist": 32, "Data Scientist": 42, "Platform Engineer": 18, "Technical Analyst": 8},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350
        },
        "high_risk": {
          "tools": "Apache Spark + Great Expectations + Airflow",
          "deployment": "Cloud Run Jobs + GKE Spark Operator",
          "base_effort_days": 120,
          "roles": {"Senior Data Scientist": 40, "Data Scientist": 50, "Platform Engineer": 22, "Technical Analyst": 8},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500
        }
      }
    },
    {
      "id": 2,
      "name": "Metadata Tagging Framework",
      "domain": "Data Ingestion",
      "phase": "Phase 1",
      "description": "Metadata tagging standards and automation for structured and unstructured data",
      "implementations": {
        "low_risk": {
          "tools": "OpenMetadata + Custom Python taggers",
          "deployment": "OpenMetadata on Cloud Run",
          "base_effort_days": 30,
          "roles": {"Senior Data Scientist": 11, "Data Scientist": 11, "Senior Architect": 8},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 200
        },
        "average_risk": {
          "tools": "OpenMetadata + ML-based taggers + spaCy",
          "deployment": "Cloud Run with ML classification",
          "base_effort_days": 38,
          "roles": {"Senior Data Scientist": 14, "Data Scientist": 14, "Senior Architect": 10},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 300
        },
        "high_risk": {
          "tools": "DataHub + ML taggers + LLM-based classification",
          "deployment": "DataHub on GKE + Cloud Run services",
          "base_effort_days": 48,
          "roles": {"Senior Data Scientist": 18, "Data Scientist": 18, "Senior Architect": 12},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 400
        }
      }
    },
    {
      "id": 3,
      "name": "PII Redaction",
      "domain": "Data Ingestion",
      "phase": "Phase 1",
      "description": "PII detection and redaction service for GDPR compliance",
      "implementations": {
        "low_risk": {
          "tools": "Presidio + spaCy + Custom detectors",
          "deployment": "Cloud Run with Presidio API",
          "base_effort_days": 85,
          "roles": {"Senior Data Scientist": 32, "Data Scientist": 27, "AI Governance Lead": 18, "Platform Engineer": 8},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 250
        },
        "average_risk": {
          "tools": "Presidio + spaCy + LLM-based detection fallback",
          "deployment": "Cloud Run with LLM fallback",
          "base_effort_days": 105,
          "roles": {"Senior Data Scientist": 40, "Data Scientist": 33, "AI Governance Lead": 23, "Platform Engineer": 9},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 400
        },
        "high_risk": {
          "tools": "Presidio + spaCy + Fine-tuned NER models",
          "deployment": "Cloud Run + GKE for model serving",
          "base_effort_days": 125,
          "roles": {"Senior Data Scientist": 48, "Data Scientist": 40, "AI Governance Lead": 27, "Platform Engineer": 10},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 550
        }
      }
    },
    {
      "id": 4,
      "name": "Semantic Chunking",
      "domain": "Data Ingestion",
      "phase": "Phase 1",
      "description": "Intelligent semantic chunking framework for RAG optimization",
      "implementations": {
        "low_risk": {
          "tools": "LangChain text splitters + sentence-transformers",
          "deployment": "Cloud Run chunking service",
          "base_effort_days": 30,
          "roles": {"Senior Data Scientist": 13, "Data Scientist": 11, "Developer": 6},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 180
        },
        "average_risk": {
          "tools": "LangChain + LlamaIndex semantic chunking",
          "deployment": "Cloud Run with LangChain and LlamaIndex",
          "base_effort_days": 38,
          "roles": {"Senior Data Scientist": 16, "Data Scientist": 14, "Developer": 8},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 250
        },
        "high_risk": {
          "tools": "LangChain + LlamaIndex + custom semantic models",
          "deployment": "Cloud Run with model serving",
          "base_effort_days": 45,
          "roles": {"Senior Data Scientist": 19, "Data Scientist": 17, "Developer": 9},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350
        }
      }
    },
    {
      "id": 5,
      "name": "NLP Processing and Entity Extraction",
      "domain": "Data Ingestion",
      "phase": "Phase 1",
      "description": "Text extraction, language detection, preprocessing, and entity extraction",
      "implementations": {
        "low_risk": {
          "tools": "spaCy + langdetect + NLTK",
          "deployment": "Cloud Run NLP service",
          "base_effort_days": 30,
          "roles": {"Senior Data Scientist": 13, "Data Scientist": 11, "Developer": 6},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 180
        },
        "average_risk": {
          "tools": "spaCy + Hugging Face Transformers + FastAPI",
          "deployment": "Cloud Run with model caching",
          "base_effort_days": 38,
          "roles": {"Senior Data Scientist": 16, "Data Scientist": 14, "Developer": 8},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 300
        },
        "high_risk": {
          "tools": "spaCy + Fine-tuned BERT/RoBERTa + Unstructured.io",
          "deployment": "Cloud Run + GKE for GPU inference",
          "base_effort_days": 45,
          "roles": {"Senior Data Scientist": 19, "Data Scientist": 17, "Developer": 9},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 450
        }
      }
    },
    {
      "id": 6,
      "name": "Vector Store MVP",
      "domain": "Vectorization",
      "phase": "Phase 1",
      "description": "Production vector database for semantic search. Options include pgVector, Qdrant, or Neo4j Vector (existing license)",
      "implementations": {
        "low_risk": {
          "tools": "pgVector on Cloud SQL PostgreSQL",
          "deployment": "Cloud SQL with vector extension",
          "base_effort_days": 85,
          "roles": {"Senior Data Scientist": 32, "Data Scientist": 32, "Platform Engineer": 16, "Senior Architect": 5},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 450
        },
        "average_risk": {
          "tools": "Qdrant or Neo4j Vector (existing license)",
          "deployment": "Cloud Run (Qdrant) or GKE (Neo4j)",
          "base_effort_days": 105,
          "roles": {"Senior Data Scientist": 40, "Data Scientist": 40, "Platform Engineer": 19, "Senior Architect": 6},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 600
        },
        "high_risk": {
          "tools": "Weaviate Enterprise or Milvus",
          "deployment": "GKE for stateful workloads",
          "base_effort_days": 125,
          "roles": {"Senior Data Scientist": 48, "Data Scientist": 48, "Platform Engineer": 23, "Senior Architect": 6},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 800
        }
      }
    },
    {
      "id": 7,
      "name": "Embedding Service",
      "domain": "Vectorization",
      "phase": "Phase 1",
      "description": "High performance embedding generation service",
      "implementations": {
        "low_risk": {
          "tools": "sentence-transformers + FastAPI + Redis cache",
          "deployment": "Cloud Run embedding service",
          "base_effort_days": 85,
          "roles": {"Senior Data Scientist": 34, "Data Scientist": 30, "Platform Engineer": 16, "Developer": 5},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350
        },
        "average_risk": {
          "tools": "LangChain embeddings + TEI + Dragonfly cache",
          "deployment": "Cloud Run with LangChain abstraction",
          "base_effort_days": 105,
          "roles": {"Senior Data Scientist": 42, "Data Scientist": 40, "Platform Engineer": 18, "Developer": 5},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 450
        },
        "high_risk": {
          "tools": "TEI (Text Embeddings Inference) + GPU + Redis Enterprise",
          "deployment": "Cloud Run GPU or GKE for inference",
          "base_effort_days": 125,
          "roles": {"Senior Data Scientist": 50, "Data Scientist": 48, "Platform Engineer": 20, "Developer": 7},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 700
        }
      }
    },
    {
      "id": 8,
      "name": "Prompt Caching",
      "domain": "Vectorization",
      "phase": "Phase 1",
      "description": "Multi-tier caching for LLM responses (up to 75% token savings)",
      "implementations": {
        "low_risk": {
          "tools": "Redis + custom cache layer",
          "deployment": "Cloud Run with Redis",
          "base_effort_days": 85,
          "roles": {"Senior Data Scientist": 32, "Data Scientist": 32, "Platform Engineer": 16, "Developer": 5},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 250
        },
        "average_risk": {
          "tools": "GPTCache + Redis + FAISS",
          "deployment": "Cloud Run with semantic caching",
          "base_effort_days": 105,
          "roles": {"Senior Data Scientist": 40, "Data Scientist": 40, "Platform Engineer": 18, "Developer": 7},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350
        },
        "high_risk": {
          "tools": "LangChain caching + GPTCache + Redis Enterprise",
          "deployment": "Cloud Run with distributed cache",
          "base_effort_days": 125,
          "roles": {"Senior Data Scientist": 48, "Data Scientist": 48, "Platform Engineer": 22, "Developer": 7},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500
        }
      }
    },
    {
      "id": 9,
      "name": "RAG Orchestration Framework",
      "domain": "Orchestration",
      "phase": "Phase 1",
      "description": "End-to-end retrieval augmented generation pipeline using LangChain",
      "implementations": {
        "low_risk": {
          "tools": "LangChain + LCEL + FastAPI",
          "deployment": "Cloud Run with LangChain",
          "base_effort_days": 30,
          "roles": {"Senior Data Scientist": 11, "Data Scientist": 11, "Developer": 5, "Platform Engineer": 3},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350
        },
        "average_risk": {
          "tools": "LangChain + LlamaIndex + FastAPI",
          "deployment": "Cloud Run with both frameworks",
          "base_effort_days": 38,
          "roles": {"Senior Data Scientist": 14, "Data Scientist": 14, "Developer": 6, "Platform Engineer": 4},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 450
        },
        "high_risk": {
          "tools": "LangChain + Custom RAG pipeline + Advanced retrieval",
          "deployment": "Cloud Run with custom orchestration",
          "base_effort_days": 45,
          "roles": {"Senior Data Scientist": 17, "Data Scientist": 17, "Developer": 7, "Platform Engineer": 4},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 550
        }
      }
    },
    {
      "id": 10,
      "name": "Agentic AI Framework",
      "domain": "Agentic AI",
      "phase": "Phase 1",
      "description": "Framework for building AI agents with tool use and planning using LangGraph",
      "implementations": {
        "low_risk": {
          "tools": "CrewAI + Custom tools",
          "deployment": "Cloud Run with CrewAI",
          "base_effort_days": 150,
          "roles": {"Senior Data Scientist": 60, "Data Scientist": 53, "Developer": 23, "Platform Engineer": 9, "AI Governance Lead": 5},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 450
        },
        "average_risk": {
          "tools": "LangGraph + LangChain",
          "deployment": "Cloud Run with LangGraph",
          "base_effort_days": 185,
          "roles": {"Senior Data Scientist": 74, "Data Scientist": 66, "Developer": 29, "Platform Engineer": 11, "AI Governance Lead": 5},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 550
        },
        "high_risk": {
          "tools": "LangGraph + AutoGen + Custom orchestration",
          "deployment": "Cloud Run + GKE for complex workflows",
          "base_effort_days": 220,
          "roles": {"Senior Data Scientist": 90, "Data Scientist": 78, "Developer": 33, "Platform Engineer": 14, "AI Governance Lead": 5},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 750
        }
      }
    },
    {
      "id": 11,
      "name": "Tools Integration",
      "domain": "Agentic AI",
      "phase": "Phase 1",
      "description": "Integration framework for agent tools with access guardrails",
      "implementations": {
        "low_risk": {
          "tools": "LangChain tools + OpenAPI specs",
          "deployment": "Cloud Run with tool services",
          "base_effort_days": 150,
          "roles": {"Senior Data Scientist": 45, "Developer": 66, "Platform Engineer": 28, "Senior Architect": 11},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 300
        },
        "average_risk": {
          "tools": "LangChain tools + Custom registry + MCP exploration",
          "deployment": "Cloud Run with tool registry",
          "base_effort_days": 185,
          "roles": {"Senior Data Scientist": 55, "Developer": 83, "Platform Engineer": 34, "Senior Architect": 13},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 400
        },
        "high_risk": {
          "tools": "Custom tool framework + Kong gateway",
          "deployment": "Cloud Run + Kong API gateway",
          "base_effort_days": 220,
          "roles": {"Senior Data Scientist": 66, "Developer": 99, "Platform Engineer": 40, "Senior Architect": 15},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 550
        }
      }
    },
    {
      "id": 12,
      "name": "Semantic Data Layer",
      "domain": "Semantic Layer",
      "phase": "Phase 1",
      "description": "Configure semantic layer for BI and analytics linked to GenAI",
      "implementations": {
        "low_risk": {
          "tools": "dbt semantic layer + MetricFlow",
          "deployment": "dbt Cloud or self-hosted + Cloud Run API",
          "base_effort_days": 300,
          "roles": {"Senior Data Scientist": 95, "Data Scientist": 95, "Senior Architect": 75, "Developer": 35},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 250
        },
        "average_risk": {
          "tools": "Cube.js Enterprise + BigQuery",
          "deployment": "Cloud Run with Cube.js",
          "base_effort_days": 370,
          "roles": {"Senior Data Scientist": 122, "Data Scientist": 122, "Senior Architect": 93, "Developer": 33},
          "annual_license_gbp": 15000,
          "base_monthly_infra_gbp": 400
        },
        "high_risk": {
          "tools": "dbt Cloud Enterprise + Cube.js + Custom API layer",
          "deployment": "Cloud Run with full stack",
          "base_effort_days": 440,
          "roles": {"Senior Data Scientist": 148, "Data Scientist": 148, "Senior Architect": 110, "Developer": 34},
          "annual_license_gbp": 25000,
          "base_monthly_infra_gbp": 500
        }
      }
    },
    {
      "id": 13,
      "name": "Ops Model",
      "domain": "GenAI Ops",
      "phase": "Phase 1",
      "description": "Operations model including logging, security, RAI, budget control",
      "implementations": {
        "low_risk": {
          "tools": "Langfuse + OpenTelemetry + Prometheus + Grafana",
          "deployment": "Cloud Run with observability stack",
          "base_effort_days": 85,
          "roles": {"Platform Engineer": 37, "AI Governance Lead": 23, "Ops Resource": 16, "Senior Architect": 9},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350
        },
        "average_risk": {
          "tools": "Langfuse Enterprise + Grafana Cloud + Custom RAI",
          "deployment": "Cloud Run with enterprise observability",
          "base_effort_days": 105,
          "roles": {"Platform Engineer": 45, "AI Governance Lead": 28, "Ops Resource": 21, "Senior Architect": 11},
          "annual_license_gbp": 12000,
          "base_monthly_infra_gbp": 600
        },
        "high_risk": {
          "tools": "Langfuse Enterprise + Guardrails AI + Custom policy engine",
          "deployment": "Cloud Run + GKE for policy engine",
          "base_effort_days": 125,
          "roles": {"Platform Engineer": 53, "AI Governance Lead": 33, "Ops Resource": 26, "Senior Architect": 13},
          "annual_license_gbp": 18000,
          "base_monthly_infra_gbp": 750
        }
      }
    },
    {
      "id": 14,
      "name": "BI Chatbot MVP",
      "domain": "Conversational Tooling",
      "phase": "Phase 1",
      "description": "PoC conversational interface for existing Power BI and Tableau",
      "implementations": {
        "low_risk": {
          "tools": "LangChain + Power BI REST API + Tableau REST API",
          "deployment": "Cloud Run chatbot service",
          "base_effort_days": 65,
          "roles": {"Senior Data Scientist": 22, "Data Scientist": 20, "Developer": 16, "Platform Engineer": 7},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 250
        },
        "average_risk": {
          "tools": "LangChain + RAG for BI metadata + Power BI/Tableau APIs",
          "deployment": "Cloud Run with BI metadata index",
          "base_effort_days": 85,
          "roles": {"Senior Data Scientist": 30, "Data Scientist": 27, "Developer": 19, "Platform Engineer": 9},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350
        },
        "high_risk": {
          "tools": "LangChain + Agentic workflow + Power BI/Tableau APIs",
          "deployment": "Cloud Run with agent orchestration",
          "base_effort_days": 105,
          "roles": {"Senior Data Scientist": 37, "Data Scientist": 34, "Developer": 23, "Platform Engineer": 11},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 450
        }
      }
    },
    {
      "id": 15,
      "name": "Multimodal Content Ingestion",
      "domain": "Data Ingestion",
      "phase": "Phase 2",
      "description": "Enterprise document processing for PDF, DOCX, HTML, images",
      "implementations": {
        "low_risk": {
          "tools": "Unstructured.io + Apache Tika",
          "deployment": "Cloud Run document processing",
          "base_effort_days": 85,
          "roles": {"Senior Data Scientist": 32, "Data Scientist": 32, "Platform Engineer": 16, "Developer": 5},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 400
        },
        "average_risk": {
          "tools": "Unstructured.io Enterprise + LangChain document loaders",
          "deployment": "Cloud Run with enterprise processing",
          "base_effort_days": 105,
          "roles": {"Senior Data Scientist": 40, "Data Scientist": 40, "Platform Engineer": 19, "Developer": 6},
          "annual_license_gbp": 15000,
          "base_monthly_infra_gbp": 600
        },
        "high_risk": {
          "tools": "Unstructured.io Enterprise + Docling + Custom processors",
          "deployment": "Cloud Run + GKE for heavy processing",
          "base_effort_days": 125,
          "roles": {"Senior Data Scientist": 48, "Data Scientist": 48, "Platform Engineer": 22, "Developer": 7},
          "annual_license_gbp": 20000,
          "base_monthly_infra_gbp": 900
        }
      }
    },
    {
      "id": 16,
      "name": "New Data Sources Integration",
      "domain": "Data Ingestion",
      "phase": "Phase 2",
      "description": "Connect new data sources for GenAI platform expansion",
      "implementations": {
        "low_risk": {
          "tools": "Apache Airflow + Custom connectors",
          "deployment": "Cloud Composer or self-managed Airflow",
          "base_effort_days": 85,
          "roles": {"Senior Data Scientist": 34, "Platform Engineer": 34, "AI Governance Lead": 17},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350
        },
        "average_risk": {
          "tools": "Cloud Composer + Airbyte + OpenMetadata",
          "deployment": "Managed Airflow with OSS connectors",
          "base_effort_days": 105,
          "roles": {"Senior Data Scientist": 42, "Platform Engineer": 42, "AI Governance Lead": 21},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 550
        },
        "high_risk": {
          "tools": "Cloud Composer + Airbyte Enterprise + dbt + OpenMetadata",
          "deployment": "Full enterprise data platform",
          "base_effort_days": 125,
          "roles": {"Senior Data Scientist": 50, "Platform Engineer": 50, "AI Governance Lead": 25},
          "annual_license_gbp": 20000,
          "base_monthly_infra_gbp": 750
        }
      }
    },
    {
      "id": 17,
      "name": "Vector Store Target",
      "domain": "Vectorization",
      "phase": "Phase 2",
      "description": "Enhanced vector store with advanced features. Uses existing Neo4j license or enterprise vector options",
      "implementations": {
        "low_risk": {
          "tools": "Neo4j Vector (existing license)",
          "deployment": "GKE with Neo4j Enterprise",
          "base_effort_days": 85,
          "roles": {"Senior Data Scientist": 34, "Data Scientist": 32, "Platform Engineer": 19},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 600
        },
        "average_risk": {
          "tools": "Qdrant Enterprise or Weaviate Enterprise",
          "deployment": "GKE with enterprise vector DB",
          "base_effort_days": 105,
          "roles": {"Senior Data Scientist": 42, "Data Scientist": 40, "Platform Engineer": 23},
          "annual_license_gbp": 25000,
          "base_monthly_infra_gbp": 900
        },
        "high_risk": {
          "tools": "Milvus Enterprise (Zilliz Cloud) or Pinecone",
          "deployment": "Managed enterprise service",
          "base_effort_days": 125,
          "roles": {"Senior Data Scientist": 50, "Data Scientist": 48, "Platform Engineer": 27},
          "annual_license_gbp": 50000,
          "base_monthly_infra_gbp": 1200
        }
      }
    },
    {
      "id": 18,
      "name": "Reranker",
      "domain": "Orchestration",
      "phase": "Phase 2",
      "description": "Advanced reranking using cross-encoders for improved retrieval",
      "implementations": {
        "low_risk": {
          "tools": "sentence-transformers cross-encoders",
          "deployment": "Cloud Run reranker service",
          "base_effort_days": 30,
          "roles": {"Senior Data Scientist": 13, "Platform Engineer": 11, "Developer": 6},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350
        },
        "average_risk": {
          "tools": "Cohere Rerank API + LangChain",
          "deployment": "Cloud Run with Cohere API",
          "base_effort_days": 38,
          "roles": {"Senior Data Scientist": 16, "Platform Engineer": 13, "Developer": 9},
          "annual_license_gbp": 8000,
          "base_monthly_infra_gbp": 200
        },
        "high_risk": {
          "tools": "Custom reranker + Cohere fallback + LLM-as-judge",
          "deployment": "Cloud Run with multi-tier reranking",
          "base_effort_days": 45,
          "roles": {"Senior Data Scientist": 19, "Platform Engineer": 16, "Developer": 10},
          "annual_license_gbp": 12000,
          "base_monthly_infra_gbp": 500
        }
      }
    },
    {
      "id": 19,
      "name": "GraphRAG",
      "domain": "Graph Analytics",
      "phase": "Phase 2",
      "description": "Unified retrieval combining vector search with knowledge graph using existing Neo4j license",
      "implementations": {
        "low_risk": {
          "tools": "Neo4j Enterprise (existing license) + LlamaIndex GraphRAG",
          "deployment": "GKE with existing Neo4j Enterprise",
          "base_effort_days": 150,
          "roles": {"Senior Data Scientist": 60, "Data Scientist": 55, "Platform Engineer": 25, "Senior Architect": 10},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 700
        },
        "average_risk": {
          "tools": "Neo4j Enterprise + LangChain GraphRAG + Custom traversal",
          "deployment": "GKE with advanced Neo4j configuration",
          "base_effort_days": 185,
          "roles": {"Senior Data Scientist": 74, "Data Scientist": 68, "Platform Engineer": 30, "Senior Architect": 13},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 900
        },
        "high_risk": {
          "tools": "Neo4j Enterprise + Custom GraphRAG + ML embeddings",
          "deployment": "GKE with full GraphRAG stack",
          "base_effort_days": 220,
          "roles": {"Senior Data Scientist": 90, "Data Scientist": 82, "Platform Engineer": 34, "Senior Architect": 14},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1200
        }
      }
    },
    {
      "id": 20,
      "name": "Model Selection Gateway",
      "domain": "Orchestration",
      "phase": "Phase 2",
      "description": "Unified gateway for multi-model LLM access with intelligent routing",
      "implementations": {
        "low_risk": {
          "tools": "LiteLLM + FastAPI",
          "deployment": "Cloud Run gateway service",
          "base_effort_days": 85,
          "roles": {"Senior Data Scientist": 34, "Developer": 34, "Platform Engineer": 17},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 300
        },
        "average_risk": {
          "tools": "LiteLLM Enterprise + LangChain + Custom routing",
          "deployment": "Cloud Run with enterprise routing",
          "base_effort_days": 105,
          "roles": {"Senior Data Scientist": 42, "Developer": 42, "Platform Engineer": 21},
          "annual_license_gbp": 15000,
          "base_monthly_infra_gbp": 400
        },
        "high_risk": {
          "tools": "Kong Enterprise + LiteLLM + Custom analytics",
          "deployment": "Cloud Run + Kong Enterprise gateway",
          "base_effort_days": 125,
          "roles": {"Senior Data Scientist": 50, "Developer": 50, "Platform Engineer": 25},
          "annual_license_gbp": 35000,
          "base_monthly_infra_gbp": 600
        }
      }
    },
    {
      "id": 21,
      "name": "Agent Memory",
      "domain": "Agentic AI",
      "phase": "Phase 2",
      "description": "Persistent memory systems for agent context and learning",
      "implementations": {
        "low_risk": {
          "tools": "LangGraph memory + Redis",
          "deployment": "Cloud Run memory service",
          "base_effort_days": 30,
          "roles": {"Senior Data Scientist": 11, "Developer": 11, "Platform Engineer": 8},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 250
        },
        "average_risk": {
          "tools": "LangGraph memory + Mem0 + Redis Enterprise",
          "deployment": "Cloud Run with enterprise memory",
          "base_effort_days": 38,
          "roles": {"Senior Data Scientist": 14, "Developer": 14, "Platform Engineer": 10},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 350
        },
        "high_risk": {
          "tools": "Custom memory + Neo4j (existing license) + Redis Enterprise",
          "deployment": "Cloud Run with graph-based memory",
          "base_effort_days": 45,
          "roles": {"Senior Data Scientist": 17, "Developer": 17, "Platform Engineer": 11},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500
        }
      }
    },
    {
      "id": 22,
      "name": "Knowledge Graph",
      "domain": "Graph Analytics",
      "phase": "Phase 2",
      "description": "Graph database using existing Neo4j Enterprise license",
      "implementations": {
        "low_risk": {
          "tools": "Neo4j Enterprise (existing license) + Custom ontology",
          "deployment": "GKE with Neo4j Enterprise",
          "base_effort_days": 150,
          "roles": {"Senior Data Scientist": 60, "Data Scientist": 55, "Platform Engineer": 25, "Senior Architect": 10},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500
        },
        "average_risk": {
          "tools": "Neo4j Enterprise + Graph Data Science library",
          "deployment": "GKE with GDS plugin",
          "base_effort_days": 185,
          "roles": {"Senior Data Scientist": 74, "Data Scientist": 68, "Platform Engineer": 30, "Senior Architect": 13},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 700
        },
        "high_risk": {
          "tools": "Neo4j Enterprise + GDS + Custom sharding",
          "deployment": "GKE with clustered Neo4j",
          "base_effort_days": 220,
          "roles": {"Senior Data Scientist": 90, "Data Scientist": 82, "Platform Engineer": 34, "Senior Architect": 14},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1000
        }
      }
    },
    {
      "id": 23,
      "name": "Conversational BI and Text2SQL",
      "domain": "Conversational Tooling",
      "phase": "Phase 2",
      "description": "Natural language interface with automatic SQL generation",
      "implementations": {
        "low_risk": {
          "tools": "Vanna.ai + BigQuery + LangChain",
          "deployment": "Cloud Run Text2SQL service",
          "base_effort_days": 150,
          "roles": {"Senior Data Scientist": 60, "Data Scientist": 55, "Developer": 25, "Senior Architect": 10},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 450
        },
        "average_risk": {
          "tools": "SQLCoder/Defog + LangChain + BigQuery",
          "deployment": "Cloud Run with model serving",
          "base_effort_days": 185,
          "roles": {"Senior Data Scientist": 74, "Data Scientist": 68, "Developer": 30, "Senior Architect": 13},
          "annual_license_gbp": 15000,
          "base_monthly_infra_gbp": 700
        },
        "high_risk": {
          "tools": "Custom Text2SQL + Semantic layer + Agent + Neo4j",
          "deployment": "Cloud Run + GKE with full stack",
          "base_effort_days": 220,
          "roles": {"Senior Data Scientist": 90, "Data Scientist": 82, "Developer": 33, "Senior Architect": 15},
          "annual_license_gbp": 20000,
          "base_monthly_infra_gbp": 1000
        }
      }
    },
    {
      "id": 24,
      "name": "ML AutoML Platform",
      "domain": "Data Science",
      "phase": "Phase 2",
      "description": "Platform for traditional ML and AutoML capabilities",
      "implementations": {
        "low_risk": {
          "tools": "MLflow + scikit-learn + XGBoost",
          "deployment": "Cloud Run for serving, GKE for training",
          "base_effort_days": 85,
          "roles": {"Senior Data Scientist": 34, "Data Scientist": 32, "Platform Engineer": 19},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 500
        },
        "average_risk": {
          "tools": "MLflow + AutoGluon + Kubeflow Pipelines",
          "deployment": "GKE with Kubeflow",
          "base_effort_days": 105,
          "roles": {"Senior Data Scientist": 42, "Data Scientist": 40, "Platform Engineer": 23},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 800
        },
        "high_risk": {
          "tools": "Vertex AI + MLflow + Custom pipelines",
          "deployment": "Hybrid Vertex AI and GKE",
          "base_effort_days": 125,
          "roles": {"Senior Data Scientist": 50, "Data Scientist": 48, "Platform Engineer": 27},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1300
        }
      }
    },
    {
      "id": 25,
      "name": "Evaluation Framework",
      "domain": "Data Science",
      "phase": "Phase 2",
      "description": "Comprehensive model evaluation and benchmarking framework",
      "implementations": {
        "low_risk": {
          "tools": "Promptfoo + Custom metrics + MLflow",
          "deployment": "Cloud Run evaluation service",
          "base_effort_days": 30,
          "roles": {"Senior Data Scientist": 11, "Platform Engineer": 11, "AI Governance Lead": 8},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 200
        },
        "average_risk": {
          "tools": "Promptfoo Enterprise + Ragas + MLflow",
          "deployment": "Cloud Run with enterprise evaluation",
          "base_effort_days": 38,
          "roles": {"Senior Data Scientist": 14, "Platform Engineer": 14, "AI Governance Lead": 10},
          "annual_license_gbp": 8000,
          "base_monthly_infra_gbp": 350
        },
        "high_risk": {
          "tools": "Promptfoo Enterprise + Ragas + DeepEval + Custom framework",
          "deployment": "Cloud Run with comprehensive evaluation",
          "base_effort_days": 45,
          "roles": {"Senior Data Scientist": 17, "Platform Engineer": 17, "AI Governance Lead": 11},
          "annual_license_gbp": 12000,
          "base_monthly_infra_gbp": 500
        }
      }
    },
    {
      "id": 26,
      "name": "Model Fine-tuning LLM",
      "domain": "Data Science",
      "phase": "Phase 2",
      "description": "Pipeline for supervised fine-tuning of LLMs",
      "implementations": {
        "low_risk": {
          "tools": "Hugging Face + LoRA/QLoRA + MLflow",
          "deployment": "GKE with GPU nodes",
          "base_effort_days": 150,
          "roles": {"Senior Data Scientist": 64, "Data Scientist": 52, "Platform Engineer": 28, "Senior Architect": 6},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1800
        },
        "average_risk": {
          "tools": "Hugging Face Enterprise + Axolotl + MLflow",
          "deployment": "GKE with enterprise training",
          "base_effort_days": 185,
          "roles": {"Senior Data Scientist": 80, "Data Scientist": 65, "Platform Engineer": 34, "Senior Architect": 6},
          "annual_license_gbp": 20000,
          "base_monthly_infra_gbp": 2500
        },
        "high_risk": {
          "tools": "Vertex AI Model Tuning + HF Enterprise + Custom pipelines",
          "deployment": "Vertex AI with custom extensions",
          "base_effort_days": 220,
          "roles": {"Senior Data Scientist": 96, "Data Scientist": 78, "Platform Engineer": 40, "Senior Architect": 6},
          "annual_license_gbp": 25000,
          "base_monthly_infra_gbp": 4500
        }
      }
    },
    {
      "id": 27,
      "name": "Conversational BI (Use Case Delivery)",
      "domain": "Use Case Delivery",
      "phase": "Phase 3",
      "description": "Production deployment of Conversational BI for end users",
      "implementations": {
        "low_risk": {
          "tools": "Phase 2 Text2SQL + SSO integration + Basic monitoring",
          "deployment": "Cloud Run production deployment",
          "base_effort_days": 120,
          "roles": {"Senior Data Scientist": 35, "Data Scientist": 30, "Developer": 30, "Platform Engineer": 15, "Product Owner": 10},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 600
        },
        "average_risk": {
          "tools": "Phase 2 Text2SQL + Advanced UX + Feedback loop + Analytics",
          "deployment": "Cloud Run with enhanced monitoring",
          "base_effort_days": 160,
          "roles": {"Senior Data Scientist": 48, "Data Scientist": 42, "Developer": 40, "Platform Engineer": 18, "Product Owner": 12},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 800
        },
        "high_risk": {
          "tools": "Phase 2 Text2SQL + Multi-department rollout + Custom dashboards",
          "deployment": "Cloud Run + GKE with enterprise governance",
          "base_effort_days": 200,
          "roles": {"Senior Data Scientist": 60, "Data Scientist": 52, "Developer": 50, "Platform Engineer": 22, "Product Owner": 16},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1100
        }
      }
    },
    {
      "id": 28,
      "name": "DS Agent (Use Case Delivery)",
      "domain": "Use Case Delivery",
      "phase": "Phase 3",
      "description": "Production Data Science Agent for automating DS workflows including data exploration, feature engineering, model training",
      "implementations": {
        "low_risk": {
          "tools": "LangGraph Agent + Jupyter integration + MLflow",
          "deployment": "Cloud Run with notebook integration",
          "base_effort_days": 140,
          "roles": {"Senior Data Scientist": 45, "Data Scientist": 40, "Developer": 30, "Platform Engineer": 15, "Product Owner": 10},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 700
        },
        "average_risk": {
          "tools": "LangGraph Agent + AutoML integration + Feature Store",
          "deployment": "Cloud Run + GKE with ML platform",
          "base_effort_days": 180,
          "roles": {"Senior Data Scientist": 58, "Data Scientist": 52, "Developer": 38, "Platform Engineer": 20, "Product Owner": 12},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1000
        },
        "high_risk": {
          "tools": "LangGraph Agent + Full ML Platform + Custom tools + Governance",
          "deployment": "GKE with full DS platform integration",
          "base_effort_days": 220,
          "roles": {"Senior Data Scientist": 72, "Data Scientist": 64, "Developer": 46, "Platform Engineer": 24, "Product Owner": 14},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1400
        }
      }
    },
    {
      "id": 29,
      "name": "AI Data Pipeline - Core Engineering (Use Case Delivery)",
      "domain": "Use Case Delivery",
      "phase": "Phase 3",
      "description": "AI-assisted data pipeline development for Core Engineering teams. Automates pipeline creation, optimization, and monitoring.",
      "implementations": {
        "low_risk": {
          "tools": "LangGraph Agent + dbt generation + Airflow integration",
          "deployment": "Cloud Run with pipeline generation",
          "base_effort_days": 130,
          "roles": {"Senior Data Scientist": 40, "Data Scientist": 35, "Developer": 30, "Platform Engineer": 15, "Product Owner": 10},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 600
        },
        "average_risk": {
          "tools": "LangGraph Agent + dbt + Great Expectations + Pipeline optimizer",
          "deployment": "Cloud Run + Cloud Composer integration",
          "base_effort_days": 170,
          "roles": {"Senior Data Scientist": 55, "Data Scientist": 48, "Developer": 38, "Platform Engineer": 18, "Product Owner": 11},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 850
        },
        "high_risk": {
          "tools": "LangGraph Agent + Full pipeline platform + Cost optimization + Governance",
          "deployment": "Cloud Run + GKE with full data platform",
          "base_effort_days": 210,
          "roles": {"Senior Data Scientist": 68, "Data Scientist": 60, "Developer": 46, "Platform Engineer": 22, "Product Owner": 14},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1200
        }
      }
    },
    {
      "id": 30,
      "name": "AI Data Pipeline - Analytical/ML Engineering (Use Case Delivery)",
      "domain": "Use Case Delivery",
      "phase": "Phase 3",
      "description": "AI-assisted pipeline development for Analytical and ML Engineering teams. Focus on feature pipelines, ML data prep, and analytics workflows.",
      "implementations": {
        "low_risk": {
          "tools": "LangGraph Agent + Feature pipeline generation + MLflow",
          "deployment": "Cloud Run with ML pipeline generation",
          "base_effort_days": 140,
          "roles": {"Senior Data Scientist": 45, "Data Scientist": 40, "Developer": 30, "Platform Engineer": 15, "Product Owner": 10},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 700
        },
        "average_risk": {
          "tools": "LangGraph Agent + Feature Store integration + Kubeflow",
          "deployment": "Cloud Run + GKE with Kubeflow",
          "base_effort_days": 180,
          "roles": {"Senior Data Scientist": 58, "Data Scientist": 52, "Developer": 38, "Platform Engineer": 20, "Product Owner": 12},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1000
        },
        "high_risk": {
          "tools": "LangGraph Agent + Full ML platform + Feature Store + Vertex AI",
          "deployment": "GKE with full ML platform integration",
          "base_effort_days": 220,
          "roles": {"Senior Data Scientist": 72, "Data Scientist": 64, "Developer": 46, "Platform Engineer": 24, "Product Owner": 14},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1400
        }
      }
    },
    {
      "id": 31,
      "name": "Digital Twin (Use Case Delivery)",
      "domain": "Use Case Delivery",
      "phase": "Phase 3",
      "description": "AI-powered Digital Twin for simulating and optimizing business processes, infrastructure, or customer journeys.",
      "implementations": {
        "low_risk": {
          "tools": "LangGraph Agent + Neo4j (existing) + Simulation engine",
          "deployment": "Cloud Run + GKE with Neo4j",
          "base_effort_days": 180,
          "roles": {"Senior Data Scientist": 60, "Data Scientist": 50, "Developer": 40, "Platform Engineer": 18, "Senior Architect": 12},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 900
        },
        "average_risk": {
          "tools": "LangGraph Agent + Neo4j + Time-series DB + Visualization",
          "deployment": "GKE with full Digital Twin stack",
          "base_effort_days": 240,
          "roles": {"Senior Data Scientist": 80, "Data Scientist": 68, "Developer": 52, "Platform Engineer": 24, "Senior Architect": 16},
          "annual_license_gbp": 0,
          "base_monthly_infra_gbp": 1300
        },
        "high_risk": {
          "tools": "LangGraph Agent + Neo4j + Real-time streaming + ML models + 3D visualization",
          "deployment": "GKE with enterprise Digital Twin platform",
          "base_effort_days": 320,
          "roles": {"Senior Data Scientist": 108, "Data Scientist": 92, "Developer": 68, "Platform Engineer": 32, "Senior Architect": 20},
          "annual_license_gbp": 15000,
          "base_monthly_infra_gbp": 2000
        }
      }
    }
  ],
  "phase_summary": {
    "Phase 1": {
      "name": "MVP",
      "capabilities": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],
      "description": "Core platform capabilities for MVP delivery"
    },
    "Phase 2": {
      "name": "Target",
      "capabilities": [15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26],
      "description": "Advanced features and platform enhancements"
    },
    "Phase 3": {
      "name": "Use Case Delivery",
      "capabilities": [27, 28, 29, 30, 31],
      "description": "Production deployment of specific use cases",
      "use_cases": [
        {"id": 27, "name": "Conversational BI"},
        {"id": 28, "name": "DS Agent"},
        {"id": 29, "name": "AI Data Pipeline (Core Eng)"},
        {"id": 30, "name": "AI Data Pipeline (Analytical/ML Eng)"},
        {"id": 31, "name": "Digital Twin"}
      ]
    }
  },
  "key_technology_decisions": {
    "existing_licenses_leveraged": [
      "Neo4j Enterprise - Used for Knowledge Graph, GraphRAG, Vector Store, Agent Memory",
      "Power BI - Integrated via REST API for BI Chatbot",
      "Tableau - Integrated via REST API for BI Chatbot"
    ],
    "enterprise_oss_preferred": [
      "LangChain/LangGraph - Agentic framework with LangSmith enterprise",
      "MLflow - ML platform with Databricks enterprise option",
      "OpenMetadata - Data catalog with Collate enterprise support",
      "Langfuse - LLM observability with enterprise tier",
      "Qdrant/Weaviate - Vector stores with enterprise tiers",
      "dbt - Semantic layer with dbt Labs enterprise"
    ],
    "cloud_run_deployments": [
      "All stateless services",
      "API endpoints",
      "Processing pipelines (via Cloud Run Jobs)",
      "Evaluation services"
    ],
    "gke_deployments": [
      "Neo4j Enterprise clusters",
      "Stateful vector databases",
      "GPU workloads (fine-tuning, inference)",
      "Kubeflow pipelines"
    ]
  }
}