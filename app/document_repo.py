import os
import json
from dotenv import load_dotenv
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest
from azure.core.credentials import AzureKeyCredential
from openai import AzureOpenAI

load_dotenv()

DOCUMENT_INTELLIGENCE_ENDPOINT = os.getenv("DOCUMENT_INTELLIGENCE_ENDPOINT", "").strip()
DOCUMENT_INTELLIGENCE_KEY = os.getenv("DOCUMENT_INTELLIGENCE_KEY", "").strip()
AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "").strip()
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "").strip()
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-05-01-preview").strip()
AZURE_OPENAI_CHAT_DEPLOYMENT = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4o").strip()

if not DOCUMENT_INTELLIGENCE_ENDPOINT or not DOCUMENT_INTELLIGENCE_KEY:
    raise RuntimeError("Missing DOCUMENT_INTELLIGENCE_ENDPOINT or DOCUMENT_INTELLIGENCE_KEY")

_doc_client = DocumentIntelligenceClient(
    endpoint=DOCUMENT_INTELLIGENCE_ENDPOINT,
    credential=AzureKeyCredential(DOCUMENT_INTELLIGENCE_KEY),
)

_openai_client = AzureOpenAI(
    api_key=AZURE_OPENAI_API_KEY,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_version=AZURE_OPENAI_API_VERSION,
)


# ─── Step 1: Extract raw text from PDF using Document Intelligence ────────────

def _extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Send PDF bytes to Azure Document Intelligence and get raw text back."""
    poller = _doc_client.begin_analyze_document(
        model_id="prebuilt-read",  # best for mixed structured/unstructured
        analyze_request=AnalyzeDocumentRequest(bytes_source=pdf_bytes),
    )
    result = poller.result()

    # Collect all text content page by page
    full_text = []
    for page in result.pages:
        for line in page.lines:
            full_text.append(line.content)

    return "\n".join(full_text)


# ─── Step 2: Map raw text → blip schema using Azure OpenAI ───────────────────

_EXTRACTION_PROMPT = """
You are a data extraction assistant. Extract technology radar blip information from the 
provided document text and return it as a valid JSON object.

First determine the quadrant type based on content:
- techniques: AI/ML methods, practices, approaches (e.g. RAG, fine-tuning)
- tools: Software tools, products, libraries (e.g. LangChain, Pinecone)
- platforms: Cloud/infrastructure platforms (e.g. Azure, AWS, GCP)
- languagesAndFrameworks: Programming languages or frameworks (e.g. Python, FastAPI)

Then extract ALL available fields for that quadrant type.

Return ONLY a valid JSON object with this exact structure:
{
  "projectId": "extracted or null",
  "projectName": "extracted or null",
  "projectDescription": "extracted or null",
  "createdBy": "extracted or null",
  "point_of_contact": ["extracted emails/names or empty array"],
  "quadrantType": "one of: techniques / tools / platforms / languagesAndFrameworks",
  "blips": {
    "title": "technology name",
    "ring": "one of: Adopt / Trial / Assess / Hold — infer from maturity signals in text",
    
    // For techniques:
    "overview": "extracted or null",
    "benefits": "extracted or null",
    "tradeOffsAndRisks": "extracted or null",
    "detailedDescription": "extracted or null",
    "architecturalGuidelines": "extracted or null",
    "implementationConsiderations": "extracted or null",
    "antiPatterns": "extracted or null",

    // For tools:
    "productOverview": "extracted or null",
    "technicalCapabilities": "extracted or null",
    "knownLimitations": "extracted or null",
    "architectureNotes": "extracted or null",
    "modelSupportDetails": "extracted or null",
    "integrationDetails": "extracted or null",
    "securityAndCompliance": "extracted or null",
    "operationalConsiderations": "extracted or null",
    "alternativesAndComparison": "extracted or null",

    // For platforms:
    "platformOverview": "extracted or null",
    "scalabilityAndAvailability": "extracted or null",
    "securityModel": "extracted or null",
    "architectureAndComponents": "extracted or null",
    "costModelDetails": "extracted or null",
    "operationalComplexity": "extracted or null",
    "complianceAndCertifications": "extracted or null",
    "vendorLockInAssessment": "extracted or null",

    // For languagesAndFrameworks:
    "languageOverview": "extracted or null",
    "keyFeatures": ["list of features or empty array"],
    "ecosystemAndTooling": "extracted or null",
    "runtimeAndExecutionModel": "extracted or null",
    "backwardCompatibility": "extracted or null",
    "migrationGuidance": "extracted or null",
    "knownChallenges": ["list or empty array"],

    "references": ["list of URLs found in document or empty array"]
  }
}

Rules:
- Only include fields relevant to the detected quadrantType in the blips object
- Infer ring from maturity signals: production-ready=Adopt, promising=Trial, early-stage=Assess, declining=Hold
- Extract actual URLs for references, not just text mentions
- Return null for fields not found in the document
- Return ONLY the JSON, no explanation or markdown
"""


def _map_text_to_blip(raw_text: str) -> dict:
    """Use Azure OpenAI to map extracted text to our blip schema."""
    response = _openai_client.chat.completions.create(
        model=AZURE_OPENAI_CHAT_DEPLOYMENT,
        messages=[
            {"role": "system", "content": _EXTRACTION_PROMPT},
            {"role": "user", "content": f"Extract blip data from this document:\n\n{raw_text}"},
        ],
        temperature=0,  # deterministic extraction
        max_tokens=4000,
    )

    raw_json = response.choices[0].message.content.strip()

    # Strip markdown code fences if present
    if raw_json.startswith("```"):
        raw_json = raw_json.split("```")[1]
        if raw_json.startswith("json"):
            raw_json = raw_json[4:]

    return json.loads(raw_json)


# ─── Public function ──────────────────────────────────────────────────────────

def extract_blip_from_pdf(pdf_bytes: bytes) -> dict:
    """
    Full pipeline:
    1. Extract raw text from PDF via Document Intelligence
    2. Map text to blip schema via Azure OpenAI
    3. Return structured blip data to agent for validation
    """
    print("📄 Extracting text from PDF via Document Intelligence...")
    raw_text = _extract_text_from_pdf(pdf_bytes)
    print(f"✅ Extracted {len(raw_text)} characters from PDF")

    print("🧠 Mapping extracted text to blip schema via Azure OpenAI...")
    blip_data = _map_text_to_blip(raw_text)
    print(f"✅ Mapped to quadrantType: {blip_data.get('quadrantType')}")

    return blip_data