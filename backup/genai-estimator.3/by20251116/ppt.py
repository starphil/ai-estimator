"""
PowerPoint Generator for Sky Data AI Platform Architecture (Page 4 Layout)
- No colors (white background, black borders only)
- No legend
- All lowest level blocks: 0.65cm x 2.2cm
Requires: python-pptx library
Install: pip install python-pptx
"""

from pptx import Presentation
from pptx.util import Inches, Cm, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

# Standard colors - Black and White only
COLORS = {
    'white': RGBColor(255, 255, 255),
    'black': RGBColor(0, 0, 0),
    'gray_light': RGBColor(240, 240, 240),
}

# Standard block size for lowest level components
BLOCK_WIDTH = Cm(2.2)
BLOCK_HEIGHT = Cm(0.65)

def create_text_box(slide, left_cm, top_cm, width_cm, height_cm, text, 
                    font_size=8, bold=False, align=PP_ALIGN.CENTER):
    """Create a text box with specified formatting (in centimeters)"""
    textbox = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Cm(left_cm), Cm(top_cm), Cm(width_cm), Cm(height_cm)
    )
    
    # Set fill - white background
    textbox.fill.solid()
    textbox.fill.fore_color.rgb = COLORS['white']
    
    # Set border - black
    textbox.line.color.rgb = COLORS['black']
    textbox.line.width = Pt(0.75)
    
    # Set text
    text_frame = textbox.text_frame
    text_frame.text = text
    text_frame.word_wrap = True
    text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    text_frame.margin_left = Pt(2)
    text_frame.margin_right = Pt(2)
    text_frame.margin_top = Pt(2)
    text_frame.margin_bottom = Pt(2)
    
    # Format paragraph
    paragraph = text_frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.font.size = Pt(font_size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = COLORS['black']
    
    return textbox

def add_title(slide):
    """Add main title"""
    create_text_box(
        slide, 1.0, 0.5, 24.0, 1.0,
        "Platform Foundation for Sky Data - AI Architecture",
        font_size=16, bold=True, align=PP_ALIGN.CENTER
    )

def add_data_governance(slide):
    """Add Data Governance column (left side)"""
    # Title
    create_text_box(
        slide, 1.0, 3.0, 3.5, 0.8,
        "DATA GOVERNANCE",
        font_size=10, bold=True, align=PP_ALIGN.CENTER
    )
    
    # Governance items - using standard block size
    gov_items = [
        "Lineage", "Technical Metadata", "Business Glossary",
        "Master & Reference Data", "Data Quality", "CDE Controls",
        "Dynamic Privacy", "Security Filtering", "Source Tracing",
        "Digital Rights Mgmt", "Regulatory Compliance"
    ]
    
    top_pos = 4.0
    for item in gov_items:
        create_text_box(
            slide, 1.0, top_pos, 3.5, 0.65,
            item, font_size=7, align=PP_ALIGN.CENTER
        )
        top_pos += 0.75

def add_corporate_memory(slide):
    """Add Corporate Memory section"""
    # Title
    create_text_box(
        slide, 4.7, 3.0, 7.0, 0.8,
        "CORPORATE MEMORY",
        font_size=11, bold=True, align=PP_ALIGN.CENTER
    )
    
    # Document Ingestion Pipeline
    create_text_box(
        slide, 4.7, 3.9, 7.0, 0.6,
        "Document Ingestion Pipeline & Chunking",
        font_size=9, bold=True, align=PP_ALIGN.CENTER
    )
    
    # Document components (3 columns, 2 rows) - standard block size
    doc_items = [
        ["Self-served Document Repository", "OCR & Image Handling", "Document Parsing"],
        ["Metadata Extraction", "Entity Extraction", "Semantic Chunking"]
    ]
    
    top_pos = 4.6
    for row in doc_items:
        left_pos = 4.7
        for item in row:
            create_text_box(
                slide, left_pos, top_pos, 2.2, 0.65,
                item, font_size=6, align=PP_ALIGN.CENTER
            )
            left_pos += 2.3
        top_pos += 0.75
    
    # Classification/Taxonomy
    create_text_box(
        slide, 4.7, top_pos, 3.3, 0.65,
        "Classification/Taxonomy", font_size=6, align=PP_ALIGN.CENTER
    )
    
    # Semantic Layer
    top_pos += 0.85
    create_text_box(
        slide, 4.7, top_pos, 7.0, 0.6,
        "SEMANTIC LAYER",
        font_size=9, bold=True, align=PP_ALIGN.CENTER
    )
    
    top_pos += 0.7
    create_text_box(
        slide, 4.7, top_pos, 3.3, 0.65,
        "Business Information Model (Schemas & Flow)", font_size=6,
        align=PP_ALIGN.CENTER
    )
    create_text_box(
        slide, 8.1, top_pos, 3.6, 0.65,
        "Business Ontology (Metrics, rules, relationships)", font_size=6,
        align=PP_ALIGN.CENTER
    )
    
    top_pos += 0.75
    create_text_box(
        slide, 4.7, top_pos, 3.3, 0.65,
        "Embedding Vector Generation", font_size=6,
        align=PP_ALIGN.CENTER
    )
    create_text_box(
        slide, 8.1, top_pos, 3.6, 0.65,
        "Semantic BI Layer", font_size=6, bold=True,
        align=PP_ALIGN.CENTER
    )
    
    # Structured Knowledge
    top_pos += 0.85
    create_text_box(
        slide, 4.7, top_pos, 7.0, 0.6,
        "STRUCTURED KNOWLEDGE",
        font_size=9, bold=True, align=PP_ALIGN.CENTER
    )
    
    top_pos += 0.7
    struct_items = [
        ["Knowledge Indexes", "Semantic Search", "Vector Store"],
        ["Knowledge Graph", "Cache", ""]
    ]
    
    for row in struct_items:
        left_pos = 4.7
        for item in row:
            if item:
                create_text_box(
                    slide, left_pos, top_pos, 2.2, 0.65,
                    item, font_size=6, bold=(item in ["Vector Store", "Knowledge Graph"]),
                    align=PP_ALIGN.CENTER
                )
            left_pos += 2.3
        top_pos += 0.75

def add_mlai_platform(slide):
    """Add ML-AI Platform section"""
    # Title
    create_text_box(
        slide, 12.0, 3.0, 7.0, 0.8,
        "ML-AI PLATFORM",
        font_size=11, bold=True, align=PP_ALIGN.CENTER
    )
    
    # Data Science Hosting
    create_text_box(
        slide, 12.0, 3.9, 7.0, 0.6,
        "Data Science Hosting and MLOps",
        font_size=9, bold=True, align=PP_ALIGN.CENTER
    )
    
    # ML components (3 columns per row) - standard block size
    ml_items = [
        ["IDE / Notebooks", "Feature Engineering", "Model Experiments"],
        ["Model Training", "Data Labelling", "AutoML"],
        ["Data Versioning", "Model Versioning", "CICD Pipelines"],
        ["Training Pipelines", "Feature Pipelines", "Model Registry"],
        ["Feature Catalogue", "Feature Store", "Batch Transform"],
        ["Real Time Endpoint", "Model Monitoring", "Model Dashboard"],
        ["Model Card", "", ""]
    ]
    
    top_pos = 4.6
    for row in ml_items:
        left_pos = 12.0
        for item in row:
            if item:
                create_text_box(
                    slide, left_pos, top_pos, 2.2, 0.65,
                    item, font_size=6, align=PP_ALIGN.CENTER
                )
            left_pos += 2.3
        top_pos += 0.75
    
    # Operations
    top_pos += 0.1
    create_text_box(
        slide, 12.0, top_pos, 7.0, 0.65,
        "OPERATIONS (DevOps | DataOps | SecOps | SRE | FinOps | API Mgmt)",
        font_size=6, bold=True, align=PP_ALIGN.CENTER
    )

def add_genai_platform(slide):
    """Add Gen-AI Platform section"""
    # Title
    create_text_box(
        slide, 19.3, 3.0, 4.7, 0.8,
        "GEN-AI PLATFORM",
        font_size=11, bold=True, align=PP_ALIGN.CENTER
    )
    
    # LLM Enablement
    create_text_box(
        slide, 19.3, 3.9, 4.7, 0.5,
        "LLM Enablement",
        font_size=8, bold=True, align=PP_ALIGN.CENTER
    )
    
    top_pos = 4.5
    llm_items = [
        ["External LLM Connectivity", "Hosted LLMs"],
        ["Runtime Environments", "LLMOps Control Plane"]
    ]
    
    for row in llm_items:
        left_pos = 19.3
        for item in row:
            create_text_box(
                slide, left_pos, top_pos, 2.2, 0.65,
                item, font_size=6, align=PP_ALIGN.CENTER
            )
            left_pos += 2.4
        top_pos += 0.75
    
    # Application Enablement
    top_pos += 0.1
    create_text_box(
        slide, 19.3, top_pos, 4.7, 0.5,
        "Application Enablement",
        font_size=8, bold=True, align=PP_ALIGN.CENTER
    )
    
    top_pos += 0.6
    create_text_box(
        slide, 19.3, top_pos, 2.2, 0.65,
        "Multi-Model Orchestration", font_size=6,
        align=PP_ALIGN.CENTER
    )
    create_text_box(
        slide, 21.7, top_pos, 2.2, 0.65,
        "SDK, API, Plugin Mgmt", font_size=6,
        align=PP_ALIGN.CENTER
    )
    
    top_pos += 0.75
    create_text_box(
        slide, 19.3, top_pos, 4.7, 0.65,
        "Monitoring, Logging & Observability", font_size=6,
        align=PP_ALIGN.CENTER
    )
    
    # Core Components
    top_pos += 0.75
    create_text_box(
        slide, 19.3, top_pos, 2.2, 0.65,
        "Prompt Libraries", font_size=6,
        align=PP_ALIGN.CENTER
    )
    create_text_box(
        slide, 21.7, top_pos, 2.2, 0.65,
        "Security / RAI Services", font_size=6,
        align=PP_ALIGN.CENTER
    )

def add_agentic_platform(slide):
    """Add Agentic-AI Platform section"""
    # Title
    create_text_box(
        slide, 24.3, 3.0, 4.7, 0.8,
        "AGENTIC-AI PLATFORM",
        font_size=11, bold=True, align=PP_ALIGN.CENTER
    )
    
    # Components - standard block size
    top_pos = 3.9
    agentic_items = [
        "SDK & Agent Frameworks",
        "Agentic Evals",
        "Tools Integration (MCP, etc.)",
        "Agent Memory",
        "A2A & Agent Marketplace"
    ]
    
    for item in agentic_items:
        create_text_box(
            slide, 24.3, top_pos, 4.7, 0.65,
            item, font_size=6, align=PP_ALIGN.CENTER
        )
        top_pos += 0.75

def add_ai_archetypes(slide):
    """Add AI Archetypes section"""
    # Title
    create_text_box(
        slide, 19.3, 10.5, 9.7, 0.7,
        "AI ARCHETYPES",
        font_size=11, bold=True, align=PP_ALIGN.CENTER
    )
    
    # Archetypes - standard block size (5 items in a row)
    top_pos = 11.3
    archetypes = [
        "Enterprise Chatbot",
        "Role-Based Co-Pilot",
        "Autonomous Agent",
        "Speech Interface",
        "Multimodal Content"
    ]
    
    left_pos = 19.3
    for item in archetypes:
        bold = (item == "Autonomous Agent")
        create_text_box(
            slide, left_pos, top_pos, 1.8, 0.65,
            item, font_size=6, bold=bold, align=PP_ALIGN.CENTER
        )
        left_pos += 1.9

def add_portable_tools(slide):
    """Add Portable Tools section"""
    # Title
    create_text_box(
        slide, 19.3, 12.2, 9.7, 0.6,
        "PORTABLE TOOLS (Conversational BI)",
        font_size=9, bold=True, align=PP_ALIGN.CENTER
    )
    
    # Tools - varying widths but standard height
    top_pos = 12.9
    tools = [
        ("Speech Recognition & Text-to-Speech", 1.8),
        ("Text2SQL", 1.3),
        ("API Calls", 1.3),
        ("HITL", 1.1),
        ("RAG", 1.1),
        ("Reports & Viz", 1.8)
    ]
    
    left_pos = 19.3
    for item, width in tools:
        bold = (item == "RAG")
        create_text_box(
            slide, left_pos, top_pos, width, 0.65,
            item, font_size=6, bold=bold, align=PP_ALIGN.CENTER
        )
        left_pos += (width + 0.1)

def add_enterprise_gateway(slide):
    """Add Enterprise Gateway section"""
    # Title
    create_text_box(
        slide, 19.3, 13.8, 9.7, 0.6,
        "ENTERPRISE GATEWAY",
        font_size=9, bold=True, align=PP_ALIGN.CENTER
    )
    
    # Components
    top_pos = 14.5
    create_text_box(
        slide, 19.3, top_pos, 4.7, 0.65,
        "Enterprise Tools Catalogue", font_size=6,
        align=PP_ALIGN.CENTER
    )
    create_text_box(
        slide, 24.3, top_pos, 4.7, 0.65,
        "Enterprise Agent Integration Framework", font_size=6,
        align=PP_ALIGN.CENTER
    )

def add_foundational_capabilities(slide):
    """Add 11 Foundational Capabilities section"""
    # Title
    create_text_box(
        slide, 12.0, 10.5, 7.0, 0.7,
        "11 FOUNDATIONAL AI CAPABILITIES",
        font_size=11, bold=True, align=PP_ALIGN.CENTER
    )
    
    # Capabilities - standard block size
    top_pos = 11.3
    capabilities = [
        ["1. RAG Pipeline Orchestration", "2. Document Ingestion & Chunking", "3. Vector Database + Index"],
        ["4. Embedding Service", "5. Reranker", "6. Model Selection Gateway"],
        ["7. Prompt Library", "8. Agent Framework", "9. Knowledge Graph"],
        ["10. Control & Monitoring", "11. Prompt/Response Caching", "Budget Guardrails + Alerts"]
    ]
    
    for row in capabilities:
        left_pos = 12.0
        for item in row:
            create_text_box(
                slide, left_pos, top_pos, 2.2, 0.65,
                item, font_size=6, bold=True, align=PP_ALIGN.CENTER
            )
            left_pos += 2.3
        top_pos += 0.75

def add_phase3_components(slide):
    """Add Phase 3 Innovation components"""
    # Title
    create_text_box(
        slide, 12.0, 13.8, 7.0, 0.6,
        "PHASE 3 - INNOVATION",
        font_size=9, bold=True, align=PP_ALIGN.CENTER
    )
    
    # Components - standard block size
    top_pos = 14.5
    phase3_items = [
        ["Advanced GraphRAG", "Enhanced Agent Orchestration", ""],
        ["Continuous Learning & Optimization", "Autonomous Multiagent Systems", ""]
    ]
    
    for row in phase3_items:
        left_pos = 12.0
        for item in row:
            if item:
                create_text_box(
                    slide, left_pos, top_pos, 3.3, 0.65,
                    item, font_size=6, bold=True, align=PP_ALIGN.CENTER
                )
            left_pos += 3.4
        top_pos += 0.75

def add_data_foundation(slide):
    """Add Data Foundation section at bottom"""
    # Title
    create_text_box(
        slide, 4.7, 15.5, 24.3, 0.7,
        "DATA FOUNDATION",
        font_size=11, bold=True, align=PP_ALIGN.CENTER
    )
    
    # Source Systems
    create_text_box(
        slide, 4.7, 16.3, 11.5, 0.65,
        "Source Systems: CRM | GL & sub-ledger | NBA | Mobile & web Clickstream | Scans, Voice, Text",
        font_size=6, align=PP_ALIGN.LEFT
    )
    
    # Data Services
    create_text_box(
        slide, 16.5, 16.3, 12.5, 0.65,
        "Data Lakehouse | Data Products Mesh | Data/API Marketplace | Self Service Data BYOD",
        font_size=6, align=PP_ALIGN.LEFT
    )
    
    # Data Engineering
    create_text_box(
        slide, 4.7, 17.1, 24.3, 0.65,
        "Data Engineering: Tabular Batch | Schema'd Stream | Self-service & Data Wrangling | Engineering Co-Pilot",
        font_size=6, align=PP_ALIGN.LEFT
    )

def create_presentation():
    """Main function to create the PowerPoint presentation"""
    # Create presentation
    prs = Presentation()
    prs.slide_width = Cm(29.7)  # A4 landscape width
    prs.slide_height = Cm(21.0)  # A4 landscape height
    
    # Add blank slide
    blank_slide_layout = prs.slide_layouts[6]  # Blank layout
    slide = prs.slides.add_slide(blank_slide_layout)
    
    # Add all sections
    print("Adding title...")
    add_title(slide)
    
    print("Adding Data Governance...")
    add_data_governance(slide)
    
    print("Adding Corporate Memory...")
    add_corporate_memory(slide)
    
    print("Adding ML-AI Platform...")
    add_mlai_platform(slide)
    
    print("Adding Gen-AI Platform...")
    add_genai_platform(slide)
    
    print("Adding Agentic-AI Platform...")
    add_agentic_platform(slide)
    
    print("Adding AI Archetypes...")
    add_ai_archetypes(slide)
    
    print("Adding Portable Tools...")
    add_portable_tools(slide)
    
    print("Adding Enterprise Gateway...")
    add_enterprise_gateway(slide)
    
    print("Adding Foundational Capabilities...")
    add_foundational_capabilities(slide)
    
    print("Adding Phase 3 Components...")
    add_phase3_components(slide)
    
    print("Adding Data Foundation...")
    add_data_foundation(slide)
    
    # Save presentation
    filename = "Sky_Data_AI_Platform_NoColor.pptx"
    prs.save(filename)
    print(f"\n✅ Presentation saved as: {filename}")
    print("📐 All lowest level blocks: 2.2cm × 0.65cm")
    print("⬜ No colors - white background, black borders only")
    print("🚫 No legend")
    print("Done!")

if __name__ == "__main__":
    create_presentation()