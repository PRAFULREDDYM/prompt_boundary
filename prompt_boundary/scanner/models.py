from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

@dataclass(frozen=True)
class RawPromptDef:
    name: str
    template_text: str
    file: str
    line: int
    framework: str
    variables: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def node_id(self) -> str:
        """Standardized node ID: file:line::name"""
        return f"{self.file}:{self.line}::{self.name}"

@dataclass(frozen=True)
class RawLinkDef:
    source_name: str  # Can be a variable name or a node_id if already resolved
    target_name: str
    link_type: str
    file: str
    line: int
    evidence: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
