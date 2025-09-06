# Context Extraction Enhancement for LangChain Agentic System
# This module adds advanced context extraction and search capabilities
# 
# ENHANCED FEATURES:
# - LLM-powered C# code analysis for superior extraction accuracy
# - AST-based Python analysis for deep code understanding  
# - Multi-language support: Python, JavaScript, TypeScript, Java, Go, C#, ASPX
# - Intelligent context tagging and complexity analysis
# - Fallback mechanisms ensure reliability even without LLM access

import ast
import re
import os
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import json


@dataclass
class FunctionContext:
    """Represents the context of a function"""

    name: str
    file_path: str
    line_start: int
    line_end: int
    source_code: str
    docstring: Optional[str]
    parameters: List[Dict[str, Any]]
    return_type: Optional[str]
    complexity_score: int
    dependencies: List[str]
    calls_to: List[str]
    called_by: List[str]
    decorators: List[str]
    context_summary: str


@dataclass
class ClassContext:
    """Represents the context of a class"""

    name: str
    file_path: str
    line_start: int
    line_end: int
    source_code: str
    docstring: Optional[str]
    methods: List[str]
    attributes: List[str]
    inheritance: List[str]
    complexity_score: int
    context_summary: str


@dataclass
class FileContext:
    """Represents the context of a file"""

    path: str
    language: str
    size: int
    lines_of_code: int
    imports: List[str]
    functions: List[FunctionContext]
    classes: List[ClassContext]
    global_variables: List[str]
    complexity_score: int
    purpose_summary: str
    context_tags: List[str]


class AdvancedContextExtractor:
    """Advanced context extraction for code repositories"""

    def __init__(self, use_llm_for_csharp: bool = True, openai_api_key: str = None):
        """
        Initialize the context extractor
        
        Args:
            use_llm_for_csharp: Whether to use LLM for C# code analysis (requires OpenAI API)
            openai_api_key: OpenAI API key for LLM analysis (optional, can use environment variable)
        """
        self.use_llm_for_csharp = use_llm_for_csharp
        self.openai_api_key = openai_api_key
        
        self.language_processors = {
            "python": self._extract_python_context,
            "javascript": self._extract_javascript_context,
            "typescript": self._extract_typescript_context,
            "java": self._extract_java_context,
            "go": self._extract_go_context,
            "csharp": self._extract_csharp_context,
            "aspx": self._extract_aspx_context,
        }

    def extract_file_context(
        self, file_path: str, content: str, language: str
    ) -> FileContext:
        """Extract comprehensive context from a file"""

        if language in self.language_processors:
            return self.language_processors[language](file_path, content)
        else:
            return self._extract_generic_context(file_path, content, language)

    def _extract_python_context(self, file_path: str, content: str) -> FileContext:
        """Extract context from Python files using AST"""
        try:
            tree = ast.parse(content)

            functions = []
            classes = []
            imports = []
            global_variables = []

            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_context = self._extract_python_function_context(
                        node, content, file_path
                    )
                    functions.append(func_context)

                elif isinstance(node, ast.ClassDef):
                    class_context = self._extract_python_class_context(
                        node, content, file_path
                    )
                    classes.append(class_context)

                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    imports.extend(self._extract_python_imports(node))

                elif isinstance(node, ast.Assign) and isinstance(
                    node.targets[0], ast.Name
                ):
                    global_variables.append(node.targets[0].id)

            # Calculate file complexity
            complexity_score = self._calculate_file_complexity(functions, classes)

            # Generate purpose summary
            purpose_summary = self._generate_purpose_summary(
                file_path, functions, classes, imports
            )

            # Generate context tags
            context_tags = self._generate_context_tags(
                file_path, functions, classes, imports
            )

            return FileContext(
                path=file_path,
                language="python",
                size=len(content),
                lines_of_code=len(content.split("\n")),
                imports=imports,
                functions=functions,
                classes=classes,
                global_variables=global_variables,
                complexity_score=complexity_score,
                purpose_summary=purpose_summary,
                context_tags=context_tags,
            )

        except SyntaxError:
            return self._extract_generic_context(file_path, content, "python")

    def _extract_python_function_context(
        self, node: ast.FunctionDef, content: str, file_path: str
    ) -> FunctionContext:
        """Extract detailed context for Python functions"""
        lines = content.split("\n")

        # Extract source code
        source_lines = lines[node.lineno - 1 : node.end_lineno]
        source_code = "\n".join(source_lines)

        # Extract docstring
        docstring = ast.get_docstring(node)

        # Extract parameters
        parameters = []
        for arg in node.args.args:
            param_info = {"name": arg.arg}
            if arg.annotation:
                param_info["type"] = ast.unparse(arg.annotation)
            parameters.append(param_info)

        # Extract return type
        return_type = ast.unparse(node.returns) if node.returns else None

        # Calculate complexity (cyclomatic complexity approximation)
        complexity_score = self._calculate_function_complexity(node)

        # Extract dependencies
        dependencies = self._extract_function_dependencies(node)

        # Extract function calls
        calls_to = self._extract_function_calls(node)

        # Extract decorators
        decorators = [ast.unparse(decorator) for decorator in node.decorator_list]

        # Generate context summary
        context_summary = self._generate_function_context_summary(
            node.name, docstring, parameters, return_type, complexity_score
        )

        return FunctionContext(
            name=node.name,
            file_path=file_path,
            line_start=node.lineno,
            line_end=node.end_lineno or node.lineno,
            source_code=source_code,
            docstring=docstring,
            parameters=parameters,
            return_type=return_type,
            complexity_score=complexity_score,
            dependencies=dependencies,
            calls_to=calls_to,
            called_by=[],  # Will be populated during cross-referencing
            decorators=decorators,
            context_summary=context_summary,
        )

    def _extract_python_class_context(
        self, node: ast.ClassDef, content: str, file_path: str
    ) -> ClassContext:
        """Extract detailed context for Python classes"""
        lines = content.split("\n")

        # Extract source code
        source_lines = lines[node.lineno - 1 : node.end_lineno]
        source_code = "\n".join(source_lines)

        # Extract docstring
        docstring = ast.get_docstring(node)

        # Extract methods
        methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]

        # Extract attributes (basic implementation)
        attributes = []
        for n in node.body:
            if isinstance(n, ast.Assign):
                for target in n.targets:
                    if isinstance(target, ast.Attribute):
                        attributes.append(target.attr)

        # Extract inheritance
        inheritance = [ast.unparse(base) for base in node.bases]

        # Calculate complexity
        complexity_score = len(methods) + len(attributes)

        # Generate context summary
        context_summary = self._generate_class_context_summary(
            node.name, docstring, methods, attributes, inheritance
        )

        return ClassContext(
            name=node.name,
            file_path=file_path,
            line_start=node.lineno,
            line_end=node.end_lineno or node.lineno,
            source_code=source_code,
            docstring=docstring,
            methods=methods,
            attributes=attributes,
            inheritance=inheritance,
            complexity_score=complexity_score,
            context_summary=context_summary,
        )

    def _extract_python_imports(self, node) -> List[str]:
        """Extract import statements"""
        imports = []
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(f"import {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            for alias in node.names:
                imports.append(f"from {module} import {alias.name}")
        return imports

    def _extract_javascript_context(self, file_path: str, content: str) -> FileContext:
        """Extract context from JavaScript/TypeScript files"""
        # Basic regex-based extraction for JavaScript
        functions = self._extract_js_functions(content, file_path)
        classes = self._extract_js_classes(content, file_path)
        imports = self._extract_js_imports(content)

        return FileContext(
            path=file_path,
            language="javascript",
            size=len(content),
            lines_of_code=len(content.split("\n")),
            imports=imports,
            functions=functions,
            classes=classes,
            global_variables=[],
            complexity_score=len(functions) + len(classes),
            purpose_summary=self._generate_purpose_summary(
                file_path, functions, classes, imports
            ),
            context_tags=self._generate_context_tags(
                file_path, functions, classes, imports
            ),
        )

    def _extract_typescript_context(self, file_path: str, content: str) -> FileContext:
        """Extract context from TypeScript files"""
        return self._extract_javascript_context(
            file_path, content
        )  # Similar to JS for now

    def _extract_java_context(self, file_path: str, content: str) -> FileContext:
        """Extract context from Java files"""
        functions = self._extract_java_methods(content, file_path)
        classes = self._extract_java_classes(content, file_path)
        imports = self._extract_java_imports(content)

        return FileContext(
            path=file_path,
            language="java",
            size=len(content),
            lines_of_code=len(content.split("\n")),
            imports=imports,
            functions=functions,
            classes=classes,
            global_variables=[],
            complexity_score=len(functions) + len(classes),
            purpose_summary=self._generate_purpose_summary(
                file_path, functions, classes, imports
            ),
            context_tags=self._generate_context_tags(
                file_path, functions, classes, imports
            ),
        )

    def _extract_go_context(self, file_path: str, content: str) -> FileContext:
        """Extract context from Go files"""
        functions = self._extract_go_functions(content, file_path)
        imports = self._extract_go_imports(content)

        return FileContext(
            path=file_path,
            language="go",
            size=len(content),
            lines_of_code=len(content.split("\n")),
            imports=imports,
            functions=functions,
            classes=[],  # Go doesn't have classes
            global_variables=[],
            complexity_score=len(functions),
            purpose_summary=self._generate_purpose_summary(
                file_path, functions, [], imports
            ),
            context_tags=self._generate_context_tags(file_path, functions, [], imports),
        )

    def _extract_generic_context(
        self, file_path: str, content: str, language: str
    ) -> FileContext:
        """Extract basic context for unsupported languages"""
        return FileContext(
            path=file_path,
            language=language,
            size=len(content),
            lines_of_code=len(content.split("\n")),
            imports=[],
            functions=[],
            classes=[],
            global_variables=[],
            complexity_score=0,
            purpose_summary=f"Generic {language} file",
            context_tags=[language],
        )

    def _calculate_function_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity of a function"""
        complexity = 1  # Base complexity

        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.Try, ast.With)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1

        return complexity

    def _calculate_file_complexity(
        self, functions: List[FunctionContext], classes: List[ClassContext]
    ) -> int:
        """Calculate overall file complexity"""
        func_complexity = sum(f.complexity_score for f in functions)
        class_complexity = sum(c.complexity_score for c in classes)
        return func_complexity + class_complexity

    def _extract_function_dependencies(self, node: ast.FunctionDef) -> List[str]:
        """Extract function dependencies (imported modules used)"""
        dependencies = set()

        for child in ast.walk(node):
            if isinstance(child, ast.Name):
                dependencies.add(child.id)
            elif isinstance(child, ast.Attribute):
                if isinstance(child.value, ast.Name):
                    dependencies.add(child.value.id)

        return list(dependencies)

    def _extract_function_calls(self, node: ast.FunctionDef) -> List[str]:
        """Extract function calls made by this function"""
        calls = set()

        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                if isinstance(child.func, ast.Name):
                    calls.add(child.func.id)
                elif isinstance(child.func, ast.Attribute):
                    calls.add(child.func.attr)

        return list(calls)

    def _generate_function_context_summary(
        self,
        name: str,
        docstring: Optional[str],
        parameters: List[Dict],
        return_type: Optional[str],
        complexity: int,
    ) -> str:
        """Generate a context summary for a function"""
        summary_parts = [f"Function '{name}'"]

        if docstring:
            summary_parts.append(f"Purpose: {docstring.split('.')[0]}")

        if parameters:
            param_names = [p["name"] for p in parameters]
            summary_parts.append(f"Parameters: {', '.join(param_names)}")

        if return_type:
            summary_parts.append(f"Returns: {return_type}")

        complexity_level = (
            "Low" if complexity <= 5 else "Medium" if complexity <= 10 else "High"
        )
        summary_parts.append(f"Complexity: {complexity_level}")

        return " | ".join(summary_parts)

    def _generate_class_context_summary(
        self,
        name: str,
        docstring: Optional[str],
        methods: List[str],
        attributes: List[str],
        inheritance: List[str],
    ) -> str:
        """Generate a context summary for a class"""
        summary_parts = [f"Class '{name}'"]

        if docstring:
            summary_parts.append(f"Purpose: {docstring.split('.')[0]}")

        if methods:
            summary_parts.append(
                f"Methods: {len(methods)} ({', '.join(methods[:3])}{'...' if len(methods) > 3 else ''})"
            )

        if inheritance:
            summary_parts.append(f"Inherits: {', '.join(inheritance)}")

        return " | ".join(summary_parts)

    def _generate_purpose_summary(
        self,
        file_path: str,
        functions: List[FunctionContext],
        classes: List[ClassContext],
        imports: List[str],
    ) -> str:
        """Generate a purpose summary for the file"""
        file_name = os.path.basename(file_path)

        # Infer purpose from filename
        purpose_hints = []
        if "test" in file_name.lower():
            purpose_hints.append("testing")
        if "config" in file_name.lower():
            purpose_hints.append("configuration")
        if "util" in file_name.lower() or "helper" in file_name.lower():
            purpose_hints.append("utilities")
        if "main" in file_name.lower() or "app" in file_name.lower():
            purpose_hints.append("application entry point")

        # Infer from imports
        if any("flask" in imp.lower() for imp in imports):
            purpose_hints.append("web application")
        if any("pandas" in imp.lower() for imp in imports):
            purpose_hints.append("data processing")
        if any("requests" in imp.lower() for imp in imports):
            purpose_hints.append("HTTP client")

        # Infer from function/class names
        if any("api" in func.name.lower() for func in functions):
            purpose_hints.append("API handling")
        if any("database" in cls.name.lower() for cls in classes):
            purpose_hints.append("database operations")

        if purpose_hints:
            return f"File appears to handle: {', '.join(purpose_hints)}"
        else:
            return f"General {file_path.split('.')[-1]} module with {len(functions)} functions and {len(classes)} classes"

    def _generate_context_tags(
        self,
        file_path: str,
        functions: List[FunctionContext],
        classes: List[ClassContext],
        imports: List[str],
    ) -> List[str]:
        """Generate context tags for better searchability"""
        tags = set()

        # Add file type
        tags.add(file_path.split(".")[-1])

        # Add filename-based tags
        filename = os.path.basename(file_path).lower()
        if "test" in filename:
            tags.add("testing")
        if "config" in filename:
            tags.add("configuration")
        if "util" in filename or "helper" in filename:
            tags.add("utility")
        if "model" in filename:
            tags.add("data-model")
        if "view" in filename or "ui" in filename:
            tags.add("user-interface")
        if "controller" in filename or "handler" in filename:
            tags.add("request-handling")

        # Add import-based tags
        for imp in imports:
            imp_lower = imp.lower()
            if "flask" in imp_lower or "django" in imp_lower or "fastapi" in imp_lower:
                tags.add("web-framework")
            if "pandas" in imp_lower or "numpy" in imp_lower:
                tags.add("data-science")
            if "requests" in imp_lower or "urllib" in imp_lower:
                tags.add("http-client")
            if "sqlite" in imp_lower or "mysql" in imp_lower or "postgres" in imp_lower:
                tags.add("database")
            if "json" in imp_lower or "xml" in imp_lower or "yaml" in imp_lower:
                tags.add("data-serialization")

        # Add function-based tags
        for func in functions:
            func_lower = func.name.lower()
            if "test" in func_lower:
                tags.add("testing")
            if any(word in func_lower for word in ["get", "fetch", "retrieve", "load"]):
                tags.add("data-retrieval")
            if any(word in func_lower for word in ["save", "store", "write", "insert"]):
                tags.add("data-storage")
            if any(word in func_lower for word in ["validate", "check", "verify"]):
                tags.add("validation")
            if any(word in func_lower for word in ["parse", "format", "convert"]):
                tags.add("data-transformation")

        # Add class-based tags
        for cls in classes:
            cls_lower = cls.name.lower()
            if "model" in cls_lower:
                tags.add("data-model")
            if "view" in cls_lower:
                tags.add("view-component")
            if "controller" in cls_lower:
                tags.add("controller")
            if "service" in cls_lower:
                tags.add("service-layer")
            if "client" in cls_lower:
                tags.add("client-component")
            if "server" in cls_lower:
                tags.add("server-component")

        return list(tags)

    # Language-specific extraction methods (simplified implementations)
    def _extract_js_functions(
        self, content: str, file_path: str
    ) -> List[FunctionContext]:
        """Extract JavaScript functions using regex"""
        functions = []

        # Regular expressions for different function patterns
        function_patterns = [
            r"function\s+(\w+)\s*\([^)]*\)\s*\{",  # function name() {}
            r"const\s+(\w+)\s*=\s*\([^)]*\)\s*=>\s*\{",  # const name = () => {}
            r"(\w+)\s*:\s*function\s*\([^)]*\)\s*\{",  # name: function() {}
            r"(\w+)\s*\([^)]*\)\s*\{",  # name() {} (method in class)
        ]

        lines = content.split("\n")
        for i, line in enumerate(lines):
            for pattern in function_patterns:
                matches = re.finditer(pattern, line)
                for match in matches:
                    func_name = match.group(1)
                    functions.append(
                        FunctionContext(
                            name=func_name,
                            file_path=file_path,
                            line_start=i + 1,
                            line_end=i + 1,  # Simplified
                            source_code=line.strip(),
                            docstring=None,
                            parameters=[],
                            return_type=None,
                            complexity_score=1,
                            dependencies=[],
                            calls_to=[],
                            called_by=[],
                            decorators=[],
                            context_summary=f"JavaScript function '{func_name}'",
                        )
                    )

        return functions

    def _extract_js_classes(self, content: str, file_path: str) -> List[ClassContext]:
        """Extract JavaScript classes using regex"""
        classes = []

        class_pattern = r"class\s+(\w+)(?:\s+extends\s+(\w+))?\s*\{"
        lines = content.split("\n")

        for i, line in enumerate(lines):
            match = re.search(class_pattern, line)
            if match:
                class_name = match.group(1)
                parent_class = match.group(2) if match.group(2) else None

                classes.append(
                    ClassContext(
                        name=class_name,
                        file_path=file_path,
                        line_start=i + 1,
                        line_end=i + 1,  # Simplified
                        source_code=line.strip(),
                        docstring=None,
                        methods=[],
                        attributes=[],
                        inheritance=[parent_class] if parent_class else [],
                        complexity_score=1,
                        context_summary=f"JavaScript class '{class_name}'",
                    )
                )

        return classes

    def _extract_js_imports(self, content: str) -> List[str]:
        """Extract JavaScript import statements"""
        imports = []

        import_patterns = [
            r'import\s+.*?\s+from\s+[\'"][^\'"]+[\'"]',
            r'const\s+.*?\s+=\s+require\([\'"][^\'"]+[\'"]\)',
            r'import\s+[\'"][^\'"]+[\'"]',
        ]

        for pattern in import_patterns:
            matches = re.findall(pattern, content)
            imports.extend(matches)

        return imports

    def _extract_java_methods(
        self, content: str, file_path: str
    ) -> List[FunctionContext]:
        """Extract Java methods using regex"""
        functions = []

        # Simplified Java method pattern
        method_pattern = r"(?:public|private|protected)?\s*(?:static)?\s*\w+\s+(\w+)\s*\([^)]*\)\s*\{"
        lines = content.split("\n")

        for i, line in enumerate(lines):
            matches = re.finditer(method_pattern, line)
            for match in matches:
                method_name = match.group(1)
                functions.append(
                    FunctionContext(
                        name=method_name,
                        file_path=file_path,
                        line_start=i + 1,
                        line_end=i + 1,
                        source_code=line.strip(),
                        docstring=None,
                        parameters=[],
                        return_type=None,
                        complexity_score=1,
                        dependencies=[],
                        calls_to=[],
                        called_by=[],
                        decorators=[],
                        context_summary=f"Java method '{method_name}'",
                    )
                )

        return functions

    def _extract_java_classes(self, content: str, file_path: str) -> List[ClassContext]:
        """Extract Java classes using regex"""
        classes = []

        class_pattern = r"(?:public|private|protected)?\s*class\s+(\w+)(?:\s+extends\s+(\w+))?(?:\s+implements\s+([^{]+))?\s*\{"
        lines = content.split("\n")

        for i, line in enumerate(lines):
            match = re.search(class_pattern, line)
            if match:
                class_name = match.group(1)
                parent_class = match.group(2) if match.group(2) else None
                interfaces = match.group(3).split(",") if match.group(3) else []

                inheritance = []
                if parent_class:
                    inheritance.append(parent_class)
                inheritance.extend([i.strip() for i in interfaces])

                classes.append(
                    ClassContext(
                        name=class_name,
                        file_path=file_path,
                        line_start=i + 1,
                        line_end=i + 1,
                        source_code=line.strip(),
                        docstring=None,
                        methods=[],
                        attributes=[],
                        inheritance=inheritance,
                        complexity_score=1,
                        context_summary=f"Java class '{class_name}'",
                    )
                )

        return classes

    def _extract_java_imports(self, content: str) -> List[str]:
        """Extract Java import statements"""
        import_pattern = r"import\s+[^;]+;"
        return re.findall(import_pattern, content)

    def _extract_go_functions(
        self, content: str, file_path: str
    ) -> List[FunctionContext]:
        """Extract Go functions using regex"""
        functions = []

        func_pattern = (
            r"func\s+(?:\([^)]*\)\s+)?(\w+)\s*\([^)]*\)(?:\s*\([^)]*\))?\s*\{"
        )
        lines = content.split("\n")

        for i, line in enumerate(lines):
            matches = re.finditer(func_pattern, line)
            for match in matches:
                func_name = match.group(1)
                functions.append(
                    FunctionContext(
                        name=func_name,
                        file_path=file_path,
                        line_start=i + 1,
                        line_end=i + 1,
                        source_code=line.strip(),
                        docstring=None,
                        parameters=[],
                        return_type=None,
                        complexity_score=1,
                        dependencies=[],
                        calls_to=[],
                        called_by=[],
                        decorators=[],
                        context_summary=f"Go function '{func_name}'",
                    )
                )

        return functions

    def _extract_go_imports(self, content: str) -> List[str]:
        """Extract Go import statements"""
        imports = []

        # Single import
        single_import = re.findall(r'import\s+"[^"]+"', content)
        imports.extend(single_import)

        # Multi-line imports
        multi_import_match = re.search(r"import\s*\(\s*([^)]+)\)", content, re.DOTALL)
        if multi_import_match:
            import_lines = multi_import_match.group(1).strip().split("\n")
            for line in import_lines:
                line = line.strip()
                if line and not line.startswith("//"):
                    imports.append(line)

        return imports

    def _extract_csharp_context(self, file_path: str, content: str) -> FileContext:
        """Extract context from C# files using LLM for enhanced parsing"""
        # Check if LLM analysis is enabled and available
        if self.use_llm_for_csharp:
            try:
                # Use LLM to extract C# code elements
                llm_analysis = self._analyze_csharp_with_llm(content, file_path)
                
                # Convert LLM analysis to our data structures
                functions = self._convert_llm_functions_to_context(llm_analysis.get('functions', []), file_path)
                classes = self._convert_llm_classes_to_context(llm_analysis.get('classes', []), file_path)
                imports = llm_analysis.get('imports', []) or self._extract_csharp_imports(content)
                
                # If LLM provided results, use them
                if functions or classes or llm_analysis.get('imports'):
                    return FileContext(
                        path=file_path,
                        language="csharp",
                        size=len(content),
                        lines_of_code=len(content.split("\n")),
                        imports=imports,
                        functions=functions,
                        classes=classes,
                        global_variables=llm_analysis.get('global_variables', []),
                        complexity_score=len(functions) + len(classes),
                        purpose_summary=self._generate_purpose_summary(
                            file_path, functions, classes, imports
                        ),
                        context_tags=self._generate_context_tags(
                            file_path, functions, classes, imports
                        ),
                    )
            except Exception as e:
                print(f"LLM extraction failed for {file_path}, falling back to regex: {e}")
        
        # Fallback to regex-based extraction
        functions = self._extract_csharp_methods(content, file_path)
        classes = self._extract_csharp_classes(content, file_path)
        imports = self._extract_csharp_imports(content)
        
        return FileContext(
            path=file_path,
            language="csharp",
            size=len(content),
            lines_of_code=len(content.split("\n")),
            imports=imports,
            functions=functions,
            classes=classes,
            global_variables=[],
            complexity_score=len(functions) + len(classes),
            purpose_summary=self._generate_purpose_summary(
                file_path, functions, classes, imports
            ),
            context_tags=self._generate_context_tags(
                file_path, functions, classes, imports
            ),
        )

    def _extract_aspx_context(self, file_path: str, content: str) -> FileContext:
        """Extract context from ASPX files"""
        # Extract server-side code blocks and controls
        code_blocks = self._extract_aspx_code_blocks(content, file_path)
        controls = self._extract_aspx_controls(content, file_path)
        directives = self._extract_aspx_directives(content)

        return FileContext(
            path=file_path,
            language="aspx",
            size=len(content),
            lines_of_code=len(content.split("\n")),
            imports=directives,
            functions=code_blocks,
            classes=controls,  # Using classes to represent controls
            global_variables=[],
            complexity_score=len(code_blocks) + len(controls),
            purpose_summary=self._generate_aspx_purpose_summary(
                file_path, code_blocks, controls, directives
            ),
            context_tags=self._generate_aspx_context_tags(
                file_path, code_blocks, controls, directives
            ),
        )

    def _extract_csharp_methods(
        self, content: str, file_path: str
    ) -> List[FunctionContext]:
        """Extract C# methods using regex"""
        functions = []

        # C# method patterns
        method_patterns = [
            r"(?:public|private|protected|internal)?\s*(?:static)?\s*(?:virtual|override|abstract)?\s*\w+(?:\[\])?\s+(\w+)\s*\([^)]*\)\s*",
            r"(?:public|private|protected|internal)?\s*(?:async\s+)?(?:static\s+)?(?:virtual\s+|override\s+|abstract\s+)?\w+(?:\[\])?\s+(\w+)\s*\([^)]*\)\s*",
        ]

        lines = content.split("\n")

        for i, line in enumerate(lines):
            for pattern in method_patterns:
                matches = re.finditer(pattern, line)
                for match in matches:
                    method_name = match.group(1)
                    # Skip property accessors and common keywords
                    if method_name.lower() not in [
                        "get",
                        "set",
                        "add",
                        "remove",
                        "class",
                        "interface",
                        "struct",
                        "enum",
                    ]:
                        functions.append(
                            FunctionContext(
                                name=method_name,
                                file_path=file_path,
                                line_start=i + 1,
                                line_end=i + 1,
                                source_code=line.strip(),
                                docstring=self._extract_csharp_xml_doc(content, i),
                                parameters=self._extract_csharp_parameters(line),
                                return_type=self._extract_csharp_return_type(line),
                                complexity_score=1,
                                dependencies=[],
                                calls_to=[],
                                called_by=[],
                                decorators=self._extract_csharp_attributes(content, i),
                                context_summary=f"C# method '{method_name}'",
                            )
                        )

        return functions

    def _extract_csharp_classes(
        self, content: str, file_path: str
    ) -> List[ClassContext]:
        """Extract C# classes, interfaces, and structs using regex"""
        classes = []

        class_patterns = [
            r"(?:public|private|protected|internal)?\s*(?:partial\s+)?(?:abstract\s+|sealed\s+)?class\s+(\w+)(?:\s*:\s*([^{]+))?\s*\{",
            r"(?:public|private|protected|internal)?\s*interface\s+(\w+)(?:\s*:\s*([^{]+))?\s*\{",
            r"(?:public|private|protected|internal)?\s*struct\s+(\w+)(?:\s*:\s*([^{]+))?\s*\{",
            r"(?:public|private|protected|internal)?\s*enum\s+(\w+)(?:\s*:\s*([^{]+))?\s*\{",
        ]

        lines = content.split("\n")
        for i, line in enumerate(lines):
            for pattern in class_patterns:
                match = re.search(pattern, line)
                if match:
                    class_name = match.group(1)
                    inheritance_part = match.group(2) if match.group(2) else None

                    inheritance = []
                    if inheritance_part:
                        inheritance = [
                            item.strip() for item in inheritance_part.split(",")
                        ]

                    class_type = "class"
                    if "interface" in line.lower():
                        class_type = "interface"
                    elif "struct" in line.lower():
                        class_type = "struct"
                    elif "enum" in line.lower():
                        class_type = "enum"

                    classes.append(
                        ClassContext(
                            name=class_name,
                            file_path=file_path,
                            line_start=i + 1,
                            line_end=i + 1,
                            source_code=line.strip(),
                            docstring=self._extract_csharp_xml_doc(content, i),
                            methods=[],
                            attributes=[],
                            inheritance=inheritance,
                            complexity_score=1,
                            context_summary=f"C# {class_type} '{class_name}'",
                        )
                    )

        return classes

    def _extract_csharp_imports(self, content: str) -> List[str]:
        """Extract C# using statements"""
        using_pattern = r"using\s+[^;]+;"
        return re.findall(using_pattern, content)

    def _extract_csharp_xml_doc(self, content: str, line_index: int) -> Optional[str]:
        """Extract XML documentation comments for C# methods/classes"""
        lines = content.split("\n")
        doc_lines = []

        # Look backwards for XML doc comments
        for i in range(line_index - 1, max(0, line_index - 10), -1):
            line = lines[i].strip()
            if line.startswith("///"):
                doc_lines.insert(0, line[3:].strip())
            elif line and not line.startswith("//"):
                break

        return " ".join(doc_lines) if doc_lines else None

    def _extract_csharp_parameters(self, method_line: str) -> List[Dict[str, Any]]:
        """Extract parameter information from C# method signature"""
        parameters = []

        # Extract parameter section
        param_match = re.search(r"\(([^)]*)\)", method_line)
        if param_match:
            param_string = param_match.group(1).strip()
            if param_string:
                # Split by comma, but be careful of generic types
                param_parts = re.split(r",(?![^<>]*>)", param_string)

                for part in param_parts:
                    part = part.strip()
                    if part:
                        # Simple parsing: last word is parameter name
                        parts = part.split()
                        if len(parts) >= 2:
                            param_name = parts[-1]
                            param_type = " ".join(parts[:-1])
                            parameters.append({"name": param_name, "type": param_type})

        return parameters

    def _extract_csharp_return_type(self, method_line: str) -> Optional[str]:
        """Extract return type from C# method signature"""
        # Look for the return type pattern
        match = re.search(
            r"(?:public|private|protected|internal)?\s*(?:static)?\s*(?:virtual|override|abstract)?\s*(\w+(?:<[^>]+>)?(?:\[\])?)\s+\w+\s*\(",
            method_line,
        )
        if match:
            return match.group(1)
        return None

    def _extract_csharp_attributes(self, content: str, line_index: int) -> List[str]:
        """Extract C# attributes (decorators) for methods/classes"""
        lines = content.split("\n")
        attributes = []

        # Look backwards for attributes
        for i in range(line_index - 1, max(0, line_index - 5), -1):
            line = lines[i].strip()
            if line.startswith("[") and line.endswith("]"):
                attributes.insert(0, line)
            elif line and not line.startswith("//"):
                break

        return attributes

    def _analyze_csharp_with_llm(self, content: str, file_path: str) -> Dict:
        """Use LLM to analyze C# code and extract structured information"""
        try:
            from openai import OpenAI
            import os
            
            # Initialize OpenAI client with API key
            if self.openai_api_key:
                client = OpenAI(api_key=self.openai_api_key)
            elif os.getenv('OPENAI_API_KEY'):
                client = OpenAI()  # Uses environment variable
            else:
                raise Exception("OpenAI API key not provided")
            
            prompt = f"""
            Analyze the following C# code and extract structured information. Return a JSON object with the following structure:

            {{
                "imports": ["list of using statements"],
                "global_variables": ["list of global/static variables"],
                "classes": [
                    {{
                        "name": "class name",
                        "type": "class|interface|struct|enum",
                        "line_start": line_number,
                        "line_end": line_number,
                        "docstring": "XML documentation summary or null",
                        "methods": ["method1", "method2"],
                        "properties": ["property1", "property2"],
                        "fields": ["field1", "field2"],
                        "inheritance": ["base classes and interfaces"],
                        "attributes": ["[Attribute1]", "[Attribute2]"],
                        "access_modifier": "public|private|protected|internal",
                        "is_abstract": boolean,
                        "is_sealed": boolean,
                        "is_static": boolean
                    }}
                ],
                "functions": [
                    {{
                        "name": "method name",
                        "line_start": line_number,
                        "line_end": line_number,
                        "return_type": "return type",
                        "parameters": [
                            {{
                                "name": "param name",
                                "type": "param type",
                                "default_value": "default value or null",
                                "is_optional": boolean
                            }}
                        ],
                        "docstring": "XML documentation summary or null",
                        "access_modifier": "public|private|protected|internal",
                        "is_static": boolean,
                        "is_async": boolean,
                        "is_virtual": boolean,
                        "is_override": boolean,
                        "is_abstract": boolean,
                        "attributes": ["[Attribute1]", "[Attribute2]"],
                        "complexity_estimate": estimated_cyclomatic_complexity,
                        "calls_to": ["method calls within this method"]
                    }}
                ]
            }}

            C# Code to analyze:
            ```csharp
            {content}
            ```

            Focus on accuracy and completeness. If you cannot determine a value, use null or empty array as appropriate.
            """

            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a C# code analysis expert. Analyze the provided C# code and return structured JSON data with all classes, methods, properties, and other code elements."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,  # Low temperature for consistent results
                max_tokens=4000
            )

            # Parse the JSON response
            import json
            result = json.loads(response.choices[0].message.content)
            return result

        except Exception as e:
            print(f"LLM analysis failed: {e}")
            # Return empty structure on failure
            return {
                "imports": [],
                "global_variables": [],
                "classes": [],
                "functions": []
            }

    def _convert_llm_functions_to_context(self, llm_functions: List[Dict], file_path: str) -> List[FunctionContext]:
        """Convert LLM function analysis to FunctionContext objects"""
        functions = []
        
        for func_data in llm_functions:
            # Extract parameters
            parameters = []
            for param in func_data.get('parameters', []):
                parameters.append({
                    'name': param.get('name', ''),
                    'type': param.get('type', ''),
                    'default_value': param.get('default_value'),
                    'is_optional': param.get('is_optional', False)
                })
            
            # Build context summary
            modifiers = []
            if func_data.get('access_modifier'):
                modifiers.append(func_data['access_modifier'])
            if func_data.get('is_static'):
                modifiers.append('static')
            if func_data.get('is_async'):
                modifiers.append('async')
            if func_data.get('is_virtual'):
                modifiers.append('virtual')
            if func_data.get('is_override'):
                modifiers.append('override')
            if func_data.get('is_abstract'):
                modifiers.append('abstract')
            
            modifier_str = ' '.join(modifiers) if modifiers else ''
            return_type = func_data.get('return_type', 'void')
            param_names = [p['name'] for p in parameters]
            param_str = ', '.join(param_names) if param_names else ''
            
            context_summary = f"C# method '{func_data['name']}'"
            if modifier_str:
                context_summary += f" ({modifier_str})"
            if return_type and return_type != 'void':
                context_summary += f" returns {return_type}"
            if param_str:
                context_summary += f" with parameters: {param_str}"

            functions.append(FunctionContext(
                name=func_data.get('name', ''),
                file_path=file_path,
                line_start=func_data.get('line_start', 1),
                line_end=func_data.get('line_end', 1),
                source_code='',  # LLM doesn't provide source code
                docstring=func_data.get('docstring'),
                parameters=parameters,
                return_type=return_type,
                complexity_score=func_data.get('complexity_estimate', 1),
                dependencies=[],
                calls_to=func_data.get('calls_to', []),
                called_by=[],
                decorators=func_data.get('attributes', []),
                context_summary=context_summary
            ))
        
        return functions

    def _convert_llm_classes_to_context(self, llm_classes: List[Dict], file_path: str) -> List[ClassContext]:
        """Convert LLM class analysis to ClassContext objects"""
        classes = []
        
        for class_data in llm_classes:
            # Build context summary
            class_type = class_data.get('type', 'class')
            modifiers = []
            if class_data.get('access_modifier'):
                modifiers.append(class_data['access_modifier'])
            if class_data.get('is_abstract'):
                modifiers.append('abstract')
            if class_data.get('is_sealed'):
                modifiers.append('sealed')
            if class_data.get('is_static'):
                modifiers.append('static')
            
            modifier_str = ' '.join(modifiers) if modifiers else ''
            
            context_summary = f"C# {class_type} '{class_data['name']}'"
            if modifier_str:
                context_summary += f" ({modifier_str})"
            
            methods = class_data.get('methods', [])
            properties = class_data.get('properties', [])
            if methods:
                context_summary += f" with {len(methods)} methods"
            if properties:
                context_summary += f" and {len(properties)} properties"

            classes.append(ClassContext(
                name=class_data.get('name', ''),
                file_path=file_path,
                line_start=class_data.get('line_start', 1),
                line_end=class_data.get('line_end', 1),
                source_code='',  # LLM doesn't provide source code
                docstring=class_data.get('docstring'),
                methods=methods,
                attributes=properties + class_data.get('fields', []),  # Combine properties and fields
                inheritance=class_data.get('inheritance', []),
                complexity_score=len(methods) + len(properties),
                context_summary=context_summary
            ))
        
        return classes

    def _extract_aspx_code_blocks(
        self, content: str, file_path: str
    ) -> List[FunctionContext]:
        """Extract server-side code blocks from ASPX files"""
        code_blocks = []

        # Extract <% %> code blocks
        inline_code_pattern = r"<%\s*(.*?)%>"
        matches = re.finditer(inline_code_pattern, content, re.DOTALL)

        for i, match in enumerate(matches):
            code_content = match.group(1).strip()
            if code_content:
                start_pos = match.start()
                line_num = content[:start_pos].count("\n") + 1

                code_blocks.append(
                    FunctionContext(
                        name=f"inline_code_{i + 1}",
                        file_path=file_path,
                        line_start=line_num,
                        line_end=line_num,
                        source_code=code_content,
                        docstring=None,
                        parameters=[],
                        return_type=None,
                        complexity_score=1,
                        dependencies=[],
                        calls_to=[],
                        called_by=[],
                        decorators=[],
                        context_summary=f"ASPX inline code block #{i + 1}",
                    )
                )

        # Extract <script runat="server"> blocks
        script_pattern = r'<script[^>]*runat\s*=\s*["\']server["\'][^>]*>(.*?)</script>'
        script_matches = re.finditer(script_pattern, content, re.DOTALL | re.IGNORECASE)

        for i, match in enumerate(script_matches):
            script_content = match.group(1).strip()
            if script_content:
                start_pos = match.start()
                line_num = content[:start_pos].count("\n") + 1

                code_blocks.append(
                    FunctionContext(
                        name=f"server_script_{i + 1}",
                        file_path=file_path,
                        line_start=line_num,
                        line_end=line_num,
                        source_code=script_content,
                        docstring=None,
                        parameters=[],
                        return_type=None,
                        complexity_score=2,
                        dependencies=[],
                        calls_to=[],
                        called_by=[],
                        decorators=[],
                        context_summary=f"ASPX server script block #{i + 1}",
                    )
                )

        return code_blocks

    def _extract_aspx_controls(
        self, content: str, file_path: str
    ) -> List[ClassContext]:
        """Extract ASPX controls and web forms elements"""
        controls = []

        # Extract ASP.NET server controls
        control_patterns = [
            r'<asp:(\w+)[^>]*id\s*=\s*["\']([^"\']+)["\'][^>]*>',
            r'<(\w+)[^>]*runat\s*=\s*["\']server["\'][^>]*id\s*=\s*["\']([^"\']+)["\'][^>]*>',
        ]

        for pattern in control_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                control_type = match.group(1)
                control_id = match.group(2)

                start_pos = match.start()
                line_num = content[:start_pos].count("\n") + 1

                # Extract properties from the control tag
                properties = self._extract_aspx_control_properties(match.group(0))

                controls.append(
                    ClassContext(
                        name=control_id,
                        file_path=file_path,
                        line_start=line_num,
                        line_end=line_num,
                        source_code=match.group(0),
                        docstring=None,
                        methods=[],
                        attributes=properties,
                        inheritance=[control_type],
                        complexity_score=1,
                        context_summary=f"ASPX {control_type} control '{control_id}'",
                    )
                )

        return controls

    def _extract_aspx_directives(self, content: str) -> List[str]:
        """Extract ASPX page directives"""
        directive_pattern = r"<%@\s*(\w+)[^%]*%>"
        return re.findall(directive_pattern, content, re.IGNORECASE)

    def _extract_aspx_control_properties(self, control_tag: str) -> List[str]:
        """Extract properties from ASPX control tag"""
        properties = []

        # Extract attribute="value" pairs
        attr_pattern = r'(\w+)\s*=\s*["\']([^"\']*)["\']'
        matches = re.findall(attr_pattern, control_tag)

        for attr_name, attr_value in matches:
            if attr_name.lower() not in ["id", "runat"]:
                properties.append(f"{attr_name}={attr_value}")

        return properties

    def _generate_aspx_purpose_summary(
        self,
        file_path: str,
        code_blocks: List[FunctionContext],
        controls: List[ClassContext],
        directives: List[str],
    ) -> str:
        """Generate purpose summary for ASPX files"""
        file_name = os.path.basename(file_path).lower()

        purpose_parts = ["ASPX web page"]

        if "master" in file_name:
            purpose_parts.append("master page template")
        elif "default" in file_name or "index" in file_name:
            purpose_parts.append("homepage/landing page")
        elif "login" in file_name:
            purpose_parts.append("authentication page")
        elif "admin" in file_name:
            purpose_parts.append("administrative interface")

        if controls:
            control_types = set()
            for control in controls:
                if control.inheritance:
                    control_types.add(control.inheritance[0].lower())

            if "gridview" in control_types or "datalist" in control_types:
                purpose_parts.append("data display")
            if "textbox" in control_types or "dropdownlist" in control_types:
                purpose_parts.append("user input form")
            if "button" in control_types or "linkbutton" in control_types:
                purpose_parts.append("interactive controls")

        return f"File appears to be: {', '.join(purpose_parts)} with {len(code_blocks)} code blocks and {len(controls)} controls"

    def _generate_aspx_context_tags(
        self,
        file_path: str,
        code_blocks: List[FunctionContext],
        controls: List[ClassContext],
        directives: List[str],
    ) -> List[str]:
        """Generate context tags for ASPX files"""
        tags = {"aspx", "web-page", "asp.net"}

        # Add filename-based tags
        filename = os.path.basename(file_path).lower()
        if "master" in filename:
            tags.add("master-page")
        if "default" in filename or "index" in filename:
            tags.add("homepage")
        if "login" in filename:
            tags.add("authentication")
        if "admin" in filename:
            tags.add("administration")

        # Add directive-based tags
        for directive in directives:
            if directive.lower() == "page":
                tags.add("web-page")
            elif directive.lower() == "master":
                tags.add("master-page")
            elif directive.lower() == "control":
                tags.add("user-control")

        # Add control-based tags
        control_types = set()
        for control in controls:
            if control.inheritance:
                control_type = control.inheritance[0].lower()
                control_types.add(control_type)

                if control_type in ["gridview", "datalist", "repeater"]:
                    tags.add("data-binding")
                elif control_type in [
                    "textbox",
                    "dropdownlist",
                    "checkbox",
                    "radiobutton",
                ]:
                    tags.add("form-input")
                elif control_type in ["button", "linkbutton", "imagebutton"]:
                    tags.add("user-interaction")
                elif control_type in ["panel", "placeholder", "multiview"]:
                    tags.add("layout-control")

        # Add code-based tags
        if code_blocks:
            tags.add("server-side-code")

        return list(tags)


if __name__ == "__main__":
    # Example usage
    print("🚀 Testing Advanced Context Extraction with LLM-Enhanced C# Analysis")
    print("=" * 80)
    
    # Try LLM extraction first (will fallback to regex if no API key)
    try:
        extractor = AdvancedContextExtractor(use_llm_for_csharp=True)
        print("✅ LLM-Enhanced C# extraction enabled (will fallback to regex if API key not available)")
    except:
        extractor = AdvancedContextExtractor(use_llm_for_csharp=False)
        print("⚠️  LLM extraction disabled, using regex-based parsing")

    # Test C# extraction
    sample_csharp_code = """
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using System.Security.Claims;
using CodeAgent.Services;
using CodeAgent.Models;
namespace CodeAgent.Controllers
{
  [ApiController]
  [Route("api/[controller]")]
  [Authorize(AuthenticationSchemes = JwtBearerDefaults.AuthenticationScheme)]
  public class UserController : ControllerBase
  {
    private readonly IUserService _userService;
    private readonly IImageService _imageService;
    private readonly ILogger<UserController> _logger;

    public UserController(IUserService userService, IImageService imageService, ILogger<UserController> logger)
    {
      _userService = userService;
      _imageService = imageService;
      _logger = logger;
    }

    [HttpGet("profile")]
    public async Task<IActionResult> GetProfile()
    {
      var userId = User.FindFirst(ClaimTypes.NameIdentifier)?.Value;
      if (string.IsNullOrEmpty(userId))
        return Unauthorized();

      var profile = await _userService.GetUserProfileAsync(userId);
      if (profile == null)
        return NotFound();

      return Ok(profile);
    }

    [HttpPut("profile")]
    public async Task<IActionResult> UpdateProfile([FromBody] UpdateProfileRequest request)
    {
      var userId = User.FindFirst(ClaimTypes.NameIdentifier)?.Value;
      if (string.IsNullOrEmpty(userId))
        return Unauthorized();

      var result = await _userService.UpdateUserProfileAsync(userId, request);
      if (!result.Success)
        return BadRequest(result.Message);

      return Ok(result.Data);
    }

    [HttpPost("profile/image")]
    public async Task<IActionResult> UploadProfileImage(IFormFile image)
    {
      if (image == null || image.Length == 0)
        return BadRequest("No image file provided");

      var userId = User.FindFirst(ClaimTypes.NameIdentifier)?.Value;
      if (string.IsNullOrEmpty(userId))
        return Unauthorized();

      if (!IsValidImage(image))
        return BadRequest("Invalid image format. Only JPG, PNG, and GIF are allowed.");

      if (image.Length > 5 * 1024 * 1024) // 5MB limit
        return BadRequest("Image size must be less than 5MB");

      var result = await _imageService.UploadProfileImageAsync(userId, image);
      if (!result.Success)
        return BadRequest(result.Message);

      return Ok(new { ImageUrl = result.Data });
    }

    [HttpDelete("profile/image")]
    public async Task<IActionResult> DeleteProfileImage()
    {
      var userId = User.FindFirst(ClaimTypes.NameIdentifier)?.Value;
      if (string.IsNullOrEmpty(userId))
        return Unauthorized();

      var result = await _imageService.DeleteProfileImageAsync(userId);
      if (!result.Success)
        return BadRequest(result.Message);

      return NoContent();
    }

    [HttpPost("oauth/google")]
    [AllowAnonymous]
    public async Task<IActionResult> GoogleOAuth([FromBody] GoogleOAuthRequest request)
    {
      var result = await _userService.AuthenticateGoogleUserAsync(request.IdToken);
      if (!result.Success)
        return BadRequest(result.Message);

      return Ok(new
      {
        AccessToken = result.Data.AccessToken,
        RefreshToken = result.Data.RefreshToken,
        ExpiresIn = result.Data.ExpiresIn
      });
    }

    [HttpPost("oauth/facebook")]
    [AllowAnonymous]
    public async Task<IActionResult> FacebookOAuth([FromBody] FacebookOAuthRequest request)
    {
      var result = await _userService.AuthenticateFacebookUserAsync(request.AccessToken);
      if (!result.Success)
        return BadRequest(result.Message);

      return Ok(new
      {
        AccessToken = result.Data.AccessToken,
        RefreshToken = result.Data.RefreshToken,
        ExpiresIn = result.Data.ExpiresIn
      });
    }

    [HttpPost("refresh-token")]
    [AllowAnonymous]
    public async Task<IActionResult> RefreshToken([FromBody] RefreshTokenRequest request)
    {
      var result = await _userService.RefreshTokenAsync(request.RefreshToken);
      if (!result.Success)
        return BadRequest(result.Message);

      return Ok(new
      {
        AccessToken = result.Data.AccessToken,
        RefreshToken = result.Data.RefreshToken,
        ExpiresIn = result.Data.ExpiresIn
      });
    }

    [HttpPost("logout")]
    public async Task<IActionResult> Logout()
    {
      var userId = User.FindFirst(ClaimTypes.NameIdentifier)?.Value;
      if (string.IsNullOrEmpty(userId))
        return Unauthorized();

      await _userService.LogoutUserAsync(userId);
      return NoContent();
    }

    [HttpGet("users")]
    [Authorize(Roles = "Admin")]
    public async Task<IActionResult> GetUsers([FromQuery] int page = 1, [FromQuery] int pageSize = 10)
    {
      var result = await _userService.GetUsersAsync(page, pageSize);
      return Ok(result);
    }

    private static bool IsValidImage(IFormFile file)
    {
      var allowedExtensions = new[] { ".jpg", ".jpeg", ".png", ".gif" };
      var extension = Path.GetExtension(file.FileName).ToLowerInvariant();
      return allowedExtensions.Contains(extension);
    }
  }

  public class UpdateProfileRequest
  {
    public string? FirstName { get; set; }
    public string? LastName { get; set; }
    public string? Email { get; set; }
    public string? PhoneNumber { get; set; }
    public DateTime? DateOfBirth { get; set; }
  }

  public class GoogleOAuthRequest
  {
    public required string IdToken { get; set; }
  }

  public class FacebookOAuthRequest
  {
    public required string AccessToken { get; set; }
  }

  public class RefreshTokenRequest
  {
    public required string RefreshToken { get; set; }
  }
}
"""

    # Test ASPX extraction
    sample_aspx_code = """
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head runat="server">
    <title>User Profile CRUD</title>
</head>
<body>
    <form id="form1" runat="server">
        <h1>User Profile Management</h1>
        <div>
            <asp:Label ID="lblName" runat="server" Text="Name:"></asp:Label>
            <asp:TextBox ID="txtName" runat="server"></asp:TextBox><br />
            <asp:Label ID="lblEmail" runat="server" Text="Email:"></asp:Label>
            <asp:TextBox ID="txtEmail" runat="server"></asp:TextBox><br />
            <asp:Label ID="lblAddress" runat="server" Text="Address:"></asp:Label>
            <asp:TextBox ID="txtAddress" runat="server"></asp:TextBox><br />
        </div>
        <asp:Button ID="btnCreate" runat="server" Text="Create" /><asp:Button ID="btnRead" runat="server" Text="Read" />
        <asp:Button ID="btnUpdate" runat="server" Text="Update" /><asp:Button ID="btnDelete" runat="server" Text="Delete" />
        <br />
        <asp:GridView ID="gvUsers" runat="server" AutoGenerateColumns="true"></asp:GridView>
        <asp:Label ID="lblMessage" runat="server" Text=""></asp:Label>
    </form>
</body>
</html>
"""

    sample_python_code = '''
import os
import json
from typing import List, Dict

class DataProcessor:
    """Processes data from various sources"""
    
    def __init__(self, config_path: str):
        self.config = self.load_config(config_path)
        self.data = []
    
    def load_config(self, path: str) -> Dict:
        """Load configuration from file"""
        with open(path, 'r') as f:
            return json.load(f)
    
    def process_data(self, input_data: List[Dict]) -> List[Dict]:
        """Process input data and return results"""
        results = []
        for item in input_data:
            if self.validate_item(item):
                processed_item = self.transform_item(item)
                results.append(processed_item)
        return results
    
    def validate_item(self, item: Dict) -> bool:
        """Validate a single data item"""
        return 'id' in item and 'value' in item
    
    def transform_item(self, item: Dict) -> Dict:
        """Transform a single data item"""
        return {
            'id': item['id'],
            'processed_value': item['value'] * 2,
            'timestamp': self.get_timestamp()
        }
    
    def get_timestamp(self) -> str:
        """Get current timestamp"""
        import datetime
        return datetime.datetime.now().isoformat()

def main():
    """Main entry point"""
    processor = DataProcessor('config.json')
    data = [{'id': 1, 'value': 10}, {'id': 2, 'value': 20}]
    results = processor.process_data(data)
    print(f"Processed {len(results)} items")

if __name__ == "__main__":
    main()
'''

    context = extractor.extract_file_context(
        "data_processor.py", sample_python_code, "python"
    )

    print("File Context Summary:")
    print(f"Purpose: {context.purpose_summary}")
    print(f"Tags: {', '.join(context.context_tags)}")
    print(f"Complexity: {context.complexity_score}")
    print(f"Functions: {len(context.functions)}")
    print(f"Classes: {len(context.classes)}")
    print()

    print("Function Details:")
    for func in context.functions:
        print(f"- {func.context_summary}")
    print()

    print("Class Details:")
    for cls in context.classes:
        print(f"- {cls.context_summary}")

    # Test C# extraction
    print("\n" + "=" * 50)
    print("C# CONTEXT EXTRACTION TEST")
    print("=" * 50)

    csharp_context = extractor.extract_file_context(
        "UserController.cs", sample_csharp_code, "csharp"
    )

    print("C# File Context Summary:")
    print(f"Purpose: {csharp_context.purpose_summary}")
    print(f"Tags: {', '.join(csharp_context.context_tags)}")
    print(f"Complexity: {csharp_context.complexity_score}")
    print(f"Methods: {len(csharp_context.functions)}")
    print(f"Classes: {len(csharp_context.classes)}")
    print(f"Using statements: {len(csharp_context.imports)}")
    print()

    print("C# Method Details:")
    for func in csharp_context.functions:
        print(f"- {func.context_summary}")
        if func.parameters:
            print(
                f"  Parameters: {[p['name'] + ': ' + p.get('type', 'unknown') for p in func.parameters]}"
            )
        if func.return_type:
            print(f"  Return type: {func.return_type}")
        if func.decorators:
            print(f"  Attributes: {func.decorators}")
    print()

    print("C# Class Details:")
    for cls in csharp_context.classes:
        print(f"- {cls.context_summary}")
        if cls.inheritance:
            print(f"  Inheritance: {', '.join(cls.inheritance)}")

    # Test ASPX extraction
    print("\n" + "=" * 50)
    print("ASPX CONTEXT EXTRACTION TEST")
    print("=" * 50)

    aspx_context = extractor.extract_file_context(
        "Default.aspx", sample_aspx_code, "aspx"
    )

    print("ASPX File Context Summary:")
    print(f"Purpose: {aspx_context.purpose_summary}")
    print(f"Tags: {', '.join(aspx_context.context_tags)}")
    print(f"Complexity: {aspx_context.complexity_score}")
    print(f"Code blocks: {len(aspx_context.functions)}")
    print(f"Controls: {len(aspx_context.classes)}")
    print(f"Directives: {aspx_context.imports}")
    print()

    print("ASPX Code Block Details:")
    for func in aspx_context.functions:
        print(f"- {func.context_summary}")
    print()

    print("ASPX Control Details:")
    for cls in aspx_context.classes:
        print(f"- {cls.context_summary}")
        if cls.attributes:
            print(
                f"  Properties: {', '.join(cls.attributes[:3])}{'...' if len(cls.attributes) > 3 else ''}"
            )
