"""Calculator service — pure Python, no ADK imports."""

import logging
from enum import Enum

logger = logging.getLogger(__name__)


class Operation(str, Enum):
    """Supported mathematical operations."""

    ADD = "add"
    SUBTRACT = "subtract"
    MULTIPLY = "multiply"
    DIVIDE = "divide"


class CalculatorClient:
    """Business logic for arithmetic operations."""

    def add(self, a: float, b: float) -> float:
        return a + b

    def subtract(self, a: float, b: float) -> float:
        return a - b

    def multiply(self, a: float, b: float) -> float:
        return a * b

    def divide(self, a: float, b: float) -> float:
        if b == 0:
            raise ValueError("Division by zero is not allowed")
        return a / b

    def calculate(self, operation: Operation, a: float, b: float) -> dict:
        """Route an operation to the matching method and return a structured result."""
        logger.debug(f"Calculating: {operation.value}({a}, {b})")

        operations = {
            Operation.ADD: self.add,
            Operation.SUBTRACT: self.subtract,
            Operation.MULTIPLY: self.multiply,
            Operation.DIVIDE: self.divide,
        }

        try:
            result = operations[operation](a, b)
        except ValueError as e:
            raise ValueError(f"Operation '{operation.value}' failed: {e}") from e

        return {
            "operation": operation.value,
            "a": a,
            "b": b,
            "result": result,
        }


calculator_client = CalculatorClient()
