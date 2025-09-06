"""Context Manager for maintaining conversation and project state."""

import json
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass, asdict
import chromadb
from langchain.schema import Document
from langchain.embeddings.openai import OpenAIEmbeddings
from config.settings import settings
import structlog

logger = structlog.get_logger(__name__)


@dataclass
class ConversationContext:
    """Represents the context of a conversation."""
    session_id: str
    user_id: Optional[str]
    messages: List[Dict[str, Any]]
    project_info: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = asdict(self)
        result['created_at'] = self.created_at.isoformat()
        result['updated_at'] = self.updated_at.isoformat()
        return result


@dataclass
class CodeContext:
    """Represents code-related context."""
    file_path: str
    content: str
    language: str
    analysis: Optional[Dict[str, Any]] = None
    embeddings: Optional[List[float]] = None
    
    def to_document(self) -> Document:
        """Convert to LangChain Document."""
        return Document(
            page_content=self.content,
            metadata={
                "file_path": self.file_path,
                "language": self.language,
                "analysis": self.analysis or {}
            }
        )


class ContextManager:
    """Manages conversation history, project context, and code embeddings."""
    
    def __init__(self):
        """Initialize the context manager."""
        self.embeddings = OpenAIEmbeddings(
            openai_api_key=settings.openai_api_key
        )
        self.chroma_client = chromadb.PersistentClient(
            path=settings.chroma_persist_directory
        )
        self.code_collection = self.chroma_client.get_or_create_collection(
            name="code_embeddings",
            metadata={"description": "Code embeddings for semantic search"}
        )
        self.conversation_contexts: Dict[str, ConversationContext] = {}
        
        logger.info(
            "ContextManager initialized",
            chroma_path=settings.chroma_persist_directory
        )
    
    def create_conversation_context(
        self, 
        session_id: str, 
        user_id: Optional[str] = None,
        project_info: Optional[Dict[str, Any]] = None
    ) -> ConversationContext:
        """Create a new conversation context."""
        now = datetime.utcnow()
        context = ConversationContext(
            session_id=session_id,
            user_id=user_id,
            messages=[],
            project_info=project_info,
            created_at=now,
            updated_at=now
        )
        
        self.conversation_contexts[session_id] = context
        
        logger.info(
            "Created conversation context",
            session_id=session_id,
            user_id=user_id
        )
        
        return context
    
    def get_conversation_context(self, session_id: str) -> Optional[ConversationContext]:
        """Get conversation context by session ID."""
        return self.conversation_contexts.get(session_id)
    
    def add_message(
        self, 
        session_id: str, 
        role: str, 
        content: str, 
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Add a message to the conversation context."""
        context = self.conversation_contexts.get(session_id)
        if not context:
            logger.warning("No conversation context found", session_id=session_id)
            return
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {}
        }
        
        context.messages.append(message)
        context.updated_at = datetime.utcnow()
        
        logger.debug(
            "Added message to context",
            session_id=session_id,
            role=role,
            content_length=len(content)
        )
    
    def get_recent_messages(
        self, 
        session_id: str, 
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get recent messages from conversation context."""
        context = self.conversation_contexts.get(session_id)
        if not context:
            return []
        
        return context.messages[-limit:]
    
    def index_code(self, code_context: CodeContext) -> str:
        """Index code content for semantic search."""
        try:
            # Generate embeddings
            embeddings = self.embeddings.embed_query(code_context.content)
            code_context.embeddings = embeddings
            
            # Store in ChromaDB
            document_id = f"{code_context.language}_{hash(code_context.file_path)}"
            
            self.code_collection.upsert(
                ids=[document_id],
                documents=[code_context.content],
                metadatas=[{
                    "file_path": code_context.file_path,
                    "language": code_context.language,
                    "analysis": json.dumps(code_context.analysis or {}),
                    "indexed_at": datetime.utcnow().isoformat()
                }]
            )
            
            logger.info(
                "Indexed code content",
                file_path=code_context.file_path,
                language=code_context.language,
                document_id=document_id
            )
            
            return document_id
            
        except Exception as e:
            logger.error(
                "Failed to index code content",
                file_path=code_context.file_path,
                error=str(e)
            )
            raise
    
    def search_similar_code(
        self, 
        query: str, 
        language: Optional[str] = None,
        limit: int = 5
    ) -> List[Document]:
        """Search for similar code using semantic search."""
        try:
            # Build where clause for filtering
            where_clause = {}
            if language:
                where_clause["language"] = language
            
            # Perform search
            results = self.code_collection.query(
                query_texts=[query],
                n_results=limit,
                where=where_clause if where_clause else None
            )
            
            # Convert to LangChain Documents
            documents = []
            if results['documents'][0]:  # Check if results exist
                for i, doc in enumerate(results['documents'][0]):
                    metadata = results['metadatas'][0][i]
                    # Parse analysis JSON
                    try:
                        analysis = json.loads(metadata.get('analysis', '{}'))
                        metadata['analysis'] = analysis
                    except json.JSONDecodeError:
                        metadata['analysis'] = {}
                    
                    documents.append(Document(
                        page_content=doc,
                        metadata=metadata
                    ))
            
            logger.info(
                "Found similar code",
                query_length=len(query),
                language=language,
                results_count=len(documents)
            )
            
            return documents
            
        except Exception as e:
            logger.error(
                "Failed to search similar code",
                query=query[:100],  # Truncate for logging
                error=str(e)
            )
            raise
    
    def get_project_context(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get project context for a session."""
        context = self.conversation_contexts.get(session_id)
        return context.project_info if context else None
    
    def update_project_context(
        self, 
        session_id: str, 
        project_info: Dict[str, Any]
    ):
        """Update project context for a session."""
        context = self.conversation_contexts.get(session_id)
        if context:
            context.project_info = project_info
            context.updated_at = datetime.utcnow()
            
            logger.info(
                "Updated project context",
                session_id=session_id,
                project_keys=list(project_info.keys())
            )
    
    def clear_conversation_context(self, session_id: str):
        """Clear conversation context for a session."""
        if session_id in self.conversation_contexts:
            del self.conversation_contexts[session_id]
            logger.info("Cleared conversation context", session_id=session_id)
    
    def get_context_summary(self, session_id: str) -> Dict[str, Any]:
        """Get a summary of the current context."""
        context = self.conversation_contexts.get(session_id)
        if not context:
            return {}
        
        return {
            "session_id": session_id,
            "message_count": len(context.messages),
            "has_project_info": context.project_info is not None,
            "created_at": context.created_at.isoformat(),
            "updated_at": context.updated_at.isoformat()
        }