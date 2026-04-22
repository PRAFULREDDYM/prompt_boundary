import ast
import os
import logging
from typing import List, Tuple, Set
from prompt_boundary.scanner.models import RawPromptDef, RawLinkDef
from prompt_boundary.scanner.template_parser import TemplateParser
from prompt_boundary.scanner.import_resolver import ImportResolver
from prompt_boundary.scanner.framework.raw import RawExtractor
from prompt_boundary.scanner.framework.langchain import LangChainExtractor
from prompt_boundary.scanner.framework.llamaindex import LlamaIndexExtractor
from prompt_boundary.scanner.framework.dspy import DSPyExtractor
from prompt_boundary.constants import IGNORE_DIRS

logger = logging.getLogger(__name__)

class ASTWalker:
    """
    Traverses a project directory, parses Python files, and extracts prompts/links.
    """

    def __init__(self, root: str):
        self.root = os.path.abspath(root)
        self.template_parser = TemplateParser()
        self.all_prompts: List[RawPromptDef] = []
        self.all_links: List[RawLinkDef] = []
        self.scanned_files: List[str] = []

    def scan(self) -> Tuple[List[RawPromptDef], List[RawLinkDef]]:
        """
        Recursively scans the root directory.
        """
        for dirpath, dirnames, filenames in os.walk(self.root):
            # Prune ignored directories
            dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
            
            for filename in filenames:
                if filename.endswith(".py"):
                    file_path = os.path.join(dirpath, filename)
                    rel_path = os.path.relpath(file_path, self.root)
                    self._scan_file(file_path, rel_path)
        
        return self.all_prompts, self.all_links

    def _scan_file(self, abs_path: str, rel_path: str):
        try:
            with open(abs_path, "r", encoding="utf-8") as f:
                source = f.read()
            
            tree = ast.parse(source)
            self.scanned_files.append(rel_path)
            
            # 1. Resolve imports
            import_resolver = ImportResolver()
            import_resolver.visit_file(tree)
            
            # 2. Extract prompts/links using framework-specific extractors
            extractors = [
                RawExtractor(rel_path, self.template_parser),
                LangChainExtractor(rel_path, self.template_parser, import_resolver),
                LlamaIndexExtractor(rel_path, self.template_parser, import_resolver),
                DSPyExtractor(rel_path, self.template_parser, import_resolver),
            ]
            
            for ex in extractors:
                # RawExtractor only returns prompts, others return (prompts, links)
                if isinstance(ex, RawExtractor):
                    prompts = ex.extract(tree)
                    self.all_prompts.extend(prompts)
                else:
                    prompts, links = ex.extract(tree)
                    self.all_prompts.extend(prompts)
                    self.all_links.extend(links)
            
            # 3. Extract assignment-based variable flow evidence
            # We'll look for: var_b = call(prompt=var_a)
            # This is already partially handled by LangChainExtractor, 
            # but we can add more generic evidence collection here.
            self._extract_generic_links(tree, rel_path)

        except Exception as e:
            logger.warning(f"Failed to parse {rel_path}: {e}")

    def _extract_generic_links(self, tree: ast.AST, rel_path: str):
        """
        Extracts generic variable flow evidence across frameworks.
        """
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                # Look for target = some_func(something=source)
                if isinstance(node.value, ast.Call):
                    targets = []
                    for t in node.targets:
                        if isinstance(t, ast.Name):
                            targets.append(t.id)
                    
                    if not targets:
                        continue
                    
                    # Search arguments and keywords for variable names
                    sources = []
                    for arg in node.value.args:
                        if isinstance(arg, ast.Name):
                            sources.append(arg.id)
                    for kw in node.value.keywords:
                        if isinstance(kw.value, ast.Name):
                            sources.append(kw.value.id)
                    
                    for src in sources:
                        for tgt in targets:
                            self.all_links.append(RawLinkDef(
                                source_name=src,
                                target_name=tgt,
                                link_type="variable_flow_evidence",
                                file=rel_path,
                                line=node.lineno,
                                evidence=f"Assignment flow: {src} -> {tgt}"
                            ))
