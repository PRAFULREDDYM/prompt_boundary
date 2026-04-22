from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

@dataclass(frozen=True)
class PromptNode:
    id: str                        # unique: "file.py::VariableName" or hash
    name: str                      # human-readable name
    file: str                      # source file path
    line: int                      # line number of definition
    framework: str                 # "langchain" | "llamaindex" | "dspy" | "raw"
    template_text: str             # the actual prompt string (or template)
    variables: List[str]           # input variables this prompt expects
    is_dead_code: bool = False     # no edges pointing to it, never called
    is_load_bearing: bool = False  # 3+ downstream prompts depend on it
    has_implicit_branch: bool = False # contains "if", "when", etc. in template
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class PromptEdge:
    source_id: str                 # upstream prompt node id
    target_id: str                 # downstream prompt node id
    edge_type: str                 # "feeds_output" | "shares_variable" | ...
    confidence: float              # 0.0-1.0
    evidence: str                  # human-readable explanation
    file: str
    line: int
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class PromptGraph:
    nodes: Dict[str, PromptNode] = field(default_factory=dict)
    edges: List[PromptEdge] = field(default_factory=list)
    scan_root: str = ""
    scanned_files: List[str] = field(default_factory=list)
    framework_counts: Dict[str, int] = field(default_factory=dict)
    created_at: str = ""           # ISO timestamp
