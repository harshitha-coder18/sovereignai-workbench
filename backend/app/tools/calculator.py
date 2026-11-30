import ast
import math
import operator


class CalculatorError(Exception):
    pass


class CalculatorTool:

    MAX_EXPRESSION_LENGTH = 200
    MAX_AST_NODES = 50
    MAX_NUMBER = 1e100

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    FUNCTIONS = {
        "sqrt": math.sqrt,
        "abs": abs,
        "round": round,
        "ceil": math.ceil,
        "floor": math.floor,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log,
        "log10": math.log10,
    }

    def calculate(self, expression: str):
        if not expression or not expression.strip():
            raise CalculatorError("Expression cannot be empty.")

        expression = expression.strip()

        if len(expression) > self.MAX_EXPRESSION_LENGTH:
            raise CalculatorError("Expression is too long.")

        try:
            tree = ast.parse(expression, mode="eval")

            if sum(1 for _ in ast.walk(tree)) > self.MAX_AST_NODES:
                raise CalculatorError(
                    "Expression is too complex."
                )

            result = self._evaluate(tree.body)

            if isinstance(result, bool) or not isinstance(
                result, (int, float)
            ):
                raise CalculatorError(
                    "Invalid calculation result."
                )

            if not math.isfinite(result):
                raise CalculatorError(
                    "Result is not finite."
                )

            if abs(result) > self.MAX_NUMBER:
                raise CalculatorError(
                    "Result exceeds the supported numeric limit."
                )

            return {
                "expression": expression,
                "result": result,
                "status": "success",
            }

        except CalculatorError:
            raise

        except (
            SyntaxError,
            ValueError,
            TypeError,
            ZeroDivisionError,
            OverflowError,
        ) as exc:
            raise CalculatorError(
                f"Cannot calculate expression: {exc}"
            ) from exc

    def _evaluate(self, node):

        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(
                node.value, (int, float)
            ):
                raise CalculatorError(
                    "Only numeric values are allowed."
                )

            if abs(node.value) > self.MAX_NUMBER:
                raise CalculatorError(
                    "Numeric value exceeds the supported limit."
                )

            return node.value

        if isinstance(node, ast.BinOp):
            operation = self.OPERATORS.get(type(node.op))

            if operation is None:
                raise CalculatorError(
                    "Unsupported mathematical operator."
                )

            left = self._evaluate(node.left)
            right = self._evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise CalculatorError("Exponent is too large.")

            if isinstance(node.op, ast.Mult):
                if abs(left) > self.MAX_NUMBER or abs(right) > self.MAX_NUMBER:
                    raise CalculatorError("Numeric value is too large.")

            result = operation(left, right)

            if isinstance(result, complex):
                raise CalculatorError(
                    "Complex results are not supported."
                )

            if isinstance(result, bool) or not isinstance(
                result, (int, float)
            ):
                raise CalculatorError("Invalid calculation result.")

            if not math.isfinite(result):
                raise CalculatorError(
                    "Result is not finite."
                )

            if abs(result) > self.MAX_NUMBER:
                raise CalculatorError(
                    "Result exceeds the supported numeric limit."
                )

            return result

        if isinstance(node, ast.UnaryOp):
            operation = self.OPERATORS.get(type(node.op))

            if operation is None:
                raise CalculatorError(
                    "Unsupported unary operator."
                )

            return operation(self._evaluate(node.operand))

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise CalculatorError(
                    "Unsupported function call."
                )

            function = self.FUNCTIONS.get(node.func.id)

            if function is None:
                raise CalculatorError(
                    "Function is not allowed."
                )

            if node.keywords:
                raise CalculatorError(
                    "Keyword arguments are not allowed."
                )

            arguments = [
                self._evaluate(argument)
                for argument in node.args
            ]

            result = function(*arguments)

            if isinstance(result, bool) or not isinstance(
                result, (int, float)
            ):
                raise CalculatorError("Invalid function result.")

            if not math.isfinite(result) or abs(result) > self.MAX_NUMBER:
                raise CalculatorError(
                    "Function result exceeds supported limits."
                )

            return result

        raise CalculatorError(
            "Expression contains unsupported syntax."
        )


calculator_tool = CalculatorTool()
