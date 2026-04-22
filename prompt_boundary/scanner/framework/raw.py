import ast
from typing import List, Optional
from prompt_boundary.scanner.models import RawPromptDef
from prompt_boundary.scanner.template_parser import TemplateParser
from prompt_boundary.constants import FRAMEWORK_RAW

class RawExtractor:
    """
    Extracts raw strings and f-strings that appear to be prompts.
    """

    PROMPT_SUFFIXES = ("_prompt", "_template", "_instruction", "_system")
    LLM_METHODS = (".invoke", ".predict", ".run", ".complete", ".chat")

    def __init__(self, file_path: str, template_parser: TemplateParser):
        self.file_path = file_path
        self.template_parser = template_parser

    def extract(self, tree: ast.AST) -> List[RawPromptDef]:
        prompts: List[RawPromptDef] = []
        
        for node in ast.walk(tree):
            # Pattern: Var assignment where var name suggests it's a prompt
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        if any(target.id.lower().endswith(suffix) for suffix in self.PROMPT_SUFFIXES):
                            prompt_text = self._get_string_from_value(node.value)
                            if prompt_text:
                                prompts.append(self._create_def(target.id, prompt_text, node.lineno))

            # Pattern: Triple-quoted strings at module/class level (often used as prompts)
            # This is harder to distinguish from docstrings without context, 
            # but usually docstrings are Expr nodes at the start.
            
            # Pattern: Arguments passed to LLM methods
            if isinstance(node, ast.Call):
                func = node.func
                method_name = ""
                if isinstance(func, ast.Attribute):
                    method_name = func.attr
                
                if f".{method_name}" in self.LLM_METHODS:
                    for arg in node.args:
                        prompt_text = self._get_string_from_value(arg)
                        if prompt_text and len(prompt_text) > 50:
                            prompts.append(self._create_def(f"call_{node.lineno}", prompt_text, node.lineno))

        return prompts

    def _get_string_from_value(self, node: ast.AST) -> Optional[str]:
        """Extracts a literal string or f-string content from an AST node."""
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value.strip()
        elif isinstance(node, ast.JoinedStr):
            # It's an f-string. For static analysis, we'll try to reconstruct the template.
            parts = []
            for part in node.values:
                if isinstance(part, ast.Constant):
                    parts.append(str(part.value))
                elif isinstance(part, ast.FormattedValue):
                    # Represent variables as {var_name}
                    if isinstance(part.value, ast.Name):
                        parts.append(f"{{{part.value.id}}}")
                    else:
                        parts.append("{variable}")
            return "".join(parts).strip()
        return None

    def _create_def(self, name: str, text: str, line: int) -> RawPromptDef:
        return RawPromptDef(
            name=name,
            template_text=text,
            file=self.file_path,
            line=line,
            framework=FRAMEWORK_RAW,
            variables=self.template_parser.extract_variables(text)
        )
