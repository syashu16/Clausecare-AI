# ClauseCare API Documentation 📚

## Table of Contents
- [Overview](#overview)
- [Authentication](#authentication)
- [Base URLs](#base-urls)
- [Core Endpoints](#core-endpoints)
- [Error Handling](#error-handling)
- [Rate Limiting](#rate-limiting)
- [SDKs & Libraries](#sdks--libraries)

---

## Overview

The ClauseCare API provides comprehensive access to legal document processing, risk assessment, translation, and AI-powered analysis capabilities. Built on FastAPI, it offers high performance, automatic OpenAPI documentation, and type-safe interactions.

### API Features
- **🔐 Secure Authentication**: JWT-based authentication with refresh tokens
- **📄 Document Processing**: OCR, parsing, and metadata extraction
- **⚠️ Risk Assessment**: AI-powered clause-level risk analysis
- **🌐 Multilingual Support**: Translation across 8+ Indian languages
- **💬 Interactive Q&A**: RAG-powered document querying
- **🤖 AI Agents**: Autonomous negotiation assistance
- **📊 Analytics**: Usage statistics and performance metrics

---

## Authentication

### JWT Authentication

All API endpoints (except public ones) require authentication via JWT tokens.

#### Authentication Flow
```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "secure_password"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

#### Using the Token
```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
```

### Token Refresh
```http
POST /auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

---

## Base URLs

- **Production**: `https://api.clausecare.app/v1`
- **Staging**: `https://staging-api.clausecare.app/v1`
- **Local Development**: `http://localhost:8000/v1`

---

## Core Endpoints

### 🔐 Authentication Endpoints

#### Register User
```http
POST /auth/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "secure_password",
  "full_name": "John Doe",
  "preferred_language": "en"
}
```

**Response:**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2024-01-15T10:30:00Z"
}
```

#### Login
```http
POST /auth/login
```

#### Logout
```http
POST /auth/logout
```

---

### 📄 Document Management

#### Upload Document
```http
POST /documents/upload
Content-Type: multipart/form-data
```

**Request:**
```
file: [binary file data]
filename: contract.pdf
language: en
document_type: contract
```

**Response:**
```json
{
  "id": "doc_uuid",
  "filename": "contract.pdf",
  "file_size": 1024000,
  "document_type": "contract",
  "language": "en",
  "status": "processing",
  "upload_time": "2024-01-15T10:30:00Z",
  "processing_stages": {
    "ocr": "pending",
    "ner": "pending",
    "risk_assessment": "pending"
  }
}
```

#### Get Document
```http
GET /documents/{document_id}
```

**Response:**
```json
{
  "id": "doc_uuid",
  "filename": "contract.pdf",
  "content": "Full extracted text...",
  "metadata": {
    "pages": 5,
    "word_count": 1500,
    "language": "en",
    "confidence": 0.95
  },
  "entities": [
    {
      "text": "ABC Corporation",
      "label": "ORGANIZATION",
      "start": 100,
      "end": 115,
      "confidence": 0.99
    }
  ],
  "clauses": [
    {
      "id": "clause_1",
      "text": "This agreement shall be governed by...",
      "type": "governing_law",
      "start": 200,
      "end": 300
    }
  ],
  "status": "completed",
  "processed_at": "2024-01-15T10:35:00Z"
}
```

#### List Documents
```http
GET /documents?page=1&limit=10&status=completed
```

#### Delete Document
```http
DELETE /documents/{document_id}
```

---

### ⚠️ Risk Assessment

#### Analyze Document Risk
```http
POST /risk/analyze/{document_id}
```

**Response:**
```json
{
  "document_id": "doc_uuid",
  "overall_risk_score": 0.75,
  "risk_level": "high",
  "clause_risks": [
    {
      "clause_id": "clause_1",
      "risk_score": 0.85,
      "risk_categories": {
        "financial": 0.9,
        "legal": 0.8,
        "temporal": 0.7,
        "termination": 0.6
      },
      "explanation": {
        "risk_factors": [
          "Unlimited liability clause",
          "Vague termination conditions"
        ],
        "recommendations": [
          "Add liability cap",
          "Define clear termination process"
        ],
        "severity": "high",
        "confidence": 0.92
      },
      "shap_values": {
        "top_features": [
          {"feature": "unlimited", "impact": 0.15},
          {"feature": "liability", "impact": 0.12},
          {"feature": "indemnify", "impact": 0.08}
        ]
      }
    }
  ],
  "summary": {
    "high_risk_clauses": 3,
    "medium_risk_clauses": 5,
    "low_risk_clauses": 12,
    "total_clauses": 20
  },
  "analyzed_at": "2024-01-15T10:40:00Z"
}
```

#### Get Risk History
```http
GET /risk/history/{document_id}
```

---

### 🌐 Translation Services

#### Translate Text
```http
POST /translate
```

**Request Body:**
```json
{
  "text": "This agreement shall be governed by the laws of India.",
  "source_language": "en",
  "target_language": "hi",
  "document_id": "doc_uuid",
  "preserve_legal_terms": true
}
```

**Response:**
```json
{
  "translated_text": "यह समझौता भारत के कानूनों द्वारा शासित होगा।",
  "source_language": "en",
  "target_language": "hi",
  "confidence": 0.95,
  "legal_terms_preserved": [
    {
      "original": "agreement",
      "preserved": true,
      "reason": "legal_terminology"
    }
  ],
  "translation_time": 1.2,
  "model_used": "indictrans2"
}
```

#### Translate Document
```http
POST /translate/document/{document_id}
```

**Request Body:**
```json
{
  "target_language": "hi",
  "preserve_formatting": true,
  "translate_metadata": false
}
```

#### Get Supported Languages
```http
GET /translate/languages
```

**Response:**
```json
{
  "supported_languages": [
    {"code": "en", "name": "English", "native_name": "English"},
    {"code": "hi", "name": "Hindi", "native_name": "हिन्दी"},
    {"code": "ta", "name": "Tamil", "native_name": "தமிழ்"},
    {"code": "te", "name": "Telugu", "native_name": "తెలుగు"},
    {"code": "bn", "name": "Bengali", "native_name": "বাংলা"},
    {"code": "mr", "name": "Marathi", "native_name": "मराठी"},
    {"code": "gu", "name": "Gujarati", "native_name": "ગુજરાતી"},
    {"code": "kn", "name": "Kannada", "native_name": "ಕನ್ನಡ"},
    {"code": "ml", "name": "Malayalam", "native_name": "മലയാളം"}
  ]
}
```

---

### 💡 Text Simplification

#### Simplify Text
```http
POST /simplify
```

**Request Body:**
```json
{
  "text": "The aforementioned party hereby agrees to indemnify and hold harmless...",
  "target_language": "en",
  "simplification_level": "basic",
  "preserve_legal_meaning": true,
  "document_id": "doc_uuid"
}
```

**Response:**
```json
{
  "simplified_text": "The party mentioned above agrees to protect and not hold responsible...",
  "original_text": "The aforementioned party hereby agrees to indemnify and hold harmless...",
  "simplification_level": "basic",
  "legal_meaning_preserved": true,
  "readability_scores": {
    "original": {
      "flesch_kincaid": 16.2,
      "reading_level": "graduate"
    },
    "simplified": {
      "flesch_kincaid": 8.5,
      "reading_level": "8th_grade"
    }
  },
  "confidence": 0.88,
  "processing_time": 0.8
}
```

#### Simplify Document
```http
POST /simplify/document/{document_id}
```

---

### 💬 Q&A System

#### Ask Question
```http
POST /qa/ask
```

**Request Body:**
```json
{
  "question": "What are the termination conditions in this contract?",
  "document_id": "doc_uuid",
  "language": "en",
  "context_length": 1000
}
```

**Response:**
```json
{
  "answer": "The contract can be terminated by either party with 30 days written notice. Additionally, immediate termination is allowed in case of material breach that remains uncured for 15 days after written notice.",
  "confidence": 0.92,
  "sources": [
    {
      "clause_id": "clause_15",
      "text": "Either party may terminate this Agreement...",
      "relevance_score": 0.95,
      "page": 3
    }
  ],
  "related_questions": [
    "What constitutes a material breach?",
    "What notice period is required for termination?",
    "Are there any penalties for early termination?"
  ],
  "response_time": 2.1
}
```

#### Get Conversation History
```http
GET /qa/history/{document_id}?limit=10
```

---

### 🤖 NegotiateAI Agent

#### Start Negotiation Session
```http
POST /negotiate/session
```

**Request Body:**
```json
{
  "document_id": "doc_uuid",
  "negotiation_goals": [
    "Reduce liability exposure",
    "Improve payment terms",
    "Add termination flexibility"
  ],
  "priority_clauses": ["clause_5", "clause_12", "clause_18"]
}
```

**Response:**
```json
{
  "session_id": "neg_session_uuid",
  "status": "active",
  "analysis": {
    "problematic_clauses": [
      {
        "clause_id": "clause_5",
        "issue": "Unlimited liability",
        "risk_level": "high",
        "suggested_changes": [
          "Add liability cap of $1M",
          "Exclude consequential damages"
        ]
      }
    ],
    "negotiation_strategy": "collaborative",
    "estimated_success_rate": 0.75
  },
  "created_at": "2024-01-15T11:00:00Z"
}
```

#### Get Negotiation Recommendations
```http
GET /negotiate/recommendations/{session_id}
```

#### Generate Counter-Proposal
```http
POST /negotiate/counter-proposal/{session_id}
```

---

### 📊 Analytics & Reporting

#### Get Usage Statistics
```http
GET /analytics/usage?period=30d
```

**Response:**
```json
{
  "period": "30d",
  "documents_processed": 1250,
  "risk_assessments": 980,
  "translations": 560,
  "qa_queries": 2340,
  "negotiation_sessions": 125,
  "average_processing_time": 2.8,
  "user_satisfaction": 4.6,
  "top_languages": [
    {"language": "en", "usage": 45.2},
    {"language": "hi", "usage": 23.1},
    {"language": "ta", "usage": 12.8}
  ]
}
```

#### Get Model Performance
```http
GET /analytics/model-performance
```

---

## Error Handling

### Standard Error Response
```json
{
  "error": {
    "code": "DOCUMENT_NOT_FOUND",
    "message": "The requested document was not found",
    "details": {
      "document_id": "doc_uuid",
      "user_id": "user_uuid"
    },
    "timestamp": "2024-01-15T10:30:00Z",
    "request_id": "req_uuid"
  }
}
```

### Common Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `INVALID_TOKEN` | 401 | Authentication token is invalid or expired |
| `INSUFFICIENT_PERMISSIONS` | 403 | User lacks required permissions |
| `DOCUMENT_NOT_FOUND` | 404 | Requested document doesn't exist |
| `UNSUPPORTED_FILE_TYPE` | 422 | File type not supported for processing |
| `PROCESSING_FAILED` | 500 | Document processing encountered an error |
| `MODEL_UNAVAILABLE` | 503 | AI model temporarily unavailable |
| `RATE_LIMIT_EXCEEDED` | 429 | API rate limit exceeded |

---

## Rate Limiting

### Default Limits
- **Free Tier**: 100 requests/hour, 10 documents/day
- **Pro Tier**: 1000 requests/hour, 100 documents/day
- **Enterprise**: Custom limits

### Rate Limit Headers
```http
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1642262400
X-RateLimit-RetryAfter: 3600
```

---

## SDKs & Libraries

### Official SDKs

#### Python SDK
```bash
pip install clausecare-python
```

```python
from clausecare import ClauseCareClient

client = ClauseCareClient(api_key="your_api_key")

# Upload and analyze document
document = client.documents.upload("contract.pdf")
risk_analysis = client.risk.analyze(document.id)
print(f"Risk Score: {risk_analysis.overall_risk_score}")
```

#### JavaScript SDK
```bash
npm install clausecare-js
```

```javascript
import { ClauseCareClient } from 'clausecare-js';

const client = new ClauseCareClient({ apiKey: 'your_api_key' });

// Translate text
const translation = await client.translate({
  text: 'Legal contract text',
  targetLanguage: 'hi'
});
console.log(translation.translatedText);
```

### Community SDKs
- **Go**: `go get github.com/community/clausecare-go`
- **Ruby**: `gem install clausecare-ruby`
- **PHP**: `composer require clausecare/php-sdk`

---

## Webhooks

### Webhook Events
- `document.processing.completed`
- `document.processing.failed`
- `risk.analysis.completed`
- `translation.completed`
- `negotiation.session.updated`

### Webhook Configuration
```http
POST /webhooks
```

**Request Body:**
```json
{
  "url": "https://yourapp.com/webhooks/clausecare",
  "events": ["document.processing.completed"],
  "secret": "webhook_secret"
}
```

### Webhook Payload
```json
{
  "event": "document.processing.completed",
  "data": {
    "document_id": "doc_uuid",
    "status": "completed",
    "processing_time": 45.2
  },
  "timestamp": "2024-01-15T10:30:00Z",
  "signature": "sha256=signature_hash"
}
```

---

## Interactive API Explorer

Visit our interactive API documentation at:
- **Production**: `https://api.clausecare.app/docs`
- **Staging**: `https://staging-api.clausecare.app/docs`

Features:
- **Try It Out**: Execute API calls directly from the browser
- **Authentication**: Built-in token management
- **Code Generation**: Auto-generate code samples
- **Schema Validation**: Real-time request validation

---

## Support & Resources

- **📚 Developer Guides**: [docs.clausecare.app](https://docs.clausecare.app)
- **💬 Discord Community**: [discord.gg/clausecare](https://discord.gg/clausecare)
- **🐛 Bug Reports**: [github.com/clausecare/issues](https://github.com/clausecare/issues)
- **📧 API Support**: api-support@clausecare.app

---

*Last Updated: December 2024*