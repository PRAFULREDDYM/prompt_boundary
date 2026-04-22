import ast
from typing import List, Optional
from prompt_boundary.scanner.models import RawPromptDef, RawLinkDef
from prompt_boundary.scanner.template_parser import TemplateParser
from prompt_boundary.scanner.import_resolver import ImportResolver
from prompt_boundary.constants import FRAMEWORK_LLAMAINDEX

class LlamaIndexExtractor:
    """
    Extracts LlamaIndex prompts.
    """

    def __init__(self, file_path: str, template_parser: TemplateParser, import_resolver: ImportResolver):
        self.file_path = file_path
        self.template_parser = template_parser
        self.import_resolver = import_resolver

    def extract(self, tree: ast.AST) -> (List[RawPromptDef], List[RawLinkDef]):
        prompts: List[RawPromptDef] = []
        links: List[RawLinkDef] = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        var_name = target.id
                        prompt_def = self._extract_prompt_from_call(node.value, var_name)
                        if prompt_def:
                            prompts.append(prompt_def)

        return prompts, links

    def _extract_prompt_from_call(self, node: ast.AST, var_name: str) -> Optional[RawPromptDef]:
        if not isinstance(node, ast.Call):
            return None
            
        call_name = self._get_call_name(node.func)
        if not call_name:
            return None

        # Check if it's a LlamaIndex prompt class
        # llama_index uses 'llama_index' or 'llama_index.core' etc.
        if not (self.import_resolver.is_framework_import(call_name, "llama_index") or 
                self.import_resolver.is_framework_import(call_name, "llama_index_core")):
            return None

        template_text = ""
        
        # Handle PromptTemplate("...")
        if "PromptTemplate" in call_name or "QuestionAnswerPrompt" in call_name:
            # Positional argument usually contains the template
            if node.args:
                template_text = self._get_str_val(node.args[0])
            else:
                for kw in node.keywords:
                    if kw.arg in ("template", "prompt_template"):
                        template_text = self._get_str_val(kw.value)

        if template_text:
            return RawPromptDef(
                name=var_name,
                template_text=template_text,
                file=self.file_path,
                line=node.lineno,
                framework=FRAMEWORK_LLAMAINDEX,
                variables=self.template_parser.extract_variables(template_text)
            )
        return None

    def _get_call_name(self, func: ast.AST) -> str:
        if isinstance(func, ast.Name):
            return func.id
        elif isinstance(func, ast.Attribute):
            return f"{self._get_call_name(func.value)}.{func.attr}"
        return ""

    def _get_str_val(self, node: ast.AST) -> str:
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        return ""
