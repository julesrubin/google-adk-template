"""Unit tests for the calculator service — pure Python, no ADK."""

import pytest

from app.services.calculator_service import CalculatorClient, Operation


class TestCalculatorClientAdd:
    def should_return_sum_of_positive_numbers(self):
        assert CalculatorClient().add(5, 3) == 8

    def should_return_sum_of_negative_numbers(self):
        assert CalculatorClient().add(-5, -3) == -8

    def should_return_zero_when_adding_opposites(self):
        assert CalculatorClient().add(5, -5) == 0

    def should_handle_float_numbers(self):
        assert CalculatorClient().add(2.5, 3.7) == pytest.approx(6.2)


class TestCalculatorClientSubtract:
    def should_return_difference(self):
        assert CalculatorClient().subtract(10, 3) == 7

    def should_return_negative_when_second_larger(self):
        assert CalculatorClient().subtract(3, 10) == -7


class TestCalculatorClientMultiply:
    def should_return_product(self):
        assert CalculatorClient().multiply(5, 3) == 15

    def should_return_zero_when_multiplying_by_zero(self):
        assert CalculatorClient().multiply(5, 0) == 0


class TestCalculatorClientDivide:
    def should_return_quotient(self):
        assert CalculatorClient().divide(10, 2) == 5

    def should_raise_on_zero_divisor(self):
        with pytest.raises(ValueError, match="Division by zero is not allowed"):
            CalculatorClient().divide(10, 0)


class TestCalculatorClientCalculate:
    def should_perform_addition(self):
        result = CalculatorClient().calculate(Operation.ADD, 5, 3)
        assert result["operation"] == "add"
        assert result["result"] == 8

    def should_perform_subtraction(self):
        assert CalculatorClient().calculate(Operation.SUBTRACT, 10, 3)["result"] == 7

    def should_perform_multiplication(self):
        assert CalculatorClient().calculate(Operation.MULTIPLY, 5, 3)["result"] == 15

    def should_perform_division(self):
        assert CalculatorClient().calculate(Operation.DIVIDE, 10, 2)["result"] == 5

    def should_include_all_parameters_in_result(self):
        result = CalculatorClient().calculate(Operation.ADD, 7.5, 2.5)
        assert set(result.keys()) == {"operation", "a", "b", "result"}

    def should_wrap_division_by_zero_with_context(self):
        with pytest.raises(ValueError, match="Operation 'Operation.DIVIDE' failed"):
            CalculatorClient().calculate(Operation.DIVIDE, 10, 0)


class TestOperation:
    def should_have_expected_values(self):
        assert Operation.ADD.value == "add"
        assert Operation.SUBTRACT.value == "subtract"
        assert Operation.MULTIPLY.value == "multiply"
        assert Operation.DIVIDE.value == "divide"

    def should_allow_string_conversion(self):
        assert Operation("add") == Operation.ADD
