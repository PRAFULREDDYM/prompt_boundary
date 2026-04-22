import re
from typing import List, Set
from prompt_boundary.constants import BRANCH_KEYWORDS

class TemplateParser:
    """
    Parses prompt templates to extract variables and detect implicit branching.
    """

    # Matches {variable_name} - commonly used in f-strings and LangChain
    FSTRING_VAR_PATTERN = re.compile(r"(?<!\{)\{([a-zA-Z_][a-zA-Z0-9_]*)\}(?!\})")

    # Matches {{ variable_name }} - used in Jinja2
    JINJA2_VAR_PATTERN = re.compile(r"\{\{\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\}\}")

    def extract_variables(self, template_text: str) -> List[str]:
        """
        Extracts all variables from the template text.
        Supports both {var} and {{var}} patterns.
        """
        if not template_text:
            return []

        variables: Set[str] = set()

        # Extract {var}
        fstring_vars = self.FSTRING_VAR_PATTERN.findall(template_text)
        variables.update(fstring_vars)

        # Extract {{var}}
        jinja_vars = self.JINJA2_VAR_PATTERN.findall(template_text)
        variables.update(jinja_vars)

        return sorted(list(variables))

    def has_implicit_branch(self, template_text: str) -> bool:
        """
        Detects if the template text contains natural language branching logic.
        Uses heuristics defined in BRANCH_KEYWORDS.
        """
        if not template_text:
            return False

        lower_text = template_text.lower()

        for keyword in BRANCH_KEYWORDS:
            if keyword in lower_text:
                return True

        # Check for newline-separated conditional blocks (e.g., "if ... else ...")
        # This is a bit more complex, but we can look for "if" and "else" on new lines
        # or followed by common patterns.
        # For v0.1, the keyword list covers most cases.

        return False
