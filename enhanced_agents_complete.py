# Enhanced LangChain Agentic System with Advanced Context Extraction
# Complete implementation with all agents and functionality

import os
import json
import ast
import re
import tempfile
import shutil
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum

import git
import chromadb
from chromadb.utils import embedding_functions

from langchain.agents import AgentType, initialize_agent, Tool
from langchain.schema import BaseMessage, HumanMessage, AIMessage
from langchain.tools import BaseTool
from langchain.callbacks.manager import CallbackManagerForToolRun
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain.memory import ConversationBufferMemory
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

# Import the context extraction classes from our previous implementation
from context_extraction_enhancement import (
    FunctionContext,
    ClassContext,
    FileContext,
    AdvancedContextExtractor,
)


@dataclass
class ContextSearchResult:
    """Context-aware search result"""

    file_path: str
    content: str
    score: float
    context_type: str  # 'file', 'function', 'class'
    context_name: Optional[str]
    context_summary: str
    metadata: Dict[str, Any]


class EnhancedCodeVectorizationAgent(BaseTool):
    """Enhanced vectorization agent with advanced context extraction"""

    name: str = "enhanced_code_vectorization_agent"
    description: str = (
        "Vectorizes code files with advanced context extraction. Input should be JSON with 'repo_path' and 'repo_name'."
    )

    def __init__(self):
        super().__init__()
        # Initialize ChromaDB client
        self._chroma_client = chromadb.Client()
        self._embedding_function = (
            embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )
        )
        self._context_extractor = AdvancedContextExtractor()

        # Supported file extensions
        self._supported_extensions = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".jsx": "javascript",
            ".tsx": "typescript",
            ".java": "java",
            ".cpp": "cpp",
            ".c": "c",
            ".h": "c",
            ".cs": "csharp",
            ".rb": "ruby",
            ".go": "go",
            ".php": "php",
            ".rs": "rust",
            ".swift": "swift",
            ".kt": "kotlin",
            ".scala": "scala",
            ".sql": "sql",
            ".md": "markdown",
            ".yml": "yaml",
            ".yaml": "yaml",
            ".json": "json",
            ".xml": "xml",
            ".html": "html",
            ".css": "css",
        }

    def process_code_files_with_context(
        self, repo_path: str, repo_name: str
    ) -> List[FileContext]:
        """Process all code files and extract detailed context"""
        file_contexts = []
        repo_path = Path(repo_path)

        for file_path in repo_path.rglob("*"):
            if file_path.is_file() and file_path.suffix in self._supported_extensions:
                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()

                    language = self._supported_extensions[file_path.suffix]
                    relative_path = str(file_path.relative_to(repo_path))

                    # Extract comprehensive context
                    file_context = self._context_extractor.extract_file_context(
                        relative_path, content, language
                    )

                    file_contexts.append(file_context)

                except Exception as e:
                    print(f"Error processing file {file_path}: {e}")

        return file_contexts

    def create_enhanced_vector_store(
        self, file_contexts: List[FileContext], repo_name: str
    ) -> str:
        """Create ChromaDB collection with enhanced context embeddings"""
        try:
            # Create collection (or get existing)
            collection_name = f"enhanced_repo_{repo_name.lower().replace('-', '_')}"

            try:
                collection = self._chroma_client.get_collection(
                    name=collection_name, embedding_function=self._embedding_function
                )
                # Delete existing collection to avoid duplicates
                self._chroma_client.delete_collection(collection_name)
            except:
                pass

            collection = self._chroma_client.create_collection(
                name=collection_name, embedding_function=self._embedding_function
            )

            documents = []
            metadatas = []
            ids = []

            for file_idx, file_context in enumerate(file_contexts):
                # Add file-level context
                file_document = f"File: {file_context.path}\\n{file_context.purpose_summary}\\nLanguage: {file_context.language}"
                file_metadata = {
                    "context_type": "file",
                    "file_path": file_context.path,
                    "language": file_context.language,
                    "repo_name": repo_name,
                    "purpose_summary": file_context.purpose_summary,
                    "context_tags": ",".join(file_context.context_tags),
                    "complexity_score": file_context.complexity_score,
                    "lines_of_code": file_context.lines_of_code,
                    "imports": ",".join(file_context.imports),
                    "global_variables": ",".join(file_context.global_variables),
                    "function_count": len(file_context.functions),
                    "class_count": len(file_context.classes),
                }
                documents.append(file_document)
                metadatas.append(file_metadata)
                ids.append(f"{repo_name}_file_{file_idx}")

                # Add function-level context
                for func_idx, function in enumerate(file_context.functions):
                    func_document = f"Function: {function.name} in {file_context.path}\\n{function.context_summary}\\nSource:\\n{function.source_code}"
                    func_metadata = {
                        "context_type": "function",
                        "context_name": function.name,
                        "file_path": file_context.path,
                        "language": file_context.language,
                        "repo_name": repo_name,
                        "line_start": function.line_start,
                        "line_end": function.line_end,
                        "docstring": function.docstring or "",
                        "parameters": json.dumps(function.parameters),
                        "return_type": function.return_type or "",
                        "complexity_score": function.complexity_score,
                        "dependencies": ",".join(function.dependencies),
                        "calls_to": ",".join(function.calls_to),
                        "decorators": ",".join(function.decorators),
                        "context_summary": function.context_summary,
                    }
                    documents.append(func_document)
                    metadatas.append(func_metadata)
                    ids.append(f"{repo_name}_func_{file_idx}_{func_idx}")

                # Add class-level context
                for class_idx, cls in enumerate(file_context.classes):
                    class_document = f"Class: {cls.name} in {file_context.path}\\n{cls.context_summary}\\nSource:\\n{cls.source_code}"
                    class_metadata = {
                        "context_type": "class",
                        "context_name": cls.name,
                        "file_path": file_context.path,
                        "language": file_context.language,
                        "repo_name": repo_name,
                        "line_start": cls.line_start,
                        "line_end": cls.line_end,
                        "docstring": cls.docstring or "",
                        "methods": ",".join(cls.methods),
                        "attributes": ",".join(cls.attributes),
                        "inheritance": ",".join(cls.inheritance),
                        "complexity_score": cls.complexity_score,
                        "context_summary": cls.context_summary,
                    }
                    documents.append(class_document)
                    metadatas.append(class_metadata)
                    ids.append(f"{repo_name}_class_{file_idx}_{class_idx}")

            # Add to collection in batches
            batch_size = 100
            for i in range(0, len(documents), batch_size):
                batch_docs = documents[i : i + batch_size]
                batch_metas = metadatas[i : i + batch_size]
                batch_ids = ids[i : i + batch_size]

                collection.add(
                    documents=batch_docs, metadatas=batch_metas, ids=batch_ids
                )

            return collection_name

        except Exception as e:
            raise Exception(f"Failed to create enhanced vector store: {e}")

    def _run(
        self, query: str, run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> str:
        """Enhanced vectorization with context extraction"""
        try:
            # Parse input
            data = json.loads(query)
            repo_path = data["repo_path"]
            repo_name = data["repo_name"]

            print(
                f"Processing repository with enhanced context extraction: {repo_name}"
            )
            print(f"Repository path: {repo_path}")

            # Process code files with context
            file_contexts = self.process_code_files_with_context(repo_path, repo_name)
            print(f"Extracted context from {len(file_contexts)} files")

            if not file_contexts:
                return json.dumps(
                    {
                        "status": "warning",
                        "message": "No supported code files found in repository",
                    }
                )

            # Create enhanced vector store
            collection_name = self.create_enhanced_vector_store(
                file_contexts, repo_name
            )
            print(f"Created enhanced vector store: {collection_name}")

            # Calculate comprehensive statistics
            total_functions = sum(len(fc.functions) for fc in file_contexts)
            total_classes = sum(len(fc.classes) for fc in file_contexts)
            total_complexity = sum(fc.complexity_score for fc in file_contexts)
            languages = list(set(fc.language for fc in file_contexts))

            result = {
                "status": "success",
                "collection_name": collection_name,
                "files_processed": len(file_contexts),
                "total_functions": total_functions,
                "total_classes": total_classes,
                "total_complexity": total_complexity,
                "languages": languages,
                "context_types": ["file", "function", "class"],
                "message": f"Successfully processed {len(file_contexts)} files with enhanced context extraction",
            }

            return json.dumps(result)

        except json.JSONDecodeError as e:
            return json.dumps(
                {"status": "error", "message": f"Invalid JSON input: {e}"}
            )
        except Exception as e:
            return json.dumps(
                {"status": "error", "message": f"Enhanced vectorization failed: {e}"}
            )

    async def _arun(
        self, query: str, run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> str:
        return self._run(query, run_manager)


class ContextSearchAgent(BaseTool):
    """Advanced context search agent with semantic and structural search"""

    name: str = "context_search_agent"
    description: str = (
        "Searches code with context awareness. Input should be JSON with 'collection_name', 'query', 'context_type' (optional), and 'top_k' (optional)."
    )

    def __init__(self):
        super().__init__()
        self._chroma_client = chromadb.Client()
        self._embedding_function = (
            embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )
        )

    def search_with_context_awareness(
        self,
        collection_name: str,
        query: str,
        context_type: Optional[str] = None,
        top_k: int = 10,
    ) -> List[ContextSearchResult]:
        """Perform context-aware search"""
        try:
            collection = self._chroma_client.get_collection(
                name=collection_name, embedding_function=self._embedding_function
            )
        except Exception as e:
            raise Exception(f"Collection {collection_name} not found: {e}")

        # Build search criteria
        search_kwargs = {
            "query_texts": [query],
            "n_results": top_k,
            "include": ["documents", "metadatas", "distances"],
        }

        # Add context type filter if specified
        if context_type:
            search_kwargs["where"] = {"context_type": context_type}

        # Perform search
        results = collection.query(**search_kwargs)

        if not results["documents"][0]:
            return []

        # Convert to ContextSearchResult objects
        context_results = []
        for i in range(len(results["documents"][0])):
            metadata = results["metadatas"][0][i]

            result = ContextSearchResult(
                file_path=metadata["file_path"],
                content=results["documents"][0][i],
                score=1.0
                - results["distances"][0][i],  # Convert distance to similarity
                context_type=metadata["context_type"],
                context_name=metadata.get("context_name"),
                context_summary=metadata.get("context_summary", ""),
                metadata=metadata,
            )
            context_results.append(result)

        return context_results

    def rank_context_results(
        self, results: List[ContextSearchResult], query: str
    ) -> List[ContextSearchResult]:
        """Enhanced ranking with context awareness"""
        query_lower = query.lower()

        for result in results:
            # Base score from vector similarity
            base_score = result.score

            # Context type boosting
            context_boost = 1.0
            if result.context_type == "function" and any(
                word in query_lower for word in ["function", "method", "def"]
            ):
                context_boost = 1.3
            elif result.context_type == "class" and any(
                word in query_lower for word in ["class", "object"]
            ):
                context_boost = 1.3
            elif result.context_type == "file" and any(
                word in query_lower for word in ["file", "module"]
            ):
                context_boost = 1.2

            # Name matching boost
            name_boost = 1.0
            if result.context_name and any(
                term in result.context_name.lower() for term in query_lower.split()
            ):
                name_boost = 1.4

            # Complexity consideration (prefer simpler for explanations, complex for comprehensive searches)
            complexity_boost = 1.0
            if "explain" in query_lower or "simple" in query_lower:
                complexity_score = result.metadata.get("complexity_score", 0)
                if complexity_score <= 5:
                    complexity_boost = 1.1

            # Final score calculation
            result.score = base_score * context_boost * name_boost * complexity_boost

        # Sort by score (highest first)
        results.sort(key=lambda x: x.score, reverse=True)
        return results

    def _run(
        self, query: str, run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> str:
        """Perform context-aware search"""
        try:
            # Parse input
            data = json.loads(query)
            collection_name = data["collection_name"]
            search_query = data["query"]
            context_type = data.get("context_type")
            top_k = data.get("top_k", 10)

            print(f"Context search in collection: {collection_name}")
            print(f"Query: {search_query}")
            print(f"Context type filter: {context_type or 'All'}")

            # Perform context-aware search
            results = self.search_with_context_awareness(
                collection_name, search_query, context_type, top_k
            )

            if not results:
                return json.dumps(
                    {
                        "status": "success",
                        "results": [],
                        "message": "No context-aware results found",
                    }
                )

            # Rank results with context awareness
            ranked_results = self.rank_context_results(results, search_query)

            # Format results
            formatted_results = []
            for result in ranked_results:
                formatted_result = {
                    "file_path": result.file_path,
                    "context_type": result.context_type,
                    "context_name": result.context_name,
                    "context_summary": result.context_summary,
                    "content_snippet": (
                        result.content[:300] + "..."
                        if len(result.content) > 300
                        else result.content
                    ),
                    "relevance_score": round(result.score, 4),
                    "language": result.metadata.get("language", ""),
                    "complexity_score": result.metadata.get("complexity_score", 0),
                    "line_info": (
                        f"{result.metadata.get('line_start', '')}-{result.metadata.get('line_end', '')}"
                        if result.metadata.get("line_start")
                        else ""
                    ),
                }
                formatted_results.append(formatted_result)

            response = {
                "status": "success",
                "results": formatted_results,
                "total_results": len(formatted_results),
                "context_distribution": self._get_context_distribution(ranked_results),
                "message": f"Found {len(formatted_results)} context-aware results",
            }

            return json.dumps(response)

        except json.JSONDecodeError as e:
            return json.dumps(
                {"status": "error", "message": f"Invalid JSON input: {e}"}
            )
        except Exception as e:
            return json.dumps(
                {"status": "error", "message": f"Context search failed: {e}"}
            )

    def _get_context_distribution(
        self, results: List[ContextSearchResult]
    ) -> Dict[str, int]:
        """Get distribution of context types in results"""
        distribution = {}
        for result in results:
            context_type = result.context_type
            distribution[context_type] = distribution.get(context_type, 0) + 1
        return distribution

    async def _arun(
        self, query: str, run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> str:
        return self._run(query, run_manager)


class EnhancedOrchestratorAgent:
    """Enhanced orchestrator with context search capabilities"""

    def __init__(self):
        # Initialize all sub-agents including enhanced ones
        from langchain_agentic_system_tutorial import (
            GitCloneAgent,
            VectorSearchAgent,
            IntentAnalysisAgent,
        )

        self.clone_agent = GitCloneAgent()
        self.enhanced_vectorization_agent = EnhancedCodeVectorizationAgent()
        self.context_search_agent = ContextSearchAgent()
        self.vector_search_agent = (
            VectorSearchAgent()
        )  # Keep original for compatibility
        self.intent_agent = IntentAnalysisAgent()

        # Initialize LangChain agent with enhanced tools
        self.tools = [
            self.clone_agent,
            self.enhanced_vectorization_agent,
            self.context_search_agent,
            self.vector_search_agent,
            self.intent_agent,
        ]

        self.llm = ChatOpenAI(temperature=0, model="gpt-4")
        self.memory = ConversationBufferMemory(memory_key="chat_history")

        # Initialize the agent
        self.agent = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
            memory=self.memory,
            verbose=True,
            max_iterations=10,
        )

        # Enhanced state management
        self.state = {
            "repositories": {},  # repo_name -> {path, collection_name, enhanced}
            "current_context": None,
            "last_intent_analysis": None,
            "context_search_history": [],
        }

    def clone_and_vectorize_with_context(
        self,
        repo_url: str,
        token: str = None,
        branch: str = "main",
        use_enhanced: bool = True,
    ) -> Dict:
        """Complete workflow with enhanced context extraction"""
        try:
            print(f"\\n=== Starting Enhanced Repository Processing Workflow ===")
            print(f"Repository: {repo_url}")
            print(f"Branch: {branch}")
            print(f"Enhanced context extraction: {use_enhanced}")

            # Step 1: Clone repository
            clone_input = json.dumps(
                {"url": repo_url, "token": token, "branch": branch}
            )

            clone_result = json.loads(self.clone_agent._run(clone_input))

            if clone_result["status"] != "success":
                return clone_result

            repo_path = clone_result["repo_path"]
            repo_name = clone_result["repo_name"]

            print(f"✓ Repository cloned successfully: {repo_path}")

            # Step 2: Enhanced vectorization with context
            if use_enhanced:
                vectorize_input = json.dumps(
                    {"repo_path": repo_path, "repo_name": repo_name}
                )

                vectorize_result = json.loads(
                    self.enhanced_vectorization_agent._run(vectorize_input)
                )
            else:
                # Fallback to original vectorization
                vectorize_input = json.dumps(
                    {"repo_path": repo_path, "repo_name": repo_name}
                )

                vectorize_result = json.loads(
                    self.vectorization_agent._run(vectorize_input)
                )

            if vectorize_result["status"] != "success":
                # Cleanup cloned repository on vectorization failure
                shutil.rmtree(repo_path, ignore_errors=True)
                return vectorize_result

            collection_name = vectorize_result["collection_name"]

            print(f"✓ Repository vectorized with enhanced context: {collection_name}")

            # Update state with enhanced information
            self.state["repositories"][repo_name] = {
                "path": repo_path,
                "collection_name": collection_name,
                "url": repo_url,
                "branch": branch,
                "enhanced": use_enhanced,
                "files_processed": vectorize_result["files_processed"],
                "total_functions": vectorize_result.get("total_functions", 0),
                "total_classes": vectorize_result.get("total_classes", 0),
                "languages": vectorize_result["languages"],
            }

            result = {
                "status": "success",
                "repo_name": repo_name,
                "collection_name": collection_name,
                "enhanced": use_enhanced,
                "files_processed": vectorize_result["files_processed"],
                "total_functions": vectorize_result.get("total_functions", 0),
                "total_classes": vectorize_result.get("total_classes", 0),
                "languages": vectorize_result["languages"],
                "message": f"Successfully processed repository {repo_name} with enhanced context",
            }

            print(f"\\n=== Enhanced Workflow Complete ===")
            print(f"Repository: {repo_name}")
            print(f"Collection: {collection_name}")
            print(f"Files: {vectorize_result['files_processed']}")
            print(f"Functions: {vectorize_result.get('total_functions', 0)}")
            print(f"Classes: {vectorize_result.get('total_classes', 0)}")
            print(f"Languages: {', '.join(vectorize_result['languages'])}")

            return result

        except Exception as e:
            return {
                "status": "error",
                "message": f"Enhanced repository processing failed: {e}",
            }

    def context_aware_search(
        self,
        query: str,
        repo_name: str = None,
        context_type: Optional[str] = None,
        top_k: int = 10,
    ) -> Dict:
        """Perform context-aware search with intent analysis"""
        try:
            print(f"\\n=== Starting Context-Aware Search ===")
            print(f"Query: {query}")
            print(f"Context type filter: {context_type or 'All'}")

            # Step 1: Analyze intent
            intent_result = json.loads(self.intent_agent._run(query))
            self.state["last_intent_analysis"] = intent_result

            print(f"Intent: {intent_result['primary_intent']}")
            print(f"Confidence: {intent_result['confidence_score']:.2f}")

            if not intent_result.get("should_proceed_to_search", False):
                return {
                    "status": "low_confidence",
                    "intent_analysis": intent_result,
                    "message": f"Intent confidence too low ({intent_result['confidence_score']:.2f}) to proceed with search",
                }

            # Step 2: Determine target repository
            if repo_name and repo_name in self.state["repositories"]:
                target_repo = repo_name
            elif len(self.state["repositories"]) == 1:
                target_repo = list(self.state["repositories"].keys())[0]
            else:
                return {
                    "status": "error",
                    "message": "Please specify a repository name or ensure only one repository is loaded",
                }

            repo_info = self.state["repositories"][target_repo]
            collection_name = repo_info["collection_name"]
            is_enhanced = repo_info.get("enhanced", False)

            print(f"Searching in repository: {target_repo}")
            print(f"Enhanced context available: {is_enhanced}")

            # Step 3: Perform context-aware search if enhanced, otherwise fallback
            if is_enhanced:
                search_input = json.dumps(
                    {
                        "collection_name": collection_name,
                        "query": query,
                        "context_type": context_type,
                        "top_k": top_k,
                    }
                )

                search_result = json.loads(self.context_search_agent._run(search_input))
            else:
                # Fallback to regular vector search
                search_input = json.dumps(
                    {"collection_name": collection_name, "query": query, "top_k": top_k}
                )

                search_result = json.loads(self.vector_search_agent._run(search_input))

            # Record search in history
            self.state["context_search_history"].append(
                {
                    "query": query,
                    "context_type": context_type,
                    "repo_name": target_repo,
                    "results_count": search_result.get("total_results", 0),
                    "enhanced": is_enhanced,
                }
            )

            # Combine results
            final_result = {
                "status": search_result["status"],
                "intent_analysis": intent_result,
                "search_results": search_result,
                "target_repository": target_repo,
                "enhanced_search": is_enhanced,
                "context_type_filter": context_type,
                "message": f"Context-aware search complete for {target_repo}",
            }

            print(
                f"Search completed: {search_result.get('total_results', 0)} results found"
            )
            if is_enhanced and "context_distribution" in search_result:
                print(f"Context distribution: {search_result['context_distribution']}")

            return final_result

        except Exception as e:
            return {"status": "error", "message": f"Context-aware search failed: {e}"}

    def get_enhanced_state_summary(self) -> Dict:
        """Get enhanced state summary with context information"""
        return {
            "repositories_loaded": list(self.state["repositories"].keys()),
            "total_repositories": len(self.state["repositories"]),
            "enhanced_repositories": [
                name
                for name, info in self.state["repositories"].items()
                if info.get("enhanced", False)
            ],
            "last_intent": (
                self.state["last_intent_analysis"]["primary_intent"]
                if self.state["last_intent_analysis"]
                else None
            ),
            "search_history_count": len(self.state["context_search_history"]),
            "total_functions": sum(
                info.get("total_functions", 0)
                for info in self.state["repositories"].values()
            ),
            "total_classes": sum(
                info.get("total_classes", 0)
                for info in self.state["repositories"].values()
            ),
        }


# Test function for context extraction
def test_context_extraction():
    """Test the enhanced context extraction functionality"""
    print("\\n=== Testing Enhanced Context Extraction ===")

    # Sample Python code for testing
    sample_code = '''
import os
import json
from typing import List, Dict, Optional

class DataProcessor:
    """Processes data from various sources with validation"""
    
    def __init__(self, config_path: str):
        """Initialize processor with configuration
        
        Args:
            config_path: Path to configuration file
        """
        self.config = self.load_config(config_path)
        self.processed_count = 0
    
    def load_config(self, path: str) -> Dict:
        """Load configuration from JSON file
        
        Args:
            path: Configuration file path
            
        Returns:
            Configuration dictionary
            
        Raises:
            FileNotFoundError: If config file doesn't exist
        """
        if not os.path.exists(path):
            raise FileNotFoundError(f"Config file not found: {path}")
        
        with open(path, 'r') as f:
            return json.load(f)
    
    @property
    def stats(self) -> Dict[str, int]:
        """Get processing statistics"""
        return {
            'processed': self.processed_count,
            'config_keys': len(self.config)
        }
    
    def process_batch(self, items: List[Dict]) -> List[Dict]:
        """Process a batch of data items
        
        Args:
            items: List of data items to process
            
        Returns:
            List of processed items
        """
        results = []
        for item in items:
            if self.validate_item(item):
                processed = self.transform_item(item)
                results.append(processed)
                self.processed_count += 1
            else:
                print(f"Skipping invalid item: {item.get('id', 'unknown')}")
        
        return results
    
    def validate_item(self, item: Dict) -> bool:
        """Validate a single data item
        
        Args:
            item: Data item to validate
            
        Returns:
            True if item is valid
        """
        required_fields = ['id', 'value', 'type']
        return all(field in item for field in required_fields)
    
    def transform_item(self, item: Dict) -> Dict:
        """Transform a data item based on its type
        
        Args:
            item: Item to transform
            
        Returns:
            Transformed item
        """
        transformed = {
            'id': item['id'],
            'original_value': item['value'],
            'type': item['type']
        }
        
        if item['type'] == 'numeric':
            transformed['processed_value'] = float(item['value']) * 2
        elif item['type'] == 'text':
            transformed['processed_value'] = str(item['value']).upper()
        else:
            transformed['processed_value'] = item['value']
        
        return transformed

def create_processor(config_path: str = "config.json") -> DataProcessor:
    """Factory function to create a DataProcessor
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configured DataProcessor instance
    """
    return DataProcessor(config_path)

# Usage example
if __name__ == "__main__":
    processor = create_processor()
    test_data = [
        {'id': 1, 'value': '42', 'type': 'numeric'},
        {'id': 2, 'value': 'hello', 'type': 'text'},
        {'id': 3, 'value': 'invalid'}  # Missing 'type' field
    ]
    
    results = processor.process_batch(test_data)
    print(f"Processed {len(results)} items")
    print(f"Stats: {processor.stats}")
'''

    # Test context extraction
    extractor = AdvancedContextExtractor()
    file_context = extractor.extract_file_context(
        "test_data_processor.py", sample_code, "python"
    )

    print(f"File: {file_context.path}")
    print(f"Language: {file_context.language}")
    print(f"Purpose: {file_context.purpose_summary}")
    print(f"Tags: {', '.join(file_context.context_tags)}")
    print(f"Complexity: {file_context.complexity_score}")
    print(f"Lines of code: {file_context.lines_of_code}")
    print()

    print("Functions found:")
    for func in file_context.functions:
        print(f"  - {func.name}: {func.context_summary}")
    print()

    print("Classes found:")
    for cls in file_context.classes:
        print(f"  - {cls.name}: {cls.context_summary}")
    print()

    print("Imports:")
    for imp in file_context.imports:
        print(f"  - {imp}")

    print("\\n=== Context Extraction Test Complete ===")


if __name__ == "__main__":
    # Run the test
    test_context_extraction()

    print("\\nEnhanced LangChain Agentic System with Context Extraction Ready!")
    print("\\nKey Features:")
    print("1. Advanced AST-based context extraction for Python")
    print("2. Function, class, and file-level context storage")
    print("3. Context-aware search with semantic ranking")
    print("4. Enhanced orchestrator with context capabilities")
    print("5. Comprehensive metadata and tagging system")
