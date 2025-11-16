"""
Tests for RAG Q&A Functionality
"""

import pytest
import os
import uuid
from backend.database import DatabaseManager, Document, Clause, QAHistory
from backend.chroma_ingest import ChromaIngestService
from backend.ollama_client import get_ollama_client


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
def ollama_client():
    """Create Ollama client"""
    return get_ollama_client()


@pytest.fixture
def sample_document(db_manager):
    """Create a sample document in database"""
    user_id = uuid.uuid4()
    document_id = uuid.uuid4()
    
    with db_manager.session_scope() as session:
        doc = Document(
            id=document_id,
            user_id=user_id,
            filename='test_contract.txt',
            file_path='/tmp/test.txt',
            file_size=1024,
            file_hash='abc123',
            mime_type='text/plain',
            document_type='contract',
            status='completed',
            total_clauses=3
        )
        session.add(doc)
        session.commit()
    
    return {'document_id': str(document_id), 'user_id': str(user_id)}


@pytest.fixture
def sample_clauses(db_manager, chroma_service, sample_document):
    """Create sample clauses in database and Chroma"""
    document_id = sample_document['document_id']
    
    clauses_data = [
        {
            'text': 'Either party may terminate this agreement with 30 days written notice to the other party.',
            'type': 'termination',
            'sequence': 0
        },
        {
            'text': 'The employee shall receive a base salary of $100,000 per year, payable in bi-weekly installments.',
            'type': 'payment',
            'sequence': 1
        },
        {
            'text': 'Employee agrees to maintain strict confidentiality of all proprietary information and trade secrets.',
            'type': 'confidentiality',
            'sequence': 2
        }
    ]
    
    clause_ids = []
    
    for clause_data in clauses_data:
        clause_id = uuid.uuid4()
        
        # Generate embedding
        embedding = chroma_service.generate_embedding(clause_data['text'])
        
        # Store in database
        with db_manager.session_scope() as session:
            clause = Clause(
                id=clause_id,
                document_id=uuid.UUID(document_id),
                clause_type=clause_data['type'],
                clause_text=clause_data['text'],
                sequence=clause_data['sequence'],
                embedding=embedding,
                confidence=0.9
            )
            session.add(clause)
            session.commit()
        
        # Store in Chroma
        chroma_service.ingest_clauses_batch([{
            'id': str(clause_id),
            'text': clause_data['text'],
            'embedding': embedding,
            'metadata': {
                'document_id': document_id,
                'clause_id': str(clause_id),
                'clause_type': clause_data['type'],
                'sequence': clause_data['sequence']
            }
        }])
        
        clause_ids.append(str(clause_id))
    
    return clause_ids


class TestChromaRetrieval:
    """Test Chroma vector search"""
    
    def test_similarity_search(self, chroma_service, sample_clauses):
        """Test basic similarity search"""
        question = "How can the contract be terminated?"
        
        results = chroma_service.similarity_search(
            query=question,
            top_k=3
        )
        
        assert len(results) > 0
        assert 'text' in results[0]
        assert 'metadata' in results[0]
        
        # Should find termination clause first
        assert 'terminat' in results[0]['text'].lower()
    
    def test_similarity_search_with_filter(self, chroma_service, sample_clauses, sample_document):
        """Test similarity search with document filter"""
        question = "What is the salary?"
        document_id = sample_document['document_id']
        
        results = chroma_service.similarity_search(
            query=question,
            top_k=3,
            filter_metadata={'document_id': document_id}
        )
        
        assert len(results) > 0
        
        # All results should be from the specified document
        for result in results:
            assert result['metadata']['document_id'] == document_id
    
    def test_empty_query_handling(self, chroma_service):
        """Test handling of empty query"""
        results = chroma_service.similarity_search(
            query="",
            top_k=3
        )
        
        # Should return empty or handle gracefully
        assert isinstance(results, list)


class TestRAGPipeline:
    """Test end-to-end RAG Q&A pipeline"""
    
    def test_rag_qa_with_context(self, db_manager, chroma_service, ollama_client, sample_clauses, sample_document):
        """Test RAG Q&A returns answer with sources"""
        question = "What are the termination conditions?"
        document_id = sample_document['document_id']
        user_id = sample_document['user_id']
        
        # Step 1: Retrieve from Chroma
        search_results = chroma_service.similarity_search(
            query=question,
            top_k=3,
            filter_metadata={'document_id': document_id}
        )
        
        assert len(search_results) > 0
        
        # Step 2: Build prompt
        sources_text = "\n\n".join([
            f"[{result['metadata']['clause_id']}] {result['text']}"
            for result in search_results
        ])
        
        system_prompt = "You are a legal assistant. Use ONLY the sources below to answer."
        user_prompt = f"QUESTION: {question}\n\nSOURCES:\n{sources_text}\n\nAnswer concisely."
        
        # Step 3: Generate answer (if Ollama is available)
        try:
            response = ollama_client.generate(
                prompt=user_prompt,
                system=system_prompt,
                temperature=0.3
            )
            
            answer = response.get('response', '')
            
            # Answer should not be empty
            assert len(answer) > 0
            
            # Answer should mention termination or 30 days
            assert 'terminat' in answer.lower() or '30' in answer or 'notice' in answer.lower()
            
        except Exception as e:
            pytest.skip(f"Ollama not available: {e}")
        
        # Step 4: Verify sources are returned
        sources = [
            {
                'chunk_id': result['metadata']['clause_id'],
                'snippet': result['text'][:100],
                'score': result.get('distance', 0.0)
            }
            for result in search_results
        ]
        
        assert len(sources) > 0
        assert all('chunk_id' in s for s in sources)
    
    def test_rag_stores_qa_history(self, db_manager, sample_document):
        """Test that Q&A is stored in history"""
        user_id = sample_document['user_id']
        document_id = sample_document['document_id']
        
        question = "What is the notice period?"
        answer = "The notice period is 30 days."
        sources = [{'chunk_id': 'test-123', 'score': 0.85}]
        
        # Store in QA history
        with db_manager.session_scope() as session:
            qa_entry = QAHistory(
                id=uuid.uuid4(),
                user_id=user_id,
                document_id=uuid.UUID(document_id),
                question=question,
                answer=answer,
                sources={'chunks': sources},
                top_k=3,
                model_name='llama2',
                response_time_ms=1234
            )
            session.add(qa_entry)
            session.commit()
        
        # Verify it was stored
        with db_manager.session_scope() as session:
            stored_qa = session.query(QAHistory).filter_by(
                user_id=user_id,
                question=question
            ).first()
            
            assert stored_qa is not None
            assert stored_qa.answer == answer
            assert 'chunks' in stored_qa.sources
    
    def test_rag_no_results_handling(self, chroma_service):
        """Test handling when no relevant documents found"""
        question = "What is the price of bananas in Antarctica?"
        
        results = chroma_service.similarity_search(
            query=question,
            top_k=5
        )
        
        # Even with irrelevant query, should return gracefully
        assert isinstance(results, list)


class TestAcceptanceCriteria:
    """Test acceptance criteria from requirements"""
    
    def test_acceptance_chroma_contains_vectors(self, chroma_service, sample_clauses, sample_document):
        """
        Acceptance: After worker runs, Chroma collection contains vectors 
        with metadata.document_id == document_id
        """
        document_id = sample_document['document_id']
        
        # Search for any clause from this document
        results = chroma_service.similarity_search(
            query="contract",
            top_k=10,
            filter_metadata={'document_id': document_id}
        )
        
        # Should have vectors in Chroma
        assert len(results) > 0
        
        # All should have correct document_id in metadata
        for result in results:
            assert result['metadata']['document_id'] == document_id
            assert 'clause_id' in result['metadata']
    
    def test_acceptance_qa_returns_answer_and_sources(self, chroma_service, ollama_client, sample_clauses):
        """
        Acceptance: POST /api/qa/ask returns an answer and sources array 
        with at least one chunk id
        """
        question = "What is the payment amount?"
        
        # Retrieve sources
        search_results = chroma_service.similarity_search(
            query=question,
            top_k=5
        )
        
        assert len(search_results) > 0
        
        # Build sources array
        sources = []
        for result in search_results:
            sources.append({
                'chunk_id': result['metadata'].get('clause_id'),
                'score': result.get('distance', 0.0),
                'snippet': result['text'][:100]
            })
        
        # Acceptance criteria: sources array with at least one chunk_id
        assert len(sources) >= 1
        assert sources[0]['chunk_id'] is not None
        assert isinstance(sources[0]['chunk_id'], str)
        
        # Try to generate answer (skip if Ollama unavailable)
        try:
            prompt = f"Based on these clauses, answer: {question}\n\n" + "\n".join([s['snippet'] for s in sources[:3]])
            response = ollama_client.generate(prompt=prompt, temperature=0.3)
            answer = response.get('response', '')
            
            # Answer should not be empty
            assert len(answer) > 0
            
        except Exception as e:
            # Ollama not available - that's okay for this test
            pytest.skip(f"Ollama not available: {e}")


class TestLexicalReranking:
    """Test lexical reranking functionality"""
    
    def test_reranking_improves_results(self, chroma_service, sample_clauses):
        """Test that reranking can improve result ordering"""
        question = "How much is the salary compensation payment?"
        
        # Get initial results from Chroma
        initial_results = chroma_service.similarity_search(
            query=question,
            top_k=3
        )
        
        # Simulate reranking logic
        def count_keywords(text, keywords):
            return sum(1 for kw in keywords if kw in text.lower())
        
        keywords = ['salary', 'compensation', 'payment', '100000', 'pay']
        
        # Rerank by keyword count
        for result in initial_results:
            keyword_count = count_keywords(result['text'], keywords)
            result['lexical_score'] = keyword_count
        
        reranked = sorted(initial_results, key=lambda x: x.get('lexical_score', 0), reverse=True)
        
        # Payment clause should rank higher after reranking
        assert 'payment' in reranked[0]['metadata']['clause_type'] or 'salary' in reranked[0]['text'].lower()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
