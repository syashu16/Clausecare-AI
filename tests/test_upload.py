"""
Tests for Document Upload Functionality
"""

import pytest
import os
import uuid
from io import BytesIO
from backend.database import DatabaseManager, Document
from backend.chroma_ingest import ChromaIngestService
from backend.document_service import DocumentUploadService


@pytest.fixture
def db_manager():
    """Create test database manager"""
    db_url = os.getenv('TEST_DATABASE_URL', 'postgresql://clausecare:clausecare123@localhost:5432/clausecare_test')
    return DatabaseManager(db_url)


@pytest.fixture
def chroma_service():
    """Create test Chroma service"""
    return ChromaIngestService(
        host=os.getenv('CHROMA_HOST', 'localhost'),
        port=int(os.getenv('CHROMA_PORT', 8000)),
        collection_name='test_legal_documents'
    )


@pytest.fixture
def document_service(db_manager, chroma_service):
    """Create document upload service"""
    return DocumentUploadService(db_manager, chroma_service)


@pytest.fixture
def sample_pdf():
    """Create a sample PDF file for testing"""
    # Simple PDF content
    pdf_content = b'%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n%%EOF'
    return BytesIO(pdf_content)


@pytest.fixture
def sample_txt():
    """Create a sample text file for testing"""
    content = """
    EMPLOYMENT AGREEMENT
    
    This Employment Agreement is entered into on January 1, 2024.
    
    1. TERMINATION
    Either party may terminate this agreement with 30 days written notice.
    
    2. PAYMENT
    Employee shall receive a salary of $100,000 per year.
    
    3. CONFIDENTIALITY
    Employee agrees to maintain confidentiality of proprietary information.
    """
    return BytesIO(content.encode('utf-8'))


class TestDocumentUpload:
    """Test document upload functionality"""
    
    def test_validate_file_success(self, document_service):
        """Test successful file validation"""
        from werkzeug.datastructures import FileStorage
        
        file = FileStorage(
            stream=BytesIO(b'test content'),
            filename='test.txt',
            content_type='text/plain'
        )
        
        is_valid, error = document_service.validate_file(file)
        assert is_valid is True
        assert error is None
    
    def test_validate_file_empty(self, document_service):
        """Test validation of empty file"""
        from werkzeug.datastructures import FileStorage
        
        file = FileStorage(
            stream=BytesIO(b''),
            filename='empty.txt',
            content_type='text/plain'
        )
        
        is_valid, error = document_service.validate_file(file)
        assert is_valid is False
        assert 'empty' in error.lower()
    
    def test_validate_file_wrong_type(self, document_service):
        """Test validation of wrong file type"""
        from werkzeug.datastructures import FileStorage
        
        file = FileStorage(
            stream=BytesIO(b'test'),
            filename='test.exe',
            content_type='application/x-msdownload'
        )
        
        is_valid, error = document_service.validate_file(file)
        assert is_valid is False
        assert 'not allowed' in error.lower()
    
    def test_validate_file_too_large(self, document_service):
        """Test validation of too large file"""
        from werkzeug.datastructures import FileStorage
        
        # Create 51MB file
        large_content = b'x' * (51 * 1024 * 1024)
        file = FileStorage(
            stream=BytesIO(large_content),
            filename='large.txt',
            content_type='text/plain'
        )
        
        is_valid, error = document_service.validate_file(file)
        assert is_valid is False
        assert 'too large' in error.lower()
    
    def test_upload_document_success(self, document_service, sample_txt):
        """Test successful document upload"""
        from werkzeug.datastructures import FileStorage
        
        user_id = str(uuid.uuid4())
        
        file = FileStorage(
            stream=sample_txt,
            filename='contract.txt',
            content_type='text/plain'
        )
        
        success, response = document_service.upload_document(
            file=file,
            user_id=user_id,
            document_type='contract'
        )
        
        assert success is True
        assert 'document_id' in response
        assert 'job_id' in response
        assert response['status'] == 'success'
        assert 'processing' in response['processing_status']
        
        # Verify document was created in database
        document_id = response['document_id']
        with document_service.db.session_scope() as session:
            doc = session.query(Document).filter_by(id=uuid.UUID(document_id)).first()
            assert doc is not None
            assert doc.filename == 'contract.txt'
            assert doc.document_type == 'contract'
            assert doc.status == 'uploaded'
    
    def test_upload_duplicate_document(self, document_service, sample_txt):
        """Test uploading duplicate document"""
        from werkzeug.datastructures import FileStorage
        
        user_id = str(uuid.uuid4())
        
        # Upload first time
        file1 = FileStorage(
            stream=sample_txt,
            filename='contract.txt',
            content_type='text/plain'
        )
        
        success1, response1 = document_service.upload_document(
            file=file1,
            user_id=user_id
        )
        
        assert success1 is True
        
        # Try to upload same file again
        sample_txt.seek(0)  # Reset stream
        file2 = FileStorage(
            stream=sample_txt,
            filename='contract.txt',
            content_type='text/plain'
        )
        
        success2, response2 = document_service.upload_document(
            file=file2,
            user_id=user_id
        )
        
        assert success2 is False
        assert response2['status'] == 'duplicate'
        assert 'existing_document_id' in response2
    
    def test_get_document_status(self, document_service, sample_txt):
        """Test getting document status"""
        from werkzeug.datastructures import FileStorage
        
        user_id = str(uuid.uuid4())
        
        # Upload document
        file = FileStorage(
            stream=sample_txt,
            filename='test.txt',
            content_type='text/plain'
        )
        
        success, upload_response = document_service.upload_document(
            file=file,
            user_id=user_id
        )
        
        assert success is True
        document_id = upload_response['document_id']
        
        # Get status
        success, status_response = document_service.get_document_status(
            document_id=document_id,
            user_id=user_id
        )
        
        assert success is True
        assert status_response['document_id'] == document_id
        assert 'processing_status' in status_response
        assert 'job' in status_response
    
    def test_get_document_status_unauthorized(self, document_service, sample_txt):
        """Test getting status for unauthorized document"""
        from werkzeug.datastructures import FileStorage
        
        user_id = str(uuid.uuid4())
        other_user_id = str(uuid.uuid4())
        
        # Upload document as user1
        file = FileStorage(
            stream=sample_txt,
            filename='test.txt',
            content_type='text/plain'
        )
        
        success, upload_response = document_service.upload_document(
            file=file,
            user_id=user_id
        )
        
        document_id = upload_response['document_id']
        
        # Try to get status as user2
        success, response = document_service.get_document_status(
            document_id=document_id,
            user_id=other_user_id
        )
        
        assert success is False
        assert response['status'] == 'forbidden'
    
    def test_list_user_documents(self, document_service, sample_txt):
        """Test listing user documents"""
        from werkzeug.datastructures import FileStorage
        
        user_id = str(uuid.uuid4())
        
        # Upload multiple documents
        for i in range(3):
            sample_txt.seek(0)
            file = FileStorage(
                stream=BytesIO(f"Document {i} content".encode()),
                filename=f'doc{i}.txt',
                content_type='text/plain'
            )
            
            document_service.upload_document(
                file=file,
                user_id=user_id
            )
        
        # List documents
        success, response = document_service.list_user_documents(
            user_id=user_id,
            limit=10,
            offset=0
        )
        
        assert success is True
        assert response['total_count'] >= 3
        assert len(response['documents']) >= 3
        assert all('document_id' in doc for doc in response['documents'])


class TestDocumentProcessing:
    """Test document processing integration"""
    
    def test_document_returns_processing_status(self, document_service, sample_txt):
        """Test that upload returns processing status"""
        from werkzeug.datastructures import FileStorage
        
        user_id = str(uuid.uuid4())
        
        file = FileStorage(
            stream=sample_txt,
            filename='contract.txt',
            content_type='text/plain'
        )
        
        success, response = document_service.upload_document(
            file=file,
            user_id=user_id
        )
        
        # Acceptance criteria: Upload returns document_id and status: processing
        assert success is True
        assert 'document_id' in response
        assert 'status' in response
        assert response['processing_status'] in ['pending', 'queued', 'processing']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
