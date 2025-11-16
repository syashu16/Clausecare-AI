"""
ClauseCare Flask Application - Integrated Backend
Combines frontend routes with database-backed API endpoints
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add models directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'models'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB per SRS

# Enable CORS
CORS(app)

# Create upload directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ============================================================================
# Initialize Backend Services
# ============================================================================

db_manager = None
chroma_service = None
document_service = None
worker_pool = None

try:
    from backend.database import DatabaseManager
    from backend.chroma_ingest import ChromaIngestService
    from backend.routes import api_bp, init_api_services
    from backend.auth import create_auth_routes
    from backend.worker import ThreadedWorkerPool
    
    # Initialize database
    database_url = os.getenv('DATABASE_URL')
    if database_url:
        db_manager = DatabaseManager(database_url)
        print("✓ Database connection initialized")
    else:
        print("⚠ DATABASE_URL not set - backend features disabled")
    
    # Initialize Chroma
    chroma_host = os.getenv('CHROMA_HOST', 'localhost')
    chroma_port = int(os.getenv('CHROMA_PORT', 8000))
    chroma_collection = os.getenv('CHROMA_COLLECTION_NAME', 'legal_documents')
    
    try:
        chroma_service = ChromaIngestService(
            host=chroma_host,
            port=chroma_port,
            collection_name=chroma_collection
        )
        print("✓ Chroma vector DB initialized")
    except Exception as e:
        print(f"⚠ Chroma initialization failed: {e}")
    
    # Initialize API services
    if db_manager and chroma_service:
        init_api_services(db_manager, chroma_service)
        app.register_blueprint(api_bp)
        print("✓ API routes registered")
        
        # Initialize auth routes
        create_auth_routes(app, db_manager)
        print("✓ Auth routes registered")
        
        # Start background worker if enabled
        if os.getenv('ENABLE_ASYNC_PROCESSING', 'True').lower() == 'true':
            num_workers = int(os.getenv('NUM_WORKERS', 2))
            worker_pool = ThreadedWorkerPool(db_manager, chroma_service, num_workers=num_workers)
            worker_pool.start()
            print(f"✓ Background worker pool started ({num_workers} workers)")
    
except Exception as e:
    print(f"⚠ Backend initialization failed: {e}")

# ============================================================================
# Initialize AI Systems (Legacy)
# ============================================================================

text_simplifier = None
document_processor = None
crewai_system = None
negotiate_ai_system = None
rag_qa_system = None

try:
    from text_simplification import TextSimplifier
    text_simplifier = TextSimplifier()
    print("✓ Text simplification initialized")
except Exception as e:
    print(f"⚠ Text simplification not available: {e}")

try:
    from advanced_document_processing import create_document_processor
    document_processor = create_document_processor({
        'ocr_enabled': True,
        'extract_tables': True,
        'analyze_structure': True,
        'extract_metadata': True
    })
    print("✓ Advanced document processing initialized")
except Exception as e:
    print(f"⚠ Advanced document processing not available: {e}")

try:
    from crewai_agents import ClauseCareCrewAI
    crewai_system = ClauseCareCrewAI()
    print("✓ CrewAI multi-agent system initialized")
except Exception as e:
    print(f"⚠ CrewAI not available: {e}")

try:
    from negotiate_ai import NegotiateAI
    negotiate_ai_system = NegotiateAI()
    print("✓ NegotiateAI + Ollama system initialized")
except Exception as e:
    print(f"⚠ NegotiateAI not available: {e}")

try:
    from rag_qa_ollama import ClauseCareRAGQA
    rag_qa_system = ClauseCareRAGQA()
    print("✓ RAG Q&A + Ollama system initialized")
except Exception as e:
    print(f"⚠ RAG Q&A not available: {e}")

print(f"\n🚀 ClauseCare Systems Status:")
print(f"  Database: {'✓' if db_manager else '✗'}")
print(f"  Chroma Vector DB: {'✓' if chroma_service else '✗'}")
print(f"  API Routes: {'✓' if db_manager and chroma_service else '✗'}")
print(f"  Text Simplification: {'✓' if text_simplifier else '✗'}")
print(f"  Advanced Doc Processing: {'✓' if document_processor else '✗'}")
print(f"  CrewAI Multi-Agent: {'✓' if crewai_system else '✗'}")
print(f"  NegotiateAI + Ollama: {'✓' if negotiate_ai_system else '✗'}")
print(f"  RAG Q&A + Ollama: {'✓' if rag_qa_system else '✗'}")
print()

# ============================================================================
# Frontend Routes
# ============================================================================

@app.route('/')
def index():
    """Homepage"""
    return render_template('index.html')

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@app.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')

@app.route('/features')
def features():
    """Features page"""
    return render_template('features.html')

@app.route('/demo')
def demo():
    """Demo page"""
    return render_template('demo.html')

@app.route('/upload')
def upload():
    """Upload page"""
    return render_template('upload.html')

# Feature-specific pages
@app.route('/features/document-processing')
def feature_doc_processing():
    return render_template('features/document-processing.html')

@app.route('/features/advanced-processing')
def feature_advanced_processing():
    return render_template('features/advanced-processing.html')

@app.route('/features/negotiate-ai')
def feature_negotiate_ai():
    return render_template('features/negotiate-ai.html')

@app.route('/features/qa')
def feature_qa():
    return render_template('features/qa.html')

@app.route('/features/risk-assessment')
def feature_risk():
    return render_template('features/risk-assessment.html')

@app.route('/features/simplification')
def feature_simplification():
    return render_template('features/simplification.html')

@app.route('/features/translation')
def feature_translation():
    return render_template('features/translation.html')

# ============================================================================
# Legacy API Routes (for backward compatibility)
# ============================================================================

def safe_read_file(file):
    """Safely read uploaded file content"""
    try:
        if not file or not file.filename:
            return None, "No file provided"
        
        filename = file.filename
        
        # Try to read as text
        if filename.lower().endswith(('.txt', '.md')):
            content = file.read().decode('utf-8', errors='ignore')
            return content, None
        
        # For other files, return raw bytes
        content = file.read()
        return content, None
        
    except Exception as e:
        return None, f"Error reading file: {str(e)}"

@app.route('/api/negotiate-ai/analyze', methods=['POST'])
def negotiate_ai_analyze():
    """NegotiateAI contract analysis endpoint (legacy)"""
    if not negotiate_ai_system:
        return jsonify({
            'error': 'NegotiateAI system not available',
            'status': 'unavailable'
        }), 503
    
    try:
        if 'file' in request.files:
            file = request.files['file']
            content, error = safe_read_file(file)
            if error:
                return jsonify({'error': error}), 400
            contract_text = content.decode('utf-8') if isinstance(content, bytes) else content
        elif 'contract_text' in request.form:
            contract_text = request.form['contract_text']
        else:
            return jsonify({'error': 'No contract provided'}), 400
        
        analysis = negotiate_ai_system.analyze_contract(contract_text)
        return jsonify(analysis)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/system-status', methods=['GET'])
def system_status():
    """System status endpoint"""
    from backend.ollama_client import get_ollama_client
    
    ollama_healthy = False
    try:
        ollama = get_ollama_client()
        ollama_healthy = ollama.health_check()
    except:
        pass
    
    return jsonify({
        'status': 'operational',
        'services': {
            'database': db_manager is not None,
            'chroma_db': chroma_service is not None,
            'ollama_llm': ollama_healthy,
            'background_worker': worker_pool is not None,
            'text_simplification': text_simplifier is not None,
            'document_processing': document_processor is not None,
            'crewai': crewai_system is not None,
            'negotiate_ai': negotiate_ai_system is not None,
            'rag_qa': rag_qa_system is not None
        },
        'api_endpoints': {
            'backend_api': db_manager is not None and chroma_service is not None,
            'auth_api': db_manager is not None,
            'legacy_api': True
        }
    })

# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Endpoint not found'}), 404
    return render_template('index.html'), 404

@app.errorhandler(500)
def internal_error(error):
    if request.path.startswith('/api/'):
        return jsonify({'error': 'Internal server error'}), 500
    return render_template('index.html'), 500

@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({
        'error': 'File too large',
        'message': 'Maximum file size is 50MB'
    }), 413

# ============================================================================
# Run Application
# ============================================================================

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('DEBUG', 'True').lower() == 'true'
    
    print(f"\n🌐 Starting ClauseCare on http://127.0.0.1:{port}")
    print(f"   Debug mode: {debug}")
    print(f"   API endpoints: http://127.0.0.1:{port}/api/*")
    print(f"   Health check: http://127.0.0.1:{port}/api/health")
    print()
    
    app.run(host='0.0.0.0', port=port, debug=debug)
