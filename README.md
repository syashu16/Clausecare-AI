# ClauseCare 🏛️

**Open-Source Multilingual AI Platform for Legal Document Simplification and Risk Assessment in India**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=flat&logo=fastapi)](https://fastapi.tiangolo.com)
[![Contributions Welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg?style=flat)](CONTRIBUTING.md)

---

## 🎯 Project Overview

ClauseCare is a revolutionary open-source AI platform designed to democratize legal document understanding for India's diverse population. Our mission is to bridge the digital divide in legal services by providing intelligent document processing, clause-level risk assessment, legal language simplification, and interactive Q&A capabilities across **8 Indian languages**.

### 🌟 Key Features

- **🔍 Intelligent Document Processing**: Robust OCR and parsing for PDF, DOCX, and scanned images
- **⚠️ Advanced Risk Assessment**: Clause-level risk detection with explainable AI
- **🌐 Multilingual Support**: Hindi, Tamil, Telugu, Bengali, Marathi, Gujarati, Kannada, Malayalam
- **💬 Interactive Q&A System**: RAG-powered legal document querying
- **🤖 NegotiateAI Assistant**: First autonomous legal negotiation agent
- **📱 Mobile-First Design**: Progressive Web App with offline capabilities
- **🎙️ Voice Interface**: Accessibility features for rural populations
- **🔒 Privacy-First**: Local processing options with data protection

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ClauseCare.git
   cd ClauseCare
   ```

2. **Set up backend environment**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set up frontend environment**
   ```bash
   cd ../frontend
   npm install
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Run the application**
   ```bash
   # Start backend (from backend directory)
   uvicorn main:app --reload

   # Start frontend (from frontend directory)
   npm run dev
   ```

Visit `http://localhost:3000` to access ClauseCare!

---

## 🏗️ Architecture

### Technology Stack

**Frontend:**
- HTML5, JavaScript, TailwindCSS
- Progressive Web App (PWA) with Workbox
- Mobile-responsive design

**Backend:**
- FastAPI (Python)
- Supabase (PostgreSQL)
- Upstash Redis

**AI/ML Pipeline:**
- HuggingFace Transformers
- Legal-BERT fine-tuning
- IndicTrans2 for multilingual support
- Chroma vector database for RAG
- CrewAI for autonomous agents

**Deployment:**
- Vercel/Railway
- Docker containerization
- Cloud-native architecture

### Core Components

1. **Document Processing Engine**
   - OCR with Tesseract/PaddleOCR
   - Legal-NER using CUAD dataset
   - Multi-format document support

2. **Risk Assessment Module**
   - Legal-BERT fine-tuned models
   - SHAP-based explainable AI
   - Color-coded risk visualization

3. **Language Simplification**
   - T5 transformer models
   - 50K+ complex-simple legal pairs
   - Progressive disclosure interface

4. **Multilingual Translation**
   - IndicTrans2 integration
   - Legal terminology preservation
   - Cultural adaptation

5. **RAG Q&A System**
   - Hybrid dense+sparse retrieval
   - Local Ollama/Llama2-7B deployment
   - Context-aware responses

6. **NegotiateAI Agent**
   - Multi-agent orchestration
   - Legal database research
   - Counter-proposal generation

---

## 📊 Performance Targets

| Metric | Target | Status |
|--------|--------|--------|
| Risk Assessment Accuracy | 85%+ F1 Score | 🔄 In Progress |
| Text Simplification Quality | BLEU 35+ | 🔄 In Progress |
| Translation Accuracy | BLEU 30+ per language | 🔄 In Progress |
| QA System Relevance | 80%+ | 🔄 In Progress |
| Response Time | <3 seconds | 🔄 In Progress |
| Document Processing Success | 95%+ | 🔄 In Progress |

---

## 🛣️ Development Roadmap

### Phase 1: Infrastructure (Weeks 1-3)
- [x] Project setup and environment configuration
- [ ] Document processing pipeline
- [ ] Legal-NER system development

### Phase 2: Core ML Models (Weeks 4-7)
- [ ] Legal-BERT fine-tuning
- [ ] T5 model training for simplification
- [ ] Multilingual pipeline development
- [ ] RAG system implementation

### Phase 3: Advanced Features (Weeks 8-10)
- [ ] PWA development
- [ ] Contract comparison engine
- [ ] NegotiateAI agent development

### Phase 4: Integration & Deployment (Weeks 11-12)
- [ ] Full system integration
- [ ] Production deployment
- [ ] Community features

*See [ROADMAP.md](ROADMAP.md) for detailed timeline*

---

## 🤝 Contributing

We welcome contributions from developers, legal experts, linguists, and community members! 

### How to Contribute

1. **🍴 Fork the repository**
2. **🌿 Create a feature branch** (`git checkout -b feature/AmazingFeature`)
3. **💫 Commit your changes** (`git commit -m 'Add some AmazingFeature'`)
4. **🚀 Push to the branch** (`git push origin feature/AmazingFeature`)
5. **📝 Open a Pull Request**

### Contribution Areas

- **🔧 Development**: Frontend, backend, ML models
- **🌐 Localization**: Translation and cultural adaptation
- **📚 Documentation**: User guides, API docs, tutorials
- **🧪 Testing**: Quality assurance and user testing
- **🎨 Design**: UI/UX improvements
- **⚖️ Legal Expertise**: Validation and domain knowledge

*See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines*

---

## 📖 Documentation

- [📋 API Documentation](docs/API.md)
- [🏛️ Architecture Guide](docs/ARCHITECTURE.md)
- [🚀 Deployment Guide](docs/DEPLOYMENT.md)
- [🧪 Testing Guide](docs/TESTING.md)
- [🌐 Localization Guide](docs/LOCALIZATION.md)

---

## 🌍 Social Impact

### Target Outcomes

- **📈 Legal Literacy**: 80%+ user comprehension improvement
- **💰 Economic Impact**: ₹50,000+ average annual savings per SME
- **🌏 Accessibility Reach**: Active usage across 15+ Indian states
- **👥 User Engagement**: 5,000+ documents processed monthly
- **🤝 Negotiation Success**: 60%+ AI-generated counter-proposal acceptance

### Community Features

- **🏆 Gamification**: Reputation points, badges, leaderboards
- **👥 Collaborative Review**: Community document annotation
- **📚 Knowledge Base**: Crowdsourced legal explanations
- **🎯 Feedback Loop**: Continuous improvement from user input

---

## 🔒 Privacy & Security

- **🔐 Local Processing**: Sensitive data processing on-device
- **🛡️ Data Protection**: GDPR-compliant data handling
- **🔒 Encryption**: End-to-end encryption for document storage
- **👁️ Transparency**: Open-source codebase for audit
- **⚖️ Compliance**: Legal expert validation processes

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **CUAD Dataset**: Contract Understanding Attentive Dataset
- **IndicTrans2**: AI4Bharat translation models
- **Legal-BERT**: Specialized legal language models
- **HuggingFace**: Transformer model ecosystem
- **CrewAI**: Multi-agent AI framework

---

## 📞 Contact & Support

- **📧 Email**: clausecare@example.com
- **💬 Discord**: [Join our community](https://discord.gg/clausecare)
- **🐦 Twitter**: [@ClauseCareAI](https://twitter.com/ClauseCareAI)
- **📋 Issues**: [GitHub Issues](https://github.com/yourusername/ClauseCare/issues)
- **💡 Discussions**: [GitHub Discussions](https://github.com/yourusername/ClauseCare/discussions)

---

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=yourusername/ClauseCare&type=Date)](https://star-history.com/#yourusername/ClauseCare&Date)

---

**Made with ❤️ for India's Legal Empowerment**

*ClauseCare: Democratizing Legal Understanding, One Document at a Time*