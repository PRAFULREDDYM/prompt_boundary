import ast
from typing import List, Optional
from prompt_boundary.scanner.models import RawPromptDef, RawLinkDef
from prompt_boundary.scanner.template_parser import TemplateParser
from prompt_boundary.scanner.import_resolver import ImportResolver
from prompt_boundary.constants import FRAMEWORK_DSPY

class DSPyExtractor:
    """
    Extracts DSPy Signatures and Modules.
    """

    def __init__(self, file_path: str, template_parser: TemplateParser, import_resolver: ImportResolver):
        self.file_path = file_path
        self.template_parser = template_parser
        self.import_resolver = import_resolver

    def extract(self, tree: ast.AST) -> (List[RawPromptDef], List[RawLinkDef]):
        prompts: List[RawPromptDef] = []
        links: List[RawLinkDef] = []
        
        for node in ast.walk(tree):
            # 1. dspy.Signature subclasses
            if isinstance(node, ast.ClassDef):
                is_signature = False
                for base in node.bases:
                    base_name = self._get_name(base)
                    if self.import_resolver.is_framework_import(base_name, "dspy") and "Signature" in base_name:
                        is_signature = True
                        break
                
                if is_signature:
                    prompt_def = self._extract_signature(node)
                    if prompt_def:
                        prompts.append(prompt_def)

            # 2. dspy.Predict / dspy.ChainOfThought(Signature)
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        link = self._extract_link_from_call(node.value, target.id)
                        if link:
                            links.append(link)

        return prompts, links

    def _extract_signature(self, node: ast.ClassDef) -> Optional[RawPromptDef]:
        # Docstring is the prompt template for DSPy Signatures
        docstring = ast.get_docstring(node) or ""
        
        vars_found = []
        # Inputs and outputs are variables
        for item in node.body:
            if isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name):
                        if isinstance(item.value, ast.Call):
                            call_name = self._get_name(item.value.func)
                            if "InputField" in call_name or "OutputField" in call_name:
                                vars_found.append(target.id)

        return RawPromptDef(
            name=node.name,
            template_text=docstring,
            file=self.file_path,
            line=node.lineno,
            framework=FRAMEWORK_DSPY,
            variables=vars_found or self.template_parser.extract_variables(docstring)
        )

    def _extract_link_from_call(self, node: ast.AST, var_name: str) -> Optional[RawLinkDef]:
        if not isinstance(node, ast.Call):
            return None
            
        call_name = self._get_name(node.func)
        if not self.import_resolver.is_framework_import(call_name, "dspy"):
            return None

        # Predict(Signature) -> Signature flows into Predict
        if any(x in call_name for x in ("Predict", "ChainOfThought", "ProgramOfThought")):
            if node.args:
                sig_name = self._get_name(node.args[0])
                if sig_name:
                    return RawLinkDef(
                        source_name=sig_name,
                        target_name=var_name,
                        link_type="dspy_signature_binding",
                        file=self.file_path,
                        line=node.lineno,
                        evidence=f"{call_name} binding"
                    )
        return None

    def _get_name(self, node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{self._get_name(node.value)}.{node.attr}"
        return ""
