from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'uploads'

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    """Home page with glassmorphic design"""
    return render_template('index.html')

@app.route('/upload')
def upload():
    """Upload page"""
    return render_template('upload.html')

# Individual feature pages
@app.route('/features/document-processing')
def document_processing():
    """Document Processing feature page"""
    return render_template('features/document-processing.html')

@app.route('/features/risk-assessment')
def risk_assessment():
    """Risk Assessment feature page"""
    return render_template('features/risk-assessment.html')

@app.route('/features/translation')
def translation():
    """Translation feature page"""
    return render_template('features/translation.html')

@app.route('/features/simplification')
def simplification():
    """Text Simplification feature page"""
    return render_template('features/simplification.html')

@app.route('/features/qa')
def qa():
    """Q&A feature page"""
    return render_template('features/qa.html')

@app.route('/features/negotiate-ai')
def negotiate_ai():
    """NegotiateAI feature page"""
    return render_template('features/negotiate-ai.html')

# Create simple placeholder templates for missing pages
@app.route('/features')
def features():
    """Features page"""
    return render_template('features.html')

@app.route('/demo')
def demo():
    """Demo page"""
    return render_template('demo.html')

@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@app.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')

# API endpoints for frontend functionality
@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file selected'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    # For now, just return success
    return jsonify({
        'success': True,
        'message': 'File uploaded successfully',
        'filename': file.filename
    })

@app.route('/api/analyze', methods=['POST'])
def analyze_document():
    """Analyze uploaded document"""
    # Simulate analysis process
    return jsonify({
        'success': True,
        'analysis': {
            'risk_score': 7.8,
            'complexity': 'Medium',
            'issues': [
                'Ambiguous termination clause',
                'Missing liability limits'
            ],
            'recommendations': [
                'Add specific termination conditions',
                'Include liability caps'
            ]
        }
    })

@app.route('/api/translate', methods=['POST'])
def translate_text():
    """Translate text to different languages"""
    data = request.get_json()
    text = data.get('text', '')
    target_lang = data.get('target_lang', 'hi')
    
    # Simulate translation
    return jsonify({
        'success': True,
        'translated_text': f"[Translated to {target_lang}] {text}",
        'source_lang': 'en',
        'target_lang': target_lang
    })

@app.route('/api/simplify', methods=['POST'])
def simplify_text():
    """Simplify legal text"""
    data = request.get_json()
    text = data.get('text', '')
    
    # Simulate text simplification
    return jsonify({
        'success': True,
        'simplified_text': f"Simplified version: {text[:100]}...",
        'complexity_reduction': '65%'
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)