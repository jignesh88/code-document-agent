"""Main Code Agent implementation using LangChain and OpenAI."""

import json
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
import uuid

from langchain.agents import AgentType, initialize_agent, AgentExecutor
from langchain.agents.tools import Tool
from langchain.schema import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain.memory import ConversationSummaryBufferMemory
from langchain.callbacks.base import BaseCallbackHandler
from langchain_openai import ChatOpenAI
from langfuse import Langfuse
from langfuse.callback import CallbackHandler

from config.settings import settings
from src.core.context_manager import ContextManager, CodeContext
from src.core.task_orchestrator import TaskOrchestrator, TaskPriority
import structlog

logger = structlog.get_logger(__name__)


class LangfuseCallbackHandler(BaseCallbackHandler):
    """Custom callback handler for Langfuse integration."""
    
    def __init__(self, session_id: str, user_id: Optional[str] = None):
        """Initialize Langfuse callback handler."""
        super().__init__()
        self.langfuse = Langfuse(
            public_key=settings.langfuse_public_key,
            secret_key=settings.langfuse_secret_key,
            host=settings.langfuse_host
        )
        self.session_id = session_id
        self.user_id = user_id
        self.trace_id = str(uuid.uuid4())
        
        # Create trace
        self.trace = self.langfuse.trace(
            id=self.trace_id,
            name="code_agent_conversation",
            session_id=session_id,
            user_id=user_id,
            metadata={
                "agent_version": "0.1.0",
                "model": settings.openai_model
            }
        )
        
        logger.info(
            "LangfuseCallbackHandler initialized",
            session_id=session_id,
            trace_id=self.trace_id
        )
    
    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs):
        """Called when LLM starts running."""
        self.trace.generation(
            name="llm_call",
            model=settings.openai_model,
            input=prompts[0] if prompts else "",
            metadata={
                "start_time": datetime.utcnow().isoformat(),
                "serialized": serialized
            }
        )
    
    def on_llm_end(self, response, **kwargs):
        """Called when LLM ends running."""
        self.trace.update(
            output=str(response),
            metadata={
                "end_time": datetime.utcnow().isoformat(),
                "token_usage": getattr(response, 'llm_output', {}).get('token_usage', {})
            }
        )
    
    def on_llm_error(self, error, **kwargs):
        """Called when LLM encounters an error."""
        self.trace.update(
            metadata={
                "error": str(error),
                "error_time": datetime.utcnow().isoformat()
            }
        )
    
    def on_agent_action(self, action, **kwargs):
        """Called when agent takes an action."""
        self.trace.span(
            name="agent_action",
            input={
                "tool": action.tool,
                "tool_input": action.tool_input,
                "log": action.log
            },
            metadata={
                "action_time": datetime.utcnow().isoformat()
            }
        )
    
    def on_agent_finish(self, finish, **kwargs):
        """Called when agent finishes."""
        self.trace.update(
            output=finish.return_values,
            metadata={
                "finish_time": datetime.utcnow().isoformat()
            }
        )


class CodeAnalysisTool:
    """Tool for analyzing code structure and quality."""
    
    def __init__(self, context_manager: ContextManager):
        self.context_manager = context_manager
    
    def analyze_code(self, code: str, language: str = "python") -> str:
        """Analyze code and return insights."""
        try:
            # Basic analysis (can be extended with AST parsing, etc.)
            lines = code.split('\n')
            analysis = {
                "line_count": len(lines),
                "language": language,
                "has_functions": any("def " in line for line in lines),
                "has_classes": any("class " in line for line in lines),
                "has_imports": any("import " in line or "from " in line for line in lines),
                "complexity_estimate": min(len(lines) // 10, 10),  # Simple complexity estimate
                "analysis_timestamp": datetime.utcnow().isoformat()
            }
            
            # Create code context
            code_context = CodeContext(
                file_path="<analysis>",
                content=code,
                language=language,
                analysis=analysis
            )
            
            # Index the code
            self.context_manager.index_code(code_context)
            
            return json.dumps(analysis, indent=2)
            
        except Exception as e:
            logger.error("Code analysis failed", error=str(e))
            return f"Analysis failed: {str(e)}"


class CodeGenerationTool:
    """Tool for generating code based on requirements."""
    
    def __init__(self, context_manager: ContextManager):
        self.context_manager = context_manager
    
    def generate_code(self, requirements: str, language: str = "python") -> str:
        """Generate code based on requirements."""
        try:
            # This is a simplified implementation
            # In practice, you'd use the LLM to generate code
            template_map = {
                "python": {
                    "function": 'def {name}():\n    """Generated function."""\n    pass\n',
                    "class": 'class {name}:\n    """Generated class."""\n    pass\n'
                },
                "javascript": {
                    "function": 'function {name}() {{\n    // Generated function\n    return null;\n}}\n',
                    "class": 'class {name} {{\n    // Generated class\n    constructor() {{}}\n}}\n'
                }
            }
            
            # Simple keyword-based generation
            if "function" in requirements.lower():
                template = template_map.get(language, {}).get("function", "// Code generation not implemented for this language")
                code = template.format(name="generated_function")
            elif "class" in requirements.lower():
                template = template_map.get(language, {}).get("class", "// Code generation not implemented for this language")
                code = template.format(name="GeneratedClass")
            else:
                code = f"# Generated code for: {requirements}\n# Language: {language}\npass"
            
            # Create code context
            code_context = CodeContext(
                file_path="<generated>",
                content=code,
                language=language,
                analysis={"generated": True, "requirements": requirements}
            )
            
            # Index the generated code
            self.context_manager.index_code(code_context)
            
            return code
            
        except Exception as e:
            logger.error("Code generation failed", error=str(e))
            return f"Generation failed: {str(e)}"


class CodeSearchTool:
    """Tool for searching similar code patterns."""
    
    def __init__(self, context_manager: ContextManager):
        self.context_manager = context_manager
    
    def search_code(self, query: str, language: Optional[str] = None) -> str:
        """Search for similar code patterns."""
        try:
            documents = self.context_manager.search_similar_code(
                query=query,
                language=language,
                limit=3
            )
            
            if not documents:
                return "No similar code found."
            
            results = []
            for i, doc in enumerate(documents, 1):
                metadata = doc.metadata
                results.append(f"""
Result {i}:
File: {metadata.get('file_path', 'Unknown')}
Language: {metadata.get('language', 'Unknown')}
Content:
{doc.page_content[:300]}{'...' if len(doc.page_content) > 300 else ''}
""")
            
            return "\n".join(results)
            
        except Exception as e:
            logger.error("Code search failed", error=str(e))
            return f"Search failed: {str(e)}"


class CodeAgent:
    """Main Code Agent using LangChain and OpenAI."""
    
    def __init__(self, session_id: str, user_id: Optional[str] = None):
        """Initialize the Code Agent."""
        self.session_id = session_id
        self.user_id = user_id
        
        # Initialize core components
        self.context_manager = ContextManager()
        self.task_orchestrator = TaskOrchestrator()
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            openai_api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=settings.openai_temperature,
            max_tokens=settings.openai_max_tokens
        )
        
        # Initialize Langfuse callback
        self.langfuse_callback = LangfuseCallbackHandler(
            session_id=session_id,
            user_id=user_id
        )
        
        # Initialize memory
        self.memory = ConversationSummaryBufferMemory(
            llm=self.llm,
            max_token_limit=1000,
            memory_key="chat_history",
            return_messages=True
        )
        
        # Initialize tools
        self.tools = self._create_tools()
        
        # Initialize agent
        self.agent = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.CHAT_CONVERSATIONAL_REACT_DESCRIPTION,
            memory=self.memory,
            verbose=True,
            max_iterations=settings.agent_max_iterations,
            callbacks=[self.langfuse_callback]
        )
        
        # Create conversation context
        self.context_manager.create_conversation_context(
            session_id=session_id,
            user_id=user_id
        )
        
        logger.info(
            "CodeAgent initialized",
            session_id=session_id,
            user_id=user_id,
            model=settings.openai_model
        )
    
    def _create_tools(self) -> List[Tool]:
        """Create tools for the agent."""
        code_analysis_tool = CodeAnalysisTool(self.context_manager)
        code_generation_tool = CodeGenerationTool(self.context_manager)
        code_search_tool = CodeSearchTool(self.context_manager)
        
        return [
            Tool(
                name="analyze_code",
                description="Analyze code structure, quality, and provide insights. Input should be code string and optionally language.",
                func=lambda code_and_lang: code_analysis_tool.analyze_code(
                    *code_and_lang.split("|||") if "|||" in code_and_lang 
                    else (code_and_lang, "python")
                )
            ),
            Tool(
                name="generate_code",
                description="Generate code based on requirements. Input should be requirements and optionally language separated by |||.",
                func=lambda req_and_lang: code_generation_tool.generate_code(
                    *req_and_lang.split("|||") if "|||" in req_and_lang 
                    else (req_and_lang, "python")
                )
            ),
            Tool(
                name="search_code",
                description="Search for similar code patterns. Input should be search query and optionally language separated by |||.",
                func=lambda query_and_lang: code_search_tool.search_code(
                    *query_and_lang.split("|||") if "|||" in query_and_lang 
                    else (query_and_lang, None)
                )
            ),
            Tool(
                name="get_context",
                description="Get conversation context and summary.",
                func=lambda _: json.dumps(
                    self.context_manager.get_context_summary(self.session_id),
                    indent=2
                )
            )
        ]
    
    def chat(self, message: str, metadata: Optional[Dict[str, Any]] = None) -> str:
        """Process a chat message and return response."""
        try:
            # Add user message to context
            self.context_manager.add_message(
                session_id=self.session_id,
                role="user",
                content=message,
                metadata=metadata
            )
            
            # Process with agent
            response = self.agent.run(input=message)
            
            # Add assistant response to context
            self.context_manager.add_message(
                session_id=self.session_id,
                role="assistant",
                content=response,
                metadata={"tools_used": True}
            )
            
            logger.info(
                "Chat message processed",
                session_id=self.session_id,
                user_message_length=len(message),
                response_length=len(response)
            )
            
            return response
            
        except Exception as e:
            error_msg = f"Sorry, I encountered an error: {str(e)}"
            logger.error(
                "Chat processing failed",
                session_id=self.session_id,
                error=str(e)
            )
            
            # Add error to context
            self.context_manager.add_message(
                session_id=self.session_id,
                role="assistant",
                content=error_msg,
                metadata={"error": True}
            )
            
            return error_msg
    
    async def analyze_project(
        self, 
        project_files: List[Dict[str, str]],
        project_info: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Analyze a complete project."""
        try:
            # Update project context
            if project_info:
                self.context_manager.update_project_context(
                    self.session_id, 
                    project_info
                )
            
            # Create execution plan
            plan_id = self.task_orchestrator.create_execution_plan("project_analysis")
            
            # Add file analysis tasks
            for file_info in project_files:
                file_path = file_info.get("path", "unknown")
                content = file_info.get("content", "")
                language = file_info.get("language", "unknown")
                
                self.task_orchestrator.add_task(
                    plan_id=plan_id,
                    name=f"analyze_{file_path}",
                    handler=self._analyze_file,
                    args=[file_path, content, language],
                    priority=TaskPriority.NORMAL
                )
            
            # Execute plan
            results = await self.task_orchestrator.execute_plan(plan_id)
            
            logger.info(
                "Project analysis completed",
                session_id=self.session_id,
                files_analyzed=len(project_files),
                execution_time=results.get("duration", 0)
            )
            
            return results
            
        except Exception as e:
            logger.error(
                "Project analysis failed",
                session_id=self.session_id,
                error=str(e)
            )
            raise
    
    def _analyze_file(self, file_path: str, content: str, language: str) -> Dict[str, Any]:
        """Analyze a single file."""
        # Create code context and index
        code_context = CodeContext(
            file_path=file_path,
            content=content,
            language=language
        )
        
        # Index the file
        document_id = self.context_manager.index_code(code_context)
        
        # Basic analysis
        analysis = {
            "file_path": file_path,
            "language": language,
            "line_count": len(content.split('\n')),
            "char_count": len(content),
            "document_id": document_id,
            "analyzed_at": datetime.utcnow().isoformat()
        }
        
        return analysis
    
    def get_conversation_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent conversation history."""
        return self.context_manager.get_recent_messages(self.session_id, limit)
    
    def clear_context(self):
        """Clear conversation context."""
        self.context_manager.clear_conversation_context(self.session_id)
        self.memory.clear()
        
        logger.info("Context cleared", session_id=self.session_id)
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status information."""
        context_summary = self.context_manager.get_context_summary(self.session_id)
        
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "model": settings.openai_model,
            "context_summary": context_summary,
            "tools_count": len(self.tools),
            "status": "active"
        }