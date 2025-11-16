"""
Flask API Routes for ClauseCare Backend
Wires endpoints to database, Chroma vector DB, and Ollama LLM
"""

import os
import time
import uuid as uuid_lib
import json
from flask import Blueprint, request, jsonify
from typing import Optional, List, Dict, Any

from backend.database import (
    DatabaseManager, Document, Clause, RiskAssessment, 
    QAHistory, ProcessingJob, User
)
from backend.chroma_ingest import ChromaIngestService
from backend.document_service import DocumentUploadService
from backend.ollama_client import get_ollama_client
from backend.risk_assessor import get_risk_assessor
from backend.auth import require_auth

# Create Blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')

# Initialize services (will be set by app)
db_manager: Optional[DatabaseManager] = None
chroma_service: Optional[ChromaIngestService] = None
document_service: Optional[DocumentUploadService] = None
ollama_client = None
risk_assessor = None


def init_api_services(db: DatabaseManager, chroma: ChromaIngestService):
    """Initialize API services"""
    global db_manager, chroma_service, document_service, ollama_client, risk_assessor
    db_manager = db
    chroma_service = chroma
    document_service = DocumentUploadService(db, chroma)
    ollama_client = get_ollama_client()
    risk_assessor = get_risk_assessor()


# ============================================================================
# Helper Functions
# ============================================================================

def _rerank_by_lexical(question: str, results: List[Dict]) -> List[Dict]:
    """
    Rerank search results by counting question keywords in result text
    
    Args:
        question: The user's question
        results: List of search results from Chroma
        
    Returns:
        Reranked list of results (higher lexical match = higher rank)
    """
    # Extract keywords from question (simple tokenization)
    question_lower = question.lower()
    # Remove common stop words
    stop_words = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'what', 'which', 
                  'who', 'when', 'where', 'how', 'why', 'in', 'on', 'at', 'to',
                  'for', 'of', 'and', 'or', 'but', 'not', 'with', 'from', 'by'}
    
    keywords = [word.strip('.,!?;:') for word in question_lower.split() 
                if word.strip('.,!?;:') not in stop_words and len(word) > 2]
    
    # Score each result by keyword matches
    scored_results = []
    for result in results:
        text_lower = result['text'].lower()
        
        # Count keyword occurrences
        match_count = sum(text_lower.count(keyword) for keyword in keywords)
        
        # Combine with original cosine similarity (distance)
        # Lower distance = better cosine match
        cosine_score = 1.0 - result.get('distance', 0.5)  # Convert distance to similarity
        lexical_score = match_count / max(len(keywords), 1)  # Normalize by keyword count
        
        # Combined score: 70% cosine, 30% lexical
        combined_score = 0.7 * cosine_score + 0.3 * lexical_score
        
        scored_results.append({
            **result,
            'combined_score': combined_score,
            'lexical_score': lexical_score
        })
    
    # Sort by combined score (descending)
    scored_results.sort(key=lambda x: x['combined_score'], reverse=True)
    
    return scored_results


# ============================================================================
# Document Upload & Management Routes
# ============================================================================

@api_bp.route('/documents/upload', methods=['POST'])
@require_auth
def upload_document():
    """
    Upload a document for processing
    
    Request:
        - file: Document file (multipart/form-data)
        - document_type: Optional document type
        - metadata: Optional JSON metadata
        
    Response:
        {
            "status": "success",
            "document_id": "uuid",
            "job_id": "uuid",
            "filename": "contract.pdf",
            "message": "Document uploaded successfully"
        }
    """
    # Check if file is in request
    if 'file' not in request.files:
        return jsonify({
            'error': 'No file provided',
            'message': 'Please upload a file using the "file" field'
        }), 400
    
    file = request.files['file']
    document_type = request.form.get('document_type')
    
    # Parse metadata if provided
    metadata = None
    if 'metadata' in request.form:
        try:
            import json
            metadata = json.loads(request.form['metadata'])
        except:
            pass
    
    # Upload document
    success, response = document_service.upload_document(
        file=file,
        user_id=request.user_id,
        document_type=document_type,
        metadata=metadata
    )
    
    status_code = 201 if success else 400
    return jsonify(response), status_code


@api_bp.route('/documents/<document_id>/status', methods=['GET'])
@require_auth
def get_document_status(document_id: str):
    """
    Get processing status of a document
    
    Response:
        {
            "status": "success",
            "document_id": "uuid",
            "filename": "contract.pdf",
            "processing_status": "completed",
            "total_clauses": 42,
            "job": {...}
        }
    """
    success, response = document_service.get_document_status(
        document_id=document_id,
        user_id=request.user_id
    )
    
    status_code = 200 if success else 404
    return jsonify(response), status_code


@api_bp.route('/documents', methods=['GET'])
@require_auth
def list_documents():
    """
    List all documents for the authenticated user
    
    Query params:
        - limit: Max documents to return (default 50)
        - offset: Pagination offset (default 0)
        - status: Filter by status (optional)
        
    Response:
        {
            "status": "success",
            "total_count": 100,
            "documents": [...]
        }
    """
    limit = int(request.args.get('limit', 50))
    offset = int(request.args.get('offset', 0))
    status_filter = request.args.get('status')
    
    success, response = document_service.list_user_documents(
        user_id=request.user_id,
        limit=min(limit, 100),  # Cap at 100
        offset=offset,
        status_filter=status_filter
    )
    
    return jsonify(response), 200


@api_bp.route('/documents/<document_id>/analysis', methods=['GET'])
@require_auth
def get_document_analysis(document_id: str):
    """
    Get full analysis results for a document
    
    Response:
        {
            "status": "success",
            "document_id": "uuid",
            "clauses": [...],
            "risk_summary": {...},
            "statistics": {...}
        }
    """
    try:
        import uuid as uuid_lib
        from backend.database import Document, Clause, RiskAssessment
        
        with db_manager.get_session() as session:
            # Get document
            document = session.query(Document).filter_by(
                id=uuid_lib.UUID(document_id)
            ).first()
            
            if not document:
                return jsonify({'error': 'Document not found'}), 404
            
            # Check authorization
            if str(document.user_id) != request.user_id:
                return jsonify({'error': 'Unauthorized'}), 403
            
            # Get clauses
            clauses = session.query(Clause).filter_by(
                document_id=document.id
            ).order_by(Clause.sequence).all()
            
            clauses_data = []
            for clause in clauses:
                clause_dict = {
                    'clause_id': str(clause.id),
                    'clause_type': clause.clause_type,
                    'clause_text': clause.clause_text,
                    'sequence': clause.sequence,
                    'page_number': clause.page_number,
                    'confidence': clause.confidence
                }
                
                # Get risk assessment if exists
                risk = session.query(RiskAssessment).filter_by(
                    clause_id=clause.id
                ).first()
                
                if risk:
                    clause_dict['risk'] = {
                        'risk_level': risk.risk_level,
                        'risk_score': risk.risk_score,
                        'risk_factors': risk.risk_factors,
                        'recommendation': risk.recommendation
                    }
                
                clauses_data.append(clause_dict)
            
            # Calculate statistics
            risk_summary = {
                'total_clauses': len(clauses_data),
                'high_risk': sum(1 for c in clauses_data if c.get('risk', {}).get('risk_level') == 'high'),
                'medium_risk': sum(1 for c in clauses_data if c.get('risk', {}).get('risk_level') == 'medium'),
                'low_risk': sum(1 for c in clauses_data if c.get('risk', {}).get('risk_level') == 'low')
            }
            
            return jsonify({
                'status': 'success',
                'document_id': str(document.id),
                'filename': document.filename,
                'document_type': document.document_type,
                'processing_status': document.status,
                'clauses': clauses_data,
                'risk_summary': risk_summary,
                'statistics': {
                    'total_pages': document.page_count,
                    'total_clauses': document.total_clauses,
                    'file_size': document.file_size
                }
            }), 200
            
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500


# ============================================================================
# Risk Assessment Routes
# ============================================================================

@api_bp.route('/risk/assess', methods=['POST'])
@require_auth
def assess_risk():
    """
    Assess risk for a document or clause
    
    Request:
        {
            "document_id": "uuid",
            "clause_id": "uuid" (optional - if omitted, assess whole document)
        }
        
    Response:
        {
            "status": "success",
            "risk_assessments": [...]
        }
    """
    data = request.get_json()
    
    if not data or 'document_id' not in data:
        return jsonify({'error': 'document_id required'}), 400
    
    document_id = data['document_id']
    clause_id = data.get('clause_id')
    
    try:
        with db_manager.get_session() as session:
            # Get document
            document = session.query(Document).filter_by(
                id=uuid_lib.UUID(document_id)
            ).first()
            
            if not document:
                return jsonify({'error': 'Document not found'}), 404
            
            # Check authorization
            if str(document.user_id) != request.user_id:
                return jsonify({'error': 'Unauthorized'}), 403
            
            risk_assessments_list = []
            
            if clause_id:
                # Assess single clause
                clause = session.query(Clause).filter_by(
                    id=uuid_lib.UUID(clause_id),
                    document_id=document.id
                ).first()
                
                if not clause:
                    return jsonify({'error': 'Clause not found'}), 404
                
                # Call risk assessor
                risk_result = risk_assessor.assess_clause(
                    clause_text=clause.clause_text,
                    clause_type=clause.clause_type,
                    document_context={'document_type': document.document_type}
                )
                
                # Store in database
                risk_assessment = RiskAssessment(
                    id=uuid_lib.uuid4(),
                    document_id=document.id,
                    clause_id=clause.id,
                    risk_type=risk_result.get('primary_risk_type', 'general'),
                    risk_category=risk_result.get('risk_category'),
                    severity=risk_result.get('risk_level'),
                    confidence_score=risk_result.get('confidence_score', 0.0),
                    risk_title=f"{risk_result.get('risk_level', 'Unknown')} Risk in {clause.clause_type or 'Clause'}",
                    risk_description=risk_result.get('explanation', ''),
                    affected_clause_text=clause.clause_text,
                    model_name=risk_assessor.model_version,
                    model_version=risk_assessor.model_version,
                    mitigation_suggestions=risk_result.get('recommendations', []),
                    metadata=risk_result
                )
                session.add(risk_assessment)
                session.commit()
                
                risk_assessments_list.append({
                    'risk_assessment_id': str(risk_assessment.id),
                    'clause_id': str(clause.id),
                    'risk_level': risk_result.get('risk_level'),
                    'risk_score': risk_result.get('risk_score'),
                    'risk_factors': risk_result.get('risk_factors'),
                    'recommendations': risk_result.get('recommendations')
                })
                
            else:
                # Assess whole document
                result = risk_assessor.assess_document(
                    document_text=document.extracted_text or '',
                    document_type=document.document_type
                )
                
                # Get all clauses
                clauses = session.query(Clause).filter_by(
                    document_id=document.id
                ).all()
                
                # Assess each clause
                for clause in clauses:
                    clause_risk = risk_assessor.assess_clause(
                        clause_text=clause.clause_text,
                        clause_type=clause.clause_type,
                        document_context={'document_type': document.document_type}
                    )
                    
                    # Store in database
                    risk_assessment = RiskAssessment(
                        id=uuid_lib.uuid4(),
                        document_id=document.id,
                        clause_id=clause.id,
                        risk_type=clause_risk.get('primary_risk_type', 'general'),
                        risk_category=clause_risk.get('risk_category'),
                        severity=clause_risk.get('risk_level'),
                        confidence_score=clause_risk.get('confidence_score', 0.0),
                        risk_title=f"{clause_risk.get('risk_level', 'Unknown')} Risk in {clause.clause_type or 'Clause'}",
                        risk_description=clause_risk.get('explanation', ''),
                        affected_clause_text=clause.clause_text,
                        model_name=risk_assessor.model_version,
                        model_version=risk_assessor.model_version,
                        mitigation_suggestions=clause_risk.get('recommendations', []),
                        metadata=clause_risk
                    )
                    session.add(risk_assessment)
                    
                    risk_assessments_list.append({
                        'risk_assessment_id': str(risk_assessment.id),
                        'clause_id': str(clause.id),
                        'risk_level': clause_risk.get('risk_level'),
                        'risk_score': clause_risk.get('risk_score'),
                        'risk_factors': clause_risk.get('risk_factors'),
                        'recommendations': clause_risk.get('recommendations')
                    })
                
                # Update document-level risk
                document.overall_risk_score = result.get('overall_risk_score')
                document.risk_level = result.get('overall_risk_level')
                
                session.commit()
            
            return jsonify({
                'status': 'success',
                'document_id': document_id,
                'risk_assessments': risk_assessments_list,
                'total_assessments': len(risk_assessments_list)
            }), 200
            
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500


# ============================================================================
# RAG Q&A Routes
# ============================================================================

@api_bp.route('/qa/ask', methods=['POST'])
@require_auth
def ask_question():
    """
    Ask a question about documents using RAG with Ollama
    
    Request:
        {
            "question": "What are the termination clauses?",
            "document_id": "uuid" (optional - if omitted, search all user's docs),
            "k": 8 (optional, default 8)
        }
        
    Response:
        {
            "status": "success",
            "question": "...",
            "answer": "...",
            "sources": [{chunk_id, score, snippet}],
            "model": "llama2",
            "latency_ms": 1234
        }
    """
    data = request.get_json()
    
    if not data or 'question' not in data:
        return jsonify({'error': 'question required'}), 400
    
    question = data['question']
    document_id = data.get('document_id')
    k = data.get('k', 8)
    
    start_time = time.time()
    
    try:
        # Step 1: Retrieve top-k from Chroma (cosine similarity)
        search_results = chroma_service.similarity_search(
            query=question,
            n_results=k,
            where={'document_id': document_id} if document_id else None
        )
        
        # Convert Chroma results to standard format
        formatted_results = []
        if search_results and 'documents' in search_results:
            for i in range(len(search_results['documents'][0])):
                formatted_results.append({
                    'text': search_results['documents'][0][i],
                    'metadata': search_results['metadatas'][0][i] if 'metadatas' in search_results else {},
                    'distance': search_results['distances'][0][i] if 'distances' in search_results else 0.5
                })
        
        if not formatted_results:
            return jsonify({
                'status': 'success',
                'question': question,
                'answer': "I don't know - no relevant information found in your documents.",
                'sources': [],
                'model': ollama_client.model if ollama_client else 'unknown',
                'latency_ms': int((time.time() - start_time) * 1000)
            }), 200
        
        # Step 2: Rerank by lexical score (simple containment)
        reranked = _rerank_by_lexical(question, formatted_results)
        
        # Take top 5 after reranking
        top_5 = reranked[:5]
        
        # Step 3: Build RAG prompt
        system_prompt = "You are a legal assistant. Use ONLY the sources below to answer. If unknown, say 'I don't know'. Cite chunk IDs in your response."
        
        sources_text = ""
        sources_list = []
        
        for i, result in enumerate(top_5):
            chunk_id = result['metadata'].get('clause_id', result['metadata'].get('id', f'chunk_{i}'))
            snippet = result['text'][:200] + '...' if len(result['text']) > 200 else result['text']
            
            sources_text += f"[{chunk_id}] {result['text']}\n\n"
            sources_list.append({
                'chunk_id': str(chunk_id),
                'score': float(result.get('combined_score', result.get('distance', 0.0))),
                'snippet': snippet,
                'clause_type': result['metadata'].get('clause_type')
            })
        
        user_prompt = f"""QUESTION: {question}

SOURCES:
{sources_text}

INSTRUCTIONS: Answer concisely (max 250 words), then list SOURCES: [{{chunk_id}}: one-line reason]."""
        
        # Step 4: Call Ollama for generation
        answer = ""
        model_latency = 0
        
        try:
            if ollama_client:
                ollama_response = ollama_client.generate(
                    prompt=user_prompt,
                    system=system_prompt,
                    temperature=0.3,  # Lower temperature for factual responses
                    max_tokens=400
                )
                
                answer = ollama_response.get('response', 'Error generating response')
                model_latency = ollama_response.get('total_duration', 0) // 1_000_000  # Convert ns to ms
            else:
                answer = "Ollama client not available. Please check configuration."
            
        except Exception as e:
            # Fallback to context-only response if Ollama fails
            answer = f"(Ollama unavailable: {str(e)})\n\nRelevant clauses found:\n\n" + "\n\n".join([
                f"[{s['chunk_id']}] {s['snippet']}" for s in sources_list
            ])
            model_latency = 0
        
        # Step 5: Store Q&A in history
        try:
            user_id = request.user_id
            
            with db_manager.get_session() as session:
                qa_entry = QAHistory(
                    id=uuid_lib.uuid4(),
                    user_id=uuid_lib.UUID(user_id),
                    document_id=uuid_lib.UUID(document_id) if document_id else None,
                    question=question,
                    answer=answer,
                    source_chunks={'chunks': sources_list},
                    chunk_ids=[uuid_lib.UUID(s['chunk_id']) for s in sources_list if s.get('chunk_id')],
                    model_name=ollama_client.model if ollama_client else 'unknown',
                    generation_time_ms=int((time.time() - start_time) * 1000)
                )
                session.add(qa_entry)
                session.commit()
        except Exception as e:
            print(f"Failed to store Q&A history: {e}")
        
        total_latency = int((time.time() - start_time) * 1000)
        
        return jsonify({
            'status': 'success',
            'question': question,
            'answer': answer,
            'sources': sources_list,
            'model': ollama_client.model if ollama_client else 'unknown',
            'latency_ms': total_latency,
            'ollama_latency_ms': model_latency
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500


@api_bp.route('/qa/similar-clauses', methods=['POST'])
@require_auth
def find_similar_clauses():
    """
    Find clauses similar to a given text
    
    Request:
        {
            "text": "clause text to match",
            "top_k": 10,
            "document_id": "uuid" (optional)
        }
        
    Response:
        {
            "status": "success",
            "similar_clauses": [...]
        }
    """
    data = request.get_json()
    
    if not data or 'text' not in data:
        return jsonify({'error': 'text required'}), 400
    
    text = data['text']
    top_k = data.get('top_k', 10)
    document_id = data.get('document_id')
    
    try:
        results = chroma_service.similarity_search(
            query=text,
            n_results=top_k,
            where={'document_id': document_id} if document_id else None
        )
        
        similar_clauses = []
        
        # Convert Chroma results to standard format
        if results and 'documents' in results:
            for i in range(len(results['documents'][0])):
                metadata = results['metadatas'][0][i] if 'metadatas' in results else {}
                distance = results['distances'][0][i] if 'distances' in results else 0.5
                
                similar_clauses.append({
                    'clause_id': metadata.get('clause_id'),
                    'clause_text': results['documents'][0][i],
                    'clause_type': metadata.get('clause_type'),
                    'similarity_score': float(1.0 - distance),  # Convert distance to similarity
                    'document_id': metadata.get('document_id')
                })
        
        return jsonify({
            'status': 'success',
            'query_text': text,
            'similar_clauses': similar_clauses,
            'count': len(similar_clauses)
        }), 200
        
    except Exception as e:
        return jsonify({
            'error': str(e),
            'status': 'error'
        }), 500


# ============================================================================
# System Routes
# ============================================================================

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Check database
        db_healthy = False
        try:
            if db_manager:
                with db_manager.get_session() as session:
                    # Simple query to check database connectivity
                    from sqlalchemy import text
                    session.execute(text('SELECT 1'))
                    db_healthy = True
        except:
            pass
        
        # Check Chroma
        chroma_healthy = False
        try:
            if chroma_service:
                # Try to get collection - if it works, Chroma is healthy
                chroma_service.collection.count()
                chroma_healthy = True
        except:
            pass
        
        # Check Ollama
        ollama_healthy = False
        try:
            if ollama_client:
                ollama_healthy = ollama_client.health_check()
        except:
            pass
        
        return jsonify({
            'status': 'healthy' if (db_healthy and chroma_healthy) else 'degraded',
            'services': {
                'database': 'healthy' if db_healthy else 'unhealthy',
                'chroma': 'healthy' if chroma_healthy else 'unhealthy',
                'ollama': 'healthy' if ollama_healthy else 'unhealthy'
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 503
