import ast
from typing import List, Optional, Dict, Any
from prompt_boundary.scanner.models import RawPromptDef, RawLinkDef
from prompt_boundary.scanner.template_parser import TemplateParser
from prompt_boundary.scanner.import_resolver import ImportResolver
from prompt_boundary.constants import FRAMEWORK_LANGCHAIN

class LangChainExtractor:
    """
    Extracts LangChain prompts and chain relationships.
    """

    def __init__(self, file_path: str, template_parser: TemplateParser, import_resolver: ImportResolver):
        self.file_path = file_path
        self.template_parser = template_parser
        self.import_resolver = import_resolver

    def extract(self, tree: ast.AST) -> (List[RawPromptDef], List[RawLinkDef]):
        prompts: List[RawPromptDef] = []
        links: List[RawLinkDef] = []
        
        for node in ast.walk(tree):
            # 1. Direct prompt definitions
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        var_name = target.id
                        prompt_def = self._extract_prompt_from_call(node.value, var_name)
                        if prompt_def:
                            prompts.append(prompt_def)
                        
                        # 2. Chain definitions (LLMChain, etc.)
                        link = self._extract_link_from_call(node.value, var_name)
                        if link:
                            links.append(link)

            # 3. Sequential chains (unassigned calls still matter for internal ordering)
            # but usually they are assigned.
            if isinstance(node, ast.Call):
                seq_links = self._extract_sequential_links(node)
                if seq_links:
                    links.extend(seq_links)

        return prompts, links

    def _extract_prompt_from_call(self, node: ast.AST, var_name: str) -> Optional[RawPromptDef]:
        if not isinstance(node, ast.Call):
            return None
            
        call_name = self._get_call_name(node.func)
        if not call_name:
            return None

        # Check if it's a LangChain prompt class
        if not self.import_resolver.is_framework_import(call_name, "langchain"):
            return None

        template_text = ""
        input_vars = []

        # Handle PromptTemplate(...)
        if "PromptTemplate" in call_name:
            # Handle from_template
            if isinstance(node.func, ast.Attribute) and node.func.attr == "from_template":
                if node.args:
                    template_text = self._get_str_val(node.args[0])
            else:
                # Handle direct constructor PromptTemplate(template="...", ...)
                for kw in node.keywords:
                    if kw.arg == "template":
                        template_text = self._get_str_val(kw.value)
                    elif kw.arg == "input_variables":
                        if isinstance(kw.value, ast.List):
                            input_vars = [self._get_str_val(elt) for elt in kw.value.elts]

        # Handle ChatPromptTemplate.from_messages([...])
        elif "ChatPromptTemplate" in call_name:
            if isinstance(node.func, ast.Attribute) and node.func.attr == "from_messages":
                if node.args and isinstance(node.args[0], ast.List):
                    # Extract text from all messages
                    texts = []
                    for elt in node.args[0].elts:
                        if isinstance(elt, ast.Tuple) and len(elt.elts) == 2:
                            texts.append(self._get_str_val(elt.elts[1]))
                    template_text = "\n".join(filter(None, texts))

        if template_text:
            if not input_vars:
                input_vars = self.template_parser.extract_variables(template_text)
            return RawPromptDef(
                name=var_name,
                template_text=template_text,
                file=self.file_path,
                line=node.lineno,
                framework=FRAMEWORK_LANGCHAIN,
                variables=input_vars
            )
        return None

    def _extract_link_from_call(self, node: ast.AST, var_name: str) -> Optional[RawLinkDef]:
        if not isinstance(node, ast.Call):
            return None

        call_name = self._get_call_name(node.func)
        if not call_name or not self.import_resolver.is_framework_import(call_name, "langchain"):
            return None

        # Chain(prompt=my_prompt) -> my_prompt -> Chain
        if "Chain" in call_name and not "Sequential" in call_name:
            for kw in node.keywords:
                if kw.arg == "prompt":
                    if isinstance(kw.value, ast.Name):
                        return RawLinkDef(
                            source_name=kw.value.id,
                            target_name=var_name,
                            link_type="feeds_prompt",
                            file=self.file_path,
                            line=node.lineno,
                            evidence=f"{call_name} binding"
                        )
        return None

    def _extract_sequential_links(self, node: ast.Call) -> List[RawLinkDef]:
        call_name = self._get_call_name(node.func)
        if not call_name or not self.import_resolver.is_framework_import(call_name, "langchain"):
            return []

        links = []
        # SimpleSequentialChain(chains=[chain1, chain2]) -> chain1 -> chain2
        if "SimpleSequentialChain" in call_name:
            chain_list = []
            for kw in node.keywords:
                if kw.arg == "chains" and isinstance(kw.value, ast.List):
                    chain_list = [elt.id for elt in kw.value.elts if isinstance(elt, ast.Name)]
            
            if not chain_list and node.args and isinstance(node.args[0], ast.List):
                chain_list = [elt.id for elt in node.args[0].elts if isinstance(elt, ast.Name)]

            for i in range(len(chain_list) - 1):
                links.append(RawLinkDef(
                    source_name=chain_list[i],
                    target_name=chain_list[i+1],
                    link_type="sequential_chain",
                    file=self.file_path,
                    line=node.lineno,
                    evidence="SimpleSequentialChain order"
                ))
        return links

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
