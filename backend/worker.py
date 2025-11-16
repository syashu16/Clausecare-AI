"""
Background Worker for Document Processing
Handles async document ingestion, clause extraction, and embedding generation
"""

import os
import sys
import uuid
import time
import threading
from typing import Optional, Dict, List
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.database import DatabaseManager, Document, Clause, ProcessingJob
from backend.chroma_ingest import ChromaIngestService
from backend.ollama_client import get_ollama_client

# PDF processing
try:
    from PyPDF2 import PdfReader
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

# OCR support
try:
    import pytesseract
    from PIL import Image
    OCR_SUPPORT = True
except ImportError:
    OCR_SUPPORT = False

# Document processing
try:
    from docx import Document as DocxDocument
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False


class DocumentWorker:
    """Background worker for processing documents"""
    
    def __init__(self, db_manager: DatabaseManager, chroma_service: ChromaIngestService):
        self.db = db_manager
        self.chroma = chroma_service
        self.ollama = get_ollama_client()
        self.use_ollama_embed = os.getenv('EMBED_WITH_OLLAMA', 'false').lower() == 'true'
    
    def process_document(self, document_id: str) -> bool:
        """
        Process a document: extract text, segment clauses, generate embeddings
        
        Args:
            document_id: UUID of document to process
            
        Returns:
            True if successful, False otherwise
        """
        job_id = None
        
        try:
            # Get document from database
            with self.db.session_scope() as session:
                doc = session.query(Document).filter_by(id=uuid.UUID(document_id)).first()
                
                if not doc:
                    print(f"Document {document_id} not found")
                    return False
                
                # Get associated job
                job = session.query(ProcessingJob).filter_by(
                    document_id=doc.id,
                    status='pending'
                ).first()
                
                if job:
                    job.status = 'running'
                    job.started_at = datetime.utcnow()
                    job.progress = 0
                    session.commit()
                    job_id = job.id
                
                doc.status = 'processing'
                session.commit()
                
                file_path = doc.file_path
                mime_type = doc.mime_type
            
            print(f"Processing document {document_id}: {file_path}")
            
            # Step 1: Extract text (20% progress)
            text = self._extract_text(file_path, mime_type)
            if not text:
                raise Exception("Failed to extract text from document")
            
            self._update_job_progress(job_id, 20)
            
            # Step 2: Count pages
            page_count = self._count_pages(file_path, mime_type)
            
            # Step 3: Segment into clauses (40% progress)
            clauses = self._segment_clauses(text)
            print(f"Extracted {len(clauses)} clauses")
            
            self._update_job_progress(job_id, 40)
            
            # Step 4: Store clauses in database and generate embeddings (40-90% progress)
            clause_ids = []
            for i, clause_data in enumerate(clauses):
                clause_id = self._store_clause(
                    document_id=document_id,
                    clause_data=clause_data,
                    sequence=i
                )
                clause_ids.append(clause_id)
                
                # Update progress incrementally
                progress = 40 + int((i / len(clauses)) * 50)
                self._update_job_progress(job_id, progress)
            
            # Step 5: Update document metadata (95% progress)
            with self.db.session_scope() as session:
                doc = session.query(Document).filter_by(id=uuid.UUID(document_id)).first()
                doc.status = 'completed'
                doc.total_clauses = len(clauses)
                doc.page_count = page_count
                session.commit()
            
            self._update_job_progress(job_id, 95)
            
            # Step 6: Mark job complete (100%)
            if job_id:
                with self.db.session_scope() as session:
                    job = session.query(ProcessingJob).filter_by(id=job_id).first()
                    if job:
                        job.status = 'completed'
                        job.completed_at = datetime.utcnow()
                        job.progress = 100
                        session.commit()
            
            print(f"Document {document_id} processing completed successfully")
            return True
            
        except Exception as e:
            print(f"Error processing document {document_id}: {str(e)}")
            
            # Mark as failed
            with self.db.session_scope() as session:
                doc = session.query(Document).filter_by(id=uuid.UUID(document_id)).first()
                if doc:
                    doc.status = 'failed'
                    session.commit()
                
                if job_id:
                    job = session.query(ProcessingJob).filter_by(id=job_id).first()
                    if job:
                        job.status = 'failed'
                        job.completed_at = datetime.utcnow()
                        job.error_message = str(e)
                        session.commit()
            
            return False
    
    def _extract_text(self, file_path: str, mime_type: str) -> Optional[str]:
        """Extract text from various file formats"""
        try:
            # PDF files
            if mime_type == 'application/pdf' and PDF_SUPPORT:
                return self._extract_text_from_pdf(file_path)
            
            # DOCX files
            elif mime_type.startswith('application/vnd.openxmlformats') and DOCX_SUPPORT:
                return self._extract_text_from_docx(file_path)
            
            # Plain text
            elif mime_type.startswith('text/'):
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()
            
            # Image files (OCR)
            elif mime_type.startswith('image/') and OCR_SUPPORT:
                return self._extract_text_from_image(file_path)
            
            else:
                print(f"Unsupported MIME type: {mime_type}")
                return None
                
        except Exception as e:
            print(f"Text extraction error: {str(e)}")
            return None
    
    def _extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF using PyPDF2"""
        text_parts = []
        
        with open(file_path, 'rb') as f:
            pdf_reader = PdfReader(f)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        
        text = '\n\n'.join(text_parts)
        
        # Fallback to OCR if text extraction failed
        if not text.strip() and OCR_SUPPORT:
            print("PDF text extraction failed, trying OCR...")
            # TODO: Implement PDF to image conversion and OCR
        
        return text
    
    def _extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        doc = DocxDocument(file_path)
        return '\n\n'.join([para.text for para in doc.paragraphs if para.text])
    
    def _extract_text_from_image(self, file_path: str) -> str:
        """Extract text from image using Tesseract OCR"""
        image = Image.open(file_path)
        return pytesseract.image_to_string(image)
    
    def _count_pages(self, file_path: str, mime_type: str) -> int:
        """Count pages in document"""
        try:
            if mime_type == 'application/pdf' and PDF_SUPPORT:
                with open(file_path, 'rb') as f:
                    pdf_reader = PdfReader(f)
                    return len(pdf_reader.pages)
            elif mime_type.startswith('application/vnd.openxmlformats') and DOCX_SUPPORT:
                # DOCX doesn't have explicit page count
                doc = DocxDocument(file_path)
                return max(1, len(doc.paragraphs) // 30)  # Rough estimate
            else:
                return 1
        except:
            return 1
    
    def _segment_clauses(self, text: str) -> List[Dict]:
        """
        Segment document text into clauses
        Simple rule-based segmentation - can be enhanced with ML
        """
        clauses = []
        
        # Split by common clause markers
        # Pattern: numbered sections (1., 1.1, Article 1, Section 1, etc.)
        import re
        
        # Try numbered sections first
        numbered_pattern = r'(?:^|\n)(?:(?:\d+\.(?:\d+\.?)*)|(?:Article|Section|Clause)\s+\d+)'
        segments = re.split(numbered_pattern, text, flags=re.MULTILINE | re.IGNORECASE)
        
        # If no numbered sections found, split by paragraphs
        if len(segments) <= 1:
            segments = text.split('\n\n')
        
        for i, segment in enumerate(segments):
            segment = segment.strip()
            if not segment or len(segment) < 50:  # Skip very short segments
                continue
            
            # Classify clause type (simple keyword matching)
            clause_type = self._classify_clause_type(segment)
            
            clauses.append({
                'text': segment,
                'type': clause_type,
                'page_number': None,  # TODO: Track page numbers during extraction
                'confidence': 0.8  # Rule-based confidence
            })
        
        return clauses
    
    def _classify_clause_type(self, text: str) -> str:
        """Classify clause type based on keywords"""
        text_lower = text.lower()
        
        if any(kw in text_lower for kw in ['terminat', 'cancel', 'expir']):
            return 'termination'
        elif any(kw in text_lower for kw in ['payment', 'fee', 'compensat', 'price']):
            return 'payment'
        elif any(kw in text_lower for kw in ['liabilit', 'indemnif', 'damag']):
            return 'liability'
        elif any(kw in text_lower for kw in ['confidential', 'proprietary', 'secret']):
            return 'confidentiality'
        elif any(kw in text_lower for kw in ['warrant', 'represent', 'guarant']):
            return 'warranty'
        elif any(kw in text_lower for kw in ['intellectual property', 'copyright', 'patent']):
            return 'intellectual_property'
        elif any(kw in text_lower for kw in ['govern', 'jurisdiction', 'dispute']):
            return 'governing_law'
        else:
            return 'general'
    
    def _store_clause(self, document_id: str, clause_data: Dict, sequence: int) -> str:
        """Store clause in database and Chroma"""
        clause_id = uuid.uuid4()
        
        # Generate embedding
        if self.use_ollama_embed:
            try:
                embedding = self.ollama.embed(clause_data['text'])
            except Exception as e:
                print(f"Ollama embedding failed, falling back to sentence-transformers: {e}")
                embedding = self.chroma.generate_embedding(clause_data['text'])
        else:
            embedding = self.chroma.generate_embedding(clause_data['text'])
        
        # Store in database
        with self.db.session_scope() as session:
            clause = Clause(
                id=clause_id,
                document_id=uuid.UUID(document_id),
                clause_type=clause_data['type'],
                clause_text=clause_data['text'],
                sequence=sequence,
                page_number=clause_data.get('page_number'),
                embedding=embedding,
                confidence=clause_data.get('confidence', 0.8)
            )
            session.add(clause)
            session.commit()
        
        # Store in Chroma
        try:
            self.chroma.ingest_clauses_batch([{
                'id': str(clause_id),
                'text': clause_data['text'],
                'embedding': embedding,
                'metadata': {
                    'document_id': document_id,
                    'clause_id': str(clause_id),
                    'clause_type': clause_data['type'],
                    'sequence': sequence
                }
            }])
        except Exception as e:
            print(f"Chroma ingestion error: {e}")
        
        return str(clause_id)
    
    def _update_job_progress(self, job_id: Optional[uuid.UUID], progress: int):
        """Update job progress in database"""
        if not job_id:
            return
        
        try:
            with self.db.session_scope() as session:
                job = session.query(ProcessingJob).filter_by(id=job_id).first()
                if job:
                    job.progress = progress
                    session.commit()
        except Exception as e:
            print(f"Error updating job progress: {e}")


class ThreadedWorkerPool:
    """Simple threaded worker pool for background processing"""
    
    def __init__(self, db_manager: DatabaseManager, chroma_service: ChromaIngestService, num_workers: int = 2):
        self.worker = DocumentWorker(db_manager, chroma_service)
        self.num_workers = num_workers
        self.running = False
    
    def start(self):
        """Start worker threads"""
        self.running = True
        print(f"Starting {self.num_workers} worker threads...")
        
        for i in range(self.num_workers):
            thread = threading.Thread(target=self._worker_loop, args=(i,), daemon=True)
            thread.start()
    
    def stop(self):
        """Stop worker threads"""
        self.running = False
    
    def _worker_loop(self, worker_id: int):
        """Worker thread main loop - polls for pending jobs"""
        print(f"Worker {worker_id} started")
        
        while self.running:
            try:
                # Get pending job from database
                with self.worker.db.session_scope() as session:
                    job = session.query(ProcessingJob).filter_by(
                        status='pending'
                    ).first()
                    
                    if job:
                        document_id = str(job.document_id)
                    else:
                        document_id = None
                
                if document_id:
                    print(f"Worker {worker_id} processing document {document_id}")
                    self.worker.process_document(document_id)
                else:
                    # No jobs, sleep for a bit
                    time.sleep(2)
                    
            except Exception as e:
                print(f"Worker {worker_id} error: {e}")
                time.sleep(5)


# For running as standalone worker process
if __name__ == '__main__':
    from dotenv import load_dotenv
    load_dotenv()
    
    # Initialize services
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("ERROR: DATABASE_URL not set")
        sys.exit(1)
    
    db_manager = DatabaseManager(database_url)
    
    chroma_host = os.getenv('CHROMA_HOST', 'localhost')
    chroma_port = int(os.getenv('CHROMA_PORT', 8000))
    chroma_collection = os.getenv('CHROMA_COLLECTION_NAME', 'legal_documents')
    
    chroma_service = ChromaIngestService(
        host=chroma_host,
        port=chroma_port,
        collection_name=chroma_collection
    )
    
    # Start worker pool
    num_workers = int(os.getenv('NUM_WORKERS', 2))
    pool = ThreadedWorkerPool(db_manager, chroma_service, num_workers=num_workers)
    
    print("ClauseCare Document Worker")
    print(f"Database: {database_url}")
    print(f"Chroma: {chroma_host}:{chroma_port}")
    print(f"Workers: {num_workers}")
    
    try:
        pool.start()
        # Keep main thread alive
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down workers...")
        pool.stop()
