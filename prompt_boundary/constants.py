"""
Constants and heuristics for prompt-boundary.
"""

# Heuristics for implicit branching detection in natural language
BRANCH_KEYWORDS = [
    "if the",
    "if they ask",
    "if asked about",
    "when the user",
    "when asked",
    "depending on",
    "based on whether",
    "if {",
    "otherwise respond",
    "if this is a",
    "for questions about",
    "if the context contains",
    "when context includes",
]

# Proximity detection (Rule 3)
PROXIMITY_THRESHOLD = 50  # lines

# Directories to ignore during scanning
IGNORE_DIRS = {
    ".venv",
    "venv",
    ".git",
    "node_modules",
    "__pycache__",
    "dist",
    "build",
    ".mypy_cache",
    ".pytest_cache",
}

# Framework identifiers
FRAMEWORK_LANGCHAIN = "langchain"
FRAMEWORK_LLAMAINDEX = "llamaindex"
FRAMEWORK_DSPY = "dspy"
FRAMEWORK_RAW = "raw"

# Edge types
EDGE_FEEDS_OUTPUT = "feeds_output"
EDGE_SHARES_VARIABLE = "shares_variable"
EDGE_SEQUENTIAL_CHAIN = "sequential_chain"
EDGE_CONDITIONAL = "conditional"
EDGE_RUNTIME_OBSERVED = "runtime_observed"
EDGE_PROXIMITY = "proximity_heuristic"

# Confidence scores
CONFIDENCE_MAX = 1.0
CONFIDENCE_HIGH = 0.95
CONFIDENCE_MED = 0.6
CONFIDENCE_LOW = 0.4

# Mapping from edge rules to confidence
CONFIDENCE_MAP = {
    EDGE_SEQUENTIAL_CHAIN: 1.0,
    EDGE_FEEDS_OUTPUT: 0.9,
    EDGE_SHARES_VARIABLE: 0.6,
    EDGE_PROXIMITY: 0.4,
    EDGE_RUNTIME_OBSERVED: 1.0,
}
