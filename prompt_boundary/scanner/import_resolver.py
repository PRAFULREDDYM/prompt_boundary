import ast
from typing import Dict, Set, Optional

class ImportResolver:
    """
    Tracks imports in a Python file to resolve framework aliases.
    """

    def __init__(self):
        # Maps alias to full module/class path
        # e.g., "lc" -> "langchain", "PT" -> "langchain.PromptTemplate"
        self.aliases: Dict[str, str] = {}
        # Set of modules imported directly
        # e.g., {"langchain", "llama_index"}
        self.imported_modules: Set[str] = set()

    def visit_file(self, tree: ast.AST):
        """
        Walks the AST to collect all imports.
        """
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.imported_modules.add(alias.name)
                    if alias.asname:
                        self.aliases[alias.asname] = alias.name
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                self.imported_modules.add(module)
                for alias in node.names:
                    full_path = f"{module}.{alias.name}"
                    if alias.asname:
                        self.aliases[alias.asname] = full_path
                    else:
                        self.aliases[alias.name] = full_path

    def resolve_name(self, name: str) -> str:
        """
        Resolves an alias to its full path.
        If not an alias, returns the name as is.
        Supports dotted names by resolving the first part.
        """
        if "." in name:
            parts = name.split(".")
            first = self.aliases.get(parts[0], parts[0])
            return ".".join([first] + parts[1:])
        return self.aliases.get(name, name)

    def is_framework_import(self, name: str, framework: str) -> bool:
        """
        Checks if a given name or its resolved path belongs to a framework.
        """
        resolved = self.resolve_name(name)
        return resolved.startswith(framework) or any(
            mod.startswith(framework) for mod in self.imported_modules if resolved.startswith(mod)
        )
