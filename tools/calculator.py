from typing import Dict, Any, Optional, List
import ast
from ..core.tool_base import Tool


class Calculator(Tool):
    SAFE_OPERATIONS = {
        '+', '-', '*', '/', '//', '%', '**', '(', ')',
        '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',
        '.', ' ', '\t'
    }

    def __init__(self):
        super().__init__()
        self.max_expression_length = 200
        self.name = "Calculator"

    def execute(self, query: str, **kwargs) -> Dict[str, Any]:
        try:
            expression = self._extract_expression(query)

            validation_error = self._validate_expression(expression)
            if validation_error:
                return {
                    'success': False,
                    'error': validation_error,
                    'tool': self.name
                }

            result = self._safe_eval(expression)

            return {
                'success': True,
                'result': result,
                'query': query,
                'tool': self.name
            }

        except ZeroDivisionError:
            return {
                'success': False,
                'error': 'Division by zero',
                'query': query,
                'tool': self.name
            }

        except SyntaxError:
            return {
                'success': False,
                'error': 'Invalid mathematical expression',
                'query': query,
                'tool': self.name
            }

        except Exception as e:
            return {
                'success': False,
                'error': f'Calculation error: {str(e)}',
                'query': query,
                'tool': self.name
            }

    def _extract_expression(self, query: str) -> str:
        q = query.strip()
        lowered = q.lower()
        prefixes = ["calculate", "what is", "what's", "compute", "evaluate"]
        for prefix in prefixes:
            if lowered.startswith(prefix):
                q = q[len(prefix):].strip()
                break
        return q.replace("equals", "").replace("?", "").strip()

    def _validate_expression(self, expression: str) -> Optional[str]:
        if not expression or not expression.strip():
            return "Empty expression"

        if len(expression) > self.max_expression_length:
            return f"Expression too long (max {self.max_expression_length} chars)"

        if "__" in expression:
            return "Invalid expression pattern"

        for char in expression:
            if char.isalpha():
                return f"Unsafe character in expression: '{char}'"
            if char not in self.SAFE_OPERATIONS:
                return f"Unsafe character in expression: '{char}'"

        try:
            ast.parse(expression, mode='eval')
        except SyntaxError:
            return "Invalid mathematical expression"

        return None

    def _safe_eval(self, expression: str) -> float:
        """Safely evaluate mathematical expressions using AST."""
        node = ast.parse(expression, mode='eval')

        allowed_nodes = (
            ast.Expression, ast.BinOp, ast.UnaryOp, ast.Num, ast.Constant,
            ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod, ast.FloorDiv,
            ast.UAdd, ast.USub, ast.Load, ast.Expr
        )

        for n in ast.walk(node):
            if not isinstance(n, allowed_nodes):
                raise ValueError(f"Disallowed element: {type(n).__name__}")

        return eval(compile(node, "<expr>", mode="eval"), {"__builtins__": {}})

    def get_description(self) -> str:
        return (
            "Calculator tool for mathematical computations.\n"
            "Supports: addition (+), subtraction (-), multiplication (*), "
            "division (/), modulo (%), exponentiation (**), and parentheses."
        )

    def get_parameters(self) -> Dict[str, str]:
        return {
            'query': 'Mathematical expression to evaluate (e.g., "2 + 2", "(10 * 5) / 2")'
        }

    def get_keywords(self) -> List[str]:
        return [
            'calculate', 'compute', 'math', 'add', 'subtract',
            'multiply', 'divide', 'sum', 'total', 'equation',
            '+', '-', '*', '/', '='
        ]


