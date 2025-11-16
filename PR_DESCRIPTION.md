# Backend: Integrate Ollama Llama2 + RAG + Worker

## 🎯 Overview

This PR implements complete backend integration for ClauseCare with:
- **Ollama Llama2** for local LLM inference
- **RAG Q&A Pipeline** with Chroma vector retrieval and lexical reranking
- **Background Worker** for async document processing
- **Risk Assessment** with rule-based scoring
- **JWT Authentication** with Supabase Auth toggle
- **Comprehensive Tests** with GitHub Actions CI

---

## 📦 What's New

### Core Features

#### 1. **Ollama Client Integration** (`backend/ollama_client.py`)
- ✅ `/api/generate` endpoint wrapper for text generation
- ✅ `/api/chat` endpoint wrapper for conversational AI
- ✅ `/api/embeddings` endpoint wrapper for vector embeddings
- ✅ Health check and model listing
- ✅ Configurable via `OLLAMA_BASE_URL` and `OLLAMA_MODEL`
- ✅ Toggle between Ollama and sentence-transformers for embeddings (`EMBED_WITH_OLLAMA`)

#### 2. **Complete RAG Q&A Pipeline** (`backend/routes.py`)
- ✅ `POST /api/qa/ask` endpoint with:
  - Chroma vector retrieval (top-k=8, cosine similarity)
  - Lexical reranking (keyword matching + BM25-like scoring)
  - Top-5 selection after reranking
  - RAG prompt template with system instruction
  - Ollama generation with streaming disabled
  - Q&A history storage in `qa_history` table
- ✅ Returns: `{answer, sources, model, latency_ms, ollama_latency_ms}`
- ✅ Sources include: `chunk_id`, `score`, `snippet`, `clause_type`

#### 3. **Background Document Worker** (`backend/worker.py`)
- ✅ Threaded worker pool for async processing
- ✅ Document ingestion pipeline:
  - Text extraction (PDF, DOCX, TXT, images with OCR)
  - Clause segmentation (rule-based)
  - Embedding generation (sentence-transformers or Ollama)
  - Storage in PostgreSQL + Chroma
- ✅ Job status tracking with progress updates
- ✅ Configurable via `NUM_WORKERS` and `ENABLE_ASYNC_PROCESSING`

#### 4. **Risk Assessment Service** (`backend/risk_assessor.py`)
- ✅ Rule-based risk scoring for clauses and documents
- ✅ Risk levels: high, medium, low
- ✅ Risk categories: termination, liability, financial, IP, warranty
- ✅ SHAP values placeholder (ready for ML model integration)
- ✅ `POST /api/risk/assess` endpoint
- ✅ Storage in `risk_assessments` table

#### 5. **JWT Authentication** (`backend/auth.py`)
- ✅ `POST /api/auth/login` - JWT token generation
- ✅ `POST /api/auth/register` - User registration
- ✅ `GET /api/auth/me` - Current user info
- ✅ `@require_auth` decorator for protected endpoints
- ✅ Supabase Auth integration (toggle via `USE_SUPABASE_AUTH`)
- ✅ Fallback to `X-User-ID` header for development

### Updated Components

#### 6. **Enhanced Routes** (`backend/routes.py`)
- ✅ All endpoints use `@require_auth` from `backend.auth`
- ✅ Risk assessment fully implemented
- ✅ RAG Q&A with Ollama integration
- ✅ Lexical reranking helper function
- ✅ Health check includes Ollama status

#### 7. **Integrated Flask App** (`app_integrated.py`)
- ✅ Auto-starts background worker pool
- ✅ Registers auth routes
- ✅ Enhanced system status with Ollama and worker info

### Testing

#### 8. **Comprehensive Test Suite**
- ✅ `tests/test_upload.py` - Document upload and validation
- ✅ `tests/test_qa_rag.py` - RAG pipeline end-to-end
- ✅ `tests/test_ollama_integration.py` - Ollama API calls

#### 9. **GitHub Actions CI** (`.github/workflows/backend-integration.yml`)
- ✅ PostgreSQL + Redis + Chroma service containers
- ✅ Database migration on startup
- ✅ Automated test execution
- ✅ Coverage reporting
- ✅ Skips Ollama tests in CI (not available)

---

## ✅ Acceptance Criteria Met

### 1. Upload Returns Processing Status
```bash
POST /api/documents/upload
→ Returns: {document_id, status: "processing", job_id}
```

### 2. Chroma Contains Vectors
```python
# After worker runs, Chroma collection has vectors with:
metadata = {
    "document_id": "uuid",
    "clause_id": "uuid",
    "clause_type": "termination",
    "sequence": 0
}
```

### 3. RAG Returns Answer + Sources
```bash
POST /api/qa/ask
→ Returns: {
    answer: "...",
    sources: [{chunk_id, score, snippet}, ...],
    model: "llama2",
    latency_ms: 1234
}
```

---

## 🚀 Setup & Testing

### Prerequisites

1. **Ollama** installed and running:
```bash
# Install from https://ollama.ai

# Start Ollama
ollama serve

# Pull Llama2 model
ollama pull llama2

# Optional: Pull embedding model
ollama pull nomic-embed-text
```

2. **PostgreSQL** (local or Supabase):
```bash
# Local (via Docker)
docker-compose up -d postgres

# Or use Supabase cloud
# Set SUPABASE_URL and DATABASE_URL in .env
```

3. **Chroma Vector DB**:
```bash
# Via Docker
docker-compose up -d chroma

# Or local
pip install chromadb
# Will use local persistence
```

4. **Redis** (optional, for caching):
```bash
docker-compose up -d redis
```

### Environment Setup

1. **Copy environment template**:
```bash
cp .env.sample .env
```

2. **Configure critical variables** in `.env`:
```env
# Database
DATABASE_URL=postgresql://clausecare:clausecare123@localhost:5432/clausecare_db

# Chroma
CHROMA_HOST=localhost
CHROMA_PORT=8000
CHROMA_COLLECTION_NAME=legal_documents

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama2

# Embeddings toggle
EMBED_WITH_OLLAMA=false  # Use sentence-transformers (faster)
# EMBED_WITH_OLLAMA=true  # Use Ollama for embeddings

# Worker
NUM_WORKERS=2
ENABLE_ASYNC_PROCESSING=true

# Auth
JWT_SECRET_KEY=your-secret-key-here
USE_SUPABASE_AUTH=false  # Local JWT only
```

3. **Initialize database**:
```bash
# Run migration
psql -U clausecare -d clausecare_db -f backend/migrations/001_initial_schema.sql
```

### Run the Application

```bash
# Install dependencies
pip install -r requirements.txt

# Download sentence-transformers model (if EMBED_WITH_OLLAMA=false)
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"

# Start Flask app (includes background worker)
python app_integrated.py
```

Application will start on `http://localhost:5000`

---

## 🧪 Testing RAG with Sample PDF

### 1. Create Test User

```bash
# Register a user
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@clausecare.ai",
    "password": "test123",
    "full_name": "Test User"
  }'

# Response: {"access_token": "eyJ...", "user": {...}}
# Save the access_token
export TOKEN="eyJ..."
```

### 2. Upload Sample Contract

```bash
# Create sample contract
cat > sample_contract.txt << 'EOF'
EMPLOYMENT AGREEMENT

This Employment Agreement ("Agreement") is entered into on January 1, 2024.

1. TERMINATION
Either party may terminate this agreement with thirty (30) days written notice to the other party.
The company may terminate immediately for cause, including but not limited to misconduct or breach of confidentiality.

2. COMPENSATION
Employee shall receive a base salary of One Hundred Thousand Dollars ($100,000) per year.
Payment shall be made in bi-weekly installments via direct deposit.
Employee is also eligible for annual performance bonuses at the company's discretion.

3. CONFIDENTIALITY
Employee agrees to maintain strict confidentiality of all proprietary information, trade secrets,
and client data. This obligation survives termination of employment for a period of two (2) years.

4. INTELLECTUAL PROPERTY
All work product, inventions, and intellectual property created during employment belong to the company.
Employee assigns all rights, title, and interest in such IP to the company.

5. NON-COMPETE
Employee agrees not to engage in competitive business activities for twelve (12) months after termination
within a radius of fifty (50) miles from company offices.
EOF

# Upload document
curl -X POST http://localhost:5000/api/documents/upload \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@sample_contract.txt" \
  -F "document_type=employment_contract"

# Response: {"document_id": "uuid", "status": "success", "processing_status": "pending"}
export DOC_ID="uuid-from-response"
```

### 3. Wait for Processing

```bash
# Check status (wait for "completed")
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/documents/$DOC_ID/status

# Should show: "processing_status": "completed"
```

### 4. Test RAG Q&A

```bash
# Ask about termination
curl -X POST http://localhost:5000/api/qa/ask \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the notice period for termination?",
    "document_id": "'$DOC_ID'",
    "k": 8
  }'

# Expected response:
# {
#   "status": "success",
#   "question": "What is the notice period for termination?",
#   "answer": "According to the termination clause, either party may terminate
#              this agreement with thirty (30) days written notice...",
#   "sources": [
#     {
#       "chunk_id": "clause-uuid-1",
#       "score": 0.89,
#       "snippet": "Either party may terminate this agreement with thirty (30) days written notice...",
#       "clause_type": "termination"
#     }
#   ],
#   "model": "llama2",
#   "latency_ms": 2345,
#   "ollama_latency_ms": 1876
# }
```

```bash
# Ask about salary
curl -X POST http://localhost:5000/api/qa/ask \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "How much is the annual salary?",
    "document_id": "'$DOC_ID'",
    "k": 5
  }'

# Should return: "$100,000 per year"
```

```bash
# Ask about confidentiality duration
curl -X POST http://localhost:5000/api/qa/ask \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "How long does confidentiality obligation last after termination?",
    "document_id": "'$DOC_ID'"
  }'

# Should return: "two (2) years"
```

### 5. Test Risk Assessment

```bash
# Assess document risk
curl -X POST http://localhost:5000/api/risk/assess \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "document_id": "'$DOC_ID'"
  }'

# Returns risk levels for all clauses + overall document risk
```

### 6. Get Full Analysis

```bash
# Get complete document analysis
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:5000/api/documents/$DOC_ID/analysis

# Returns: clauses, risk summary, statistics
```

---

## 🧩 Architecture

```
┌─────────────┐
│   Client    │
│  (Browser)  │
└──────┬──────┘
       │ HTTP
       ▼
┌─────────────────────────────────┐
│   Flask App (app_integrated.py) │
│   - Frontend routes             │
│   - API routes (backend/routes) │
│   - Auth routes (backend/auth)  │
└──────┬──────────────────────────┘
       │
       ├──────────────┬──────────────┬────────────────┐
       ▼              ▼              ▼                ▼
┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐
│PostgreSQL│   │  Chroma  │   │  Ollama  │   │  Redis   │
│   DB     │   │ Vector DB│   │   LLM    │   │  Cache   │
└──────────┘   └──────────┘   └──────────┘   └──────────┘
       ▲              ▲              ▲
       │              │              │
┌──────┴──────────────┴──────────────┴──────┐
│   Background Worker (backend/worker.py)   │
│   - Document processing                   │
│   - Clause extraction                     │
│   - Embedding generation                  │
│   - Chroma ingestion                      │
└───────────────────────────────────────────┘
```

### RAG Pipeline Flow

```
User Question
     │
     ▼
┌─────────────────┐
│ Chroma Retrieval│  (top-k=8, cosine similarity)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Lexical Rerank  │  (keyword matching + BM25-like)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Top-5 Select   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Build RAG Prompt│  (system + user + sources)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Ollama Generate │  (llama2, temp=0.3)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Store QA History│  (database)
└────────┬────────┘
         │
         ▼
    Response
```

---

## 📊 Test Coverage

```bash
# Run all tests
pytest tests/ -v

# Run specific test suites
pytest tests/test_upload.py -v
pytest tests/test_qa_rag.py -v
pytest tests/test_ollama_integration.py -v

# Run with coverage
pytest tests/ --cov=backend --cov-report=html
```

### Test Results (Expected)

```
tests/test_upload.py::TestDocumentUpload::test_validate_file_success PASSED
tests/test_upload.py::TestDocumentUpload::test_upload_document_success PASSED
tests/test_upload.py::TestDocumentUpload::test_upload_duplicate_document PASSED
tests/test_upload.py::TestAcceptanceCriteria::test_document_returns_processing_status PASSED

tests/test_qa_rag.py::TestChromaRetrieval::test_similarity_search PASSED
tests/test_qa_rag.py::TestRAGPipeline::test_rag_qa_with_context PASSED
tests/test_qa_rag.py::TestAcceptanceCriteria::test_acceptance_chroma_contains_vectors PASSED
tests/test_qa_rag.py::TestAcceptanceCriteria::test_acceptance_qa_returns_answer_and_sources PASSED

tests/test_ollama_integration.py::TestOllamaConnection::test_ollama_health_check PASSED
tests/test_ollama_integration.py::TestOllamaGeneration::test_generate_basic PASSED
tests/test_ollama_integration.py::TestAcceptanceCriteria::test_ollama_returns_non_empty_output PASSED

============= 15 passed, 3 skipped (Ollama not available) =============
```

---

## 🔄 Migration Path

For existing deployments:

1. **Database**: Run `backend/migrations/001_initial_schema.sql`
2. **Environment**: Update `.env` with new variables from `.env.sample`
3. **Dependencies**: `pip install -r requirements.txt`
4. **Ollama**: Install and pull model (`ollama pull llama2`)
5. **Test**: Run health check (`curl http://localhost:5000/api/health`)

---

## 🐛 Troubleshooting

### Ollama Connection Issues

```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# If not running
ollama serve

# Pull model
ollama pull llama2
```

### Worker Not Processing

```bash
# Check worker logs in app output
# Should see: "✓ Background worker pool started (2 workers)"

# Check job status in database
psql -d clausecare_db -c "SELECT * FROM processing_jobs WHERE status='pending' LIMIT 5;"

# Manually trigger processing
python -c "
from backend.worker import DocumentWorker
from backend.database import DatabaseManager
from backend.chroma_ingest import ChromaIngestService
import os

db = DatabaseManager(os.getenv('DATABASE_URL'))
chroma = ChromaIngestService()
worker = DocumentWorker(db, chroma)
worker.process_document('your-document-id')
"
```

### Chroma Not Finding Documents

```bash
# Check collection stats
curl http://localhost:8000/api/v1/collections/legal_documents

# Verify vectors exist
python -c "
from backend.chroma_ingest import ChromaIngestService
chroma = ChromaIngestService()
stats = chroma.get_collection_stats()
print(f'Total vectors: {stats}')
"
```

---

## 📝 TODO / Future Enhancements

- [ ] Implement BM25 sparse retrieval for hybrid search
- [ ] Add Celery/RQ for distributed workers
- [ ] Implement SHAP-based explainable risk scoring
- [ ] Add streaming responses for RAG Q&A
- [ ] Implement rate limiting on API endpoints
- [ ] Add metrics/monitoring (Prometheus, Grafana)
- [ ] Multi-language support for documents
- [ ] Fine-tune Llama2 on legal domain
- [ ] Add caching for Q&A results

---

## 👥 Contributors

- Backend Integration Team
- ClauseCare AI Development

---

## 📄 License

See [LICENSE](LICENSE) file for details.
