# Project Structure

```
ClauseCare/
├── README.md                    # Main project documentation
├── LICENSE                      # MIT License
├── .gitignore                  # Git ignore file
├── .env.example                # Environment variables template
├── docker-compose.yml          # Docker configuration
├── CONTRIBUTING.md             # Contribution guidelines
├── ROADMAP.md                  # Development roadmap
│
├── backend/                    # FastAPI Backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI application entry point
│   │   ├── config.py          # Configuration settings
│   │   ├── database.py        # Database connection
│   │   ├── dependencies.py    # Dependency injection
│   │   │
│   │   ├── api/               # API routes
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── auth.py
│   │   │   │   ├── documents.py
│   │   │   │   ├── risk_assessment.py
│   │   │   │   ├── translation.py
│   │   │   │   ├── simplification.py
│   │   │   │   ├── qa.py
│   │   │   │   └── negotiation.py
│   │   │   └── deps.py
│   │   │
│   │   ├── core/              # Core functionality
│   │   │   ├── __init__.py
│   │   │   ├── security.py
│   │   │   ├── config.py
│   │   │   └── logging.py
│   │   │
│   │   ├── models/            # Database models
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── document.py
│   │   │   ├── risk_assessment.py
│   │   │   └── translation.py
│   │   │
│   │   ├── schemas/           # Pydantic schemas
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── document.py
│   │   │   ├── risk.py
│   │   │   └── translation.py
│   │   │
│   │   ├── services/          # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── document_processor.py
│   │   │   ├── risk_assessor.py
│   │   │   ├── text_simplifier.py
│   │   │   ├── translator.py
│   │   │   ├── qa_engine.py
│   │   │   └── negotiation_agent.py
│   │   │
│   │   ├── ml/                # Machine Learning modules
│   │   │   ├── __init__.py
│   │   │   ├── models/
│   │   │   │   ├── legal_bert.py
│   │   │   │   ├── t5_simplifier.py
│   │   │   │   ├── indictrans2.py
│   │   │   │   └── rag_system.py
│   │   │   ├── preprocessing/
│   │   │   │   ├── ocr.py
│   │   │   │   ├── ner.py
│   │   │   │   └── text_cleaning.py
│   │   │   └── utils/
│   │   │       ├── model_loader.py
│   │   │       ├── tokenizers.py
│   │   │       └── embeddings.py
│   │   │
│   │   ├── agents/            # AI Agents (CrewAI)
│   │   │   ├── __init__.py
│   │   │   ├── analysis_agent.py
│   │   │   ├── research_agent.py
│   │   │   ├── strategy_agent.py
│   │   │   ├── learning_agent.py
│   │   │   └── orchestrator.py
│   │   │
│   │   └── utils/             # Utility functions
│   │       ├── __init__.py
│   │       ├── file_handler.py
│   │       ├── validation.py
│   │       ├── encryption.py
│   │       └── helpers.py
│   │
│   ├── requirements.txt       # Python dependencies
│   ├── Dockerfile            # Docker configuration
│   └── pytest.ini           # Test configuration
│
├── frontend/                 # Frontend Application
│   ├── public/
│   │   ├── index.html
│   │   ├── manifest.json     # PWA manifest
│   │   ├── sw.js            # Service worker
│   │   └── icons/           # App icons
│   │
│   ├── src/
│   │   ├── components/      # UI components
│   │   │   ├── common/
│   │   │   ├── document/
│   │   │   ├── risk/
│   │   │   ├── translation/
│   │   │   └── qa/
│   │   │
│   │   ├── pages/           # Page components
│   │   │   ├── home/
│   │   │   ├── dashboard/
│   │   │   ├── upload/
│   │   │   ├── analysis/
│   │   │   └── negotiation/
│   │   │
│   │   ├── services/        # API services
│   │   │   ├── api.js
│   │   │   ├── auth.js
│   │   │   ├── documents.js
│   │   │   └── utils.js
│   │   │
│   │   ├── utils/           # Utility functions
│   │   │   ├── constants.js
│   │   │   ├── helpers.js
│   │   │   └── validation.js
│   │   │
│   │   ├── styles/          # CSS styles
│   │   │   ├── globals.css
│   │   │   ├── components.css
│   │   │   └── tailwind.css
│   │   │
│   │   └── assets/          # Static assets
│   │       ├── images/
│   │       ├── icons/
│   │       └── fonts/
│   │
│   ├── package.json         # Node.js dependencies
│   ├── tailwind.config.js   # Tailwind CSS configuration
│   ├── workbox-config.js    # PWA configuration
│   └── webpack.config.js    # Build configuration
│
├── models/                  # ML Model Storage
│   ├── legal_bert/         # Legal-BERT models
│   ├── t5_simplifier/      # T5 simplification models
│   ├── indictrans2/        # Translation models
│   ├── embeddings/         # Vector embeddings
│   └── checkpoints/        # Model checkpoints
│
├── data/                   # Data Storage
│   ├── raw/               # Raw datasets
│   │   ├── cuad/         # CUAD dataset
│   │   ├── ledgar/       # LEDGAR dataset
│   │   └── milpac/       # MILPaC dataset
│   ├── processed/        # Processed data
│   ├── embeddings/       # Vector embeddings
│   └── knowledge_base/   # Legal knowledge base
│
├── docs/                   # Documentation
│   ├── API.md             # API documentation
│   ├── ARCHITECTURE.md    # System architecture
│   ├── DEPLOYMENT.md      # Deployment guide
│   ├── TESTING.md         # Testing guide
│   ├── LOCALIZATION.md    # Localization guide
│   ├── ML_MODELS.md       # ML model documentation
│   └── USER_GUIDE.md      # User guide
│
├── tests/                  # Test Suite
│   ├── unit/              # Unit tests
│   │   ├── test_api/
│   │   ├── test_services/
│   │   └── test_models/
│   ├── integration/       # Integration tests
│   ├── e2e/              # End-to-end tests
│   └── fixtures/         # Test fixtures
│
├── scripts/               # Utility Scripts
│   ├── setup.py          # Environment setup
│   ├── train_models.py   # Model training
│   ├── data_pipeline.py  # Data processing
│   └── deployment.py     # Deployment scripts
│
├── config/                # Configuration Files
│   ├── development.yml    # Development config
│   ├── production.yml     # Production config
│   ├── docker/           # Docker configurations
│   └── nginx/            # Nginx configuration
│
└── .github/               # GitHub Configuration
    ├── workflows/         # GitHub Actions
    │   ├── ci.yml
    │   ├── cd.yml
    │   └── tests.yml
    ├── ISSUE_TEMPLATE/    # Issue templates
    └── PULL_REQUEST_TEMPLATE.md
```

## Directory Descriptions

### Backend (`/backend`)
Contains the FastAPI backend application with ML services, API endpoints, and business logic.

### Frontend (`/frontend`)
Progressive Web Application built with vanilla JavaScript and TailwindCSS for mobile-first design.

### Models (`/models`)
Storage for trained ML models including Legal-BERT, T5 simplifiers, and translation models.

### Data (`/data`)
Dataset storage and processing pipeline for legal documents and training data.

### Documentation (`/docs`)
Comprehensive documentation including API specs, architecture guides, and user manuals.

### Tests (`/tests`)
Complete test suite with unit, integration, and end-to-end testing capabilities.

## Key Features by Directory

- **Document Processing**: OCR, NER, and classification in `/backend/ml/preprocessing/`
- **Risk Assessment**: Legal-BERT models in `/backend/services/risk_assessor.py`
- **Multilingual Support**: IndicTrans2 integration in `/backend/ml/models/indictrans2.py`
- **RAG System**: Q&A engine in `/backend/services/qa_engine.py`
- **AI Agents**: NegotiateAI in `/backend/agents/`
- **PWA Features**: Service worker and offline capabilities in `/frontend/public/`