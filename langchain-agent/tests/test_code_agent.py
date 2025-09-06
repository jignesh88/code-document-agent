"""Tests for the Code Agent."""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from src.agents.code_agent import CodeAgent
from src.core.context_manager import ContextManager, CodeContext


class TestCodeAgent:
    """Test cases for CodeAgent."""
    
    @pytest.fixture
    def mock_settings(self):
        """Mock settings for testing."""
        with patch('src.agents.code_agent.settings') as mock:
            mock.openai_api_key = "test_key"
            mock.openai_model = "gpt-4-turbo-preview"
            mock.openai_temperature = 0.1
            mock.openai_max_tokens = 2000
            mock.langfuse_public_key = "test_public"
            mock.langfuse_secret_key = "test_secret"
            mock.langfuse_host = "https://test.langfuse.com"
            mock.agent_max_iterations = 10
            yield mock
    
    @pytest.fixture
    def mock_openai(self):
        """Mock OpenAI LLM."""
        with patch('src.agents.code_agent.ChatOpenAI') as mock:
            yield mock
    
    @pytest.fixture
    def mock_langfuse(self):
        """Mock Langfuse."""
        with patch('src.agents.code_agent.Langfuse') as mock:
            yield mock
    
    @pytest.fixture
    def mock_chromadb(self):
        """Mock ChromaDB."""
        with patch('chromadb.PersistentClient') as mock:
            mock_client = Mock()
            mock_collection = Mock()
            mock_client.get_or_create_collection.return_value = mock_collection
            mock.return_value = mock_client
            yield mock_collection
    
    def test_agent_initialization(self, mock_settings, mock_openai, mock_langfuse, mock_chromadb):
        """Test agent initialization."""
        session_id = "test_session"
        user_id = "test_user"
        
        agent = CodeAgent(session_id, user_id)
        
        assert agent.session_id == session_id
        assert agent.user_id == user_id
        assert agent.context_manager is not None
        assert agent.task_orchestrator is not None
        assert len(agent.tools) > 0
    
    def test_chat_basic(self, mock_settings, mock_openai, mock_langfuse, mock_chromadb):
        """Test basic chat functionality."""
        agent = CodeAgent("test_session")
        
        # Mock agent run method
        mock_agent = Mock()
        mock_agent.run.return_value = "Test response"
        agent.agent = mock_agent
        
        response = agent.chat("Hello")
        
        assert response == "Test response"
        mock_agent.run.assert_called_once_with(input="Hello")
    
    def test_chat_error_handling(self, mock_settings, mock_openai, mock_langfuse, mock_chromadb):
        """Test chat error handling."""
        agent = CodeAgent("test_session")
        
        # Mock agent to raise exception
        mock_agent = Mock()
        mock_agent.run.side_effect = Exception("Test error")
        agent.agent = mock_agent
        
        response = agent.chat("Hello")
        
        assert "error" in response.lower()
        assert "Test error" in response
    
    @pytest.mark.asyncio
    async def test_analyze_project(self, mock_settings, mock_openai, mock_langfuse, mock_chromadb):
        """Test project analysis."""
        agent = CodeAgent("test_session")
        
        # Mock task orchestrator
        mock_orchestrator = AsyncMock()
        mock_orchestrator.create_execution_plan.return_value = "test_plan_id"
        mock_orchestrator.execute_plan.return_value = {
            "status": "completed",
            "duration": 1.5,
            "total_tasks": 2,
            "completed_tasks": 2
        }
        agent.task_orchestrator = mock_orchestrator
        
        project_files = [
            {"path": "test.py", "content": "print('hello')", "language": "python"},
            {"path": "main.py", "content": "def main(): pass", "language": "python"}
        ]
        
        result = await agent.analyze_project(project_files)
        
        assert result["status"] == "completed"
        assert result["total_tasks"] == 2
        mock_orchestrator.create_execution_plan.assert_called_once()
        mock_orchestrator.execute_plan.assert_called_once()
    
    def test_get_conversation_history(self, mock_settings, mock_openai, mock_langfuse, mock_chromadb):
        """Test getting conversation history."""
        agent = CodeAgent("test_session")
        
        # Mock context manager
        mock_context_manager = Mock()
        mock_context_manager.get_recent_messages.return_value = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"}
        ]
        agent.context_manager = mock_context_manager
        
        history = agent.get_conversation_history()
        
        assert len(history) == 2
        assert history[0]["role"] == "user"
        assert history[1]["role"] == "assistant"
    
    def test_clear_context(self, mock_settings, mock_openai, mock_langfuse, mock_chromadb):
        """Test clearing context."""
        agent = CodeAgent("test_session")
        
        # Mock context manager and memory
        mock_context_manager = Mock()
        mock_memory = Mock()
        agent.context_manager = mock_context_manager
        agent.memory = mock_memory
        
        agent.clear_context()
        
        mock_context_manager.clear_conversation_context.assert_called_once_with("test_session")
        mock_memory.clear.assert_called_once()
    
    def test_get_status(self, mock_settings, mock_openai, mock_langfuse, mock_chromadb):
        """Test getting agent status."""
        session_id = "test_session"
        user_id = "test_user"
        agent = CodeAgent(session_id, user_id)
        
        # Mock context manager
        mock_context_manager = Mock()
        mock_context_manager.get_context_summary.return_value = {
            "session_id": session_id,
            "message_count": 5
        }
        agent.context_manager = mock_context_manager
        
        status = agent.get_status()
        
        assert status["session_id"] == session_id
        assert status["user_id"] == user_id
        assert "context_summary" in status
        assert status["status"] == "active"


class TestContextManager:
    """Test cases for ContextManager."""
    
    @pytest.fixture
    def mock_chromadb(self):
        """Mock ChromaDB."""
        with patch('chromadb.PersistentClient') as mock:
            mock_client = Mock()
            mock_collection = Mock()
            mock_client.get_or_create_collection.return_value = mock_collection
            mock.return_value = mock_client
            yield mock_collection
    
    @pytest.fixture
    def mock_embeddings(self):
        """Mock OpenAI embeddings."""
        with patch('src.core.context_manager.OpenAIEmbeddings') as mock:
            mock_instance = Mock()
            mock_instance.embed_query.return_value = [0.1, 0.2, 0.3]
            mock.return_value = mock_instance
            yield mock_instance
    
    def test_create_conversation_context(self, mock_chromadb, mock_embeddings):
        """Test creating conversation context."""
        context_manager = ContextManager()
        
        session_id = "test_session"
        user_id = "test_user"
        
        context = context_manager.create_conversation_context(session_id, user_id)
        
        assert context.session_id == session_id
        assert context.user_id == user_id
        assert len(context.messages) == 0
        assert context in context_manager.conversation_contexts.values()
    
    def test_add_message(self, mock_chromadb, mock_embeddings):
        """Test adding message to context."""
        context_manager = ContextManager()
        session_id = "test_session"
        
        context_manager.create_conversation_context(session_id)
        context_manager.add_message(session_id, "user", "Hello world")
        
        context = context_manager.get_conversation_context(session_id)
        assert len(context.messages) == 1
        assert context.messages[0]["role"] == "user"
        assert context.messages[0]["content"] == "Hello world"
    
    def test_index_code(self, mock_chromadb, mock_embeddings):
        """Test indexing code content."""
        context_manager = ContextManager()
        
        code_context = CodeContext(
            file_path="test.py",
            content="print('hello')",
            language="python",
            analysis={"complexity": 1}
        )
        
        document_id = context_manager.index_code(code_context)
        
        assert document_id is not None
        mock_chromadb.upsert.assert_called_once()
        mock_embeddings.embed_query.assert_called_once_with("print('hello')")
    
    def test_search_similar_code(self, mock_chromadb, mock_embeddings):
        """Test searching similar code."""
        context_manager = ContextManager()
        
        # Mock ChromaDB query results
        mock_chromadb.query.return_value = {
            'documents': [['print("hello")', 'print("world")']],
            'metadatas': [[
                {'file_path': 'test1.py', 'language': 'python', 'analysis': '{}'},
                {'file_path': 'test2.py', 'language': 'python', 'analysis': '{}'}
            ]]
        }
        
        results = context_manager.search_similar_code("print statement", "python")
        
        assert len(results) == 2
        assert results[0].page_content == 'print("hello")'
        assert results[0].metadata['file_path'] == 'test1.py'


if __name__ == "__main__":
    pytest.main([__file__])