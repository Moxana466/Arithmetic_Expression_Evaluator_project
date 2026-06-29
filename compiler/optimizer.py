from compiler.parser import NumberNode, VariableNode, BinOpNode, UnaryOpNode, AssignNode, StatementsNode

def node_to_str(node):
    if node is None:
        return ""
    if isinstance(node, NumberNode):
        return str(node.value)
    elif isinstance(node, VariableNode):
        return node.name
    elif isinstance(node, UnaryOpNode):
        return f"{node.op}{node_to_str(node.expr)}"
    elif isinstance(node, BinOpNode):
        return f"({node_to_str(node.left)} {node.op} {node_to_str(node.right)})"
    elif isinstance(node, AssignNode):
        return f"{node.name} = {node_to_str(node.expr)}"
    elif isinstance(node, StatementsNode):
        return "; ".join(node_to_str(s) for s in node.statements)
    return ""

class Optimizer:
    def __init__(self):
        self.logs = []

    def log(self, node, new_node, rule):
        self.logs.append({
            'original': node_to_str(node),
            'optimized': node_to_str(new_node),
            'rule': rule
        })

    def optimize(self, node):
        self.logs = []
        optimized_node = self.visit(node)
        return optimized_node, self.logs

    def visit(self, node):
        if node is None:
            return None

        if isinstance(node, NumberNode) or isinstance(node, VariableNode):
            return node

        elif isinstance(node, UnaryOpNode):
            node.expr = self.visit(node.expr)
            # Constant folding for unary minus/plus
            if isinstance(node.expr, NumberNode):
                if node.op == '-':
                    folded = NumberNode(-node.expr.value, node.token)
                    self.log(node, folded, "Unary Constant Folding")
                    return folded
                elif node.op == '+':
                    folded = NumberNode(node.expr.value, node.token)
                    self.log(node, folded, "Unary Constant Folding")
                    return folded
            return node

        elif isinstance(node, BinOpNode):
            node.left = self.visit(node.left)
            node.right = self.visit(node.right)

            l = node.left
            r = node.right

            # 1. Constant Folding: both operands are numbers
            if isinstance(l, NumberNode) and isinstance(r, NumberNode):
                val = None
                try:
                    if node.op == '+':
                        val = l.value + r.value
                    elif node.op == '-':
                        val = l.value - r.value
                    elif node.op == '*':
                        val = l.value * r.value
                    elif node.op == '/':
                        if r.value != 0:
                            val = l.value / r.value
                    elif node.op == '%':
                        if r.value != 0:
                            val = l.value % r.value
                    elif node.op == '^':
                        # Limit exponential growth in optimization to prevent crashes
                        if abs(r.value) <= 100:
                            val = l.value ** r.value
                    
                    if val is not None:
                        if isinstance(val, float) and val.is_integer():
                            val = int(val)
                        folded = NumberNode(val, node.token)
                        self.log(node, folded, "Constant Folding")
                        return folded
                except Exception:
                    pass

            # 2. Algebraic Simplification
            # Addition: x + 0 -> x, 0 + x -> x
            if node.op == '+':
                if isinstance(r, NumberNode) and r.value == 0:
                    self.log(node, l, "Identity Addition (x + 0 = x)")
                    return l
                if isinstance(l, NumberNode) and l.value == 0:
                    self.log(node, r, "Identity Addition (0 + x = x)")
                    return r

            # Subtraction: x - 0 -> x, 0 - x -> -x
            elif node.op == '-':
                if isinstance(r, NumberNode) and r.value == 0:
                    self.log(node, l, "Identity Subtraction (x - 0 = x)")
                    return l
                if isinstance(l, NumberNode) and l.value == 0:
                    neg_node = UnaryOpNode('-', r, node.token)
                    self.log(node, neg_node, "Identity Subtraction (0 - x = -x)")
                    return neg_node

            # Multiplication: x * 1 -> x, 1 * x -> x, x * 0 -> 0, 0 * x -> 0
            elif node.op == '*':
                if isinstance(r, NumberNode):
                    if r.value == 1:
                        self.log(node, l, "Identity Multiplication (x * 1 = x)")
                        return l
                    if r.value == 0:
                        zero = NumberNode(0, r.token)
                        self.log(node, zero, "Multiplication by Zero (x * 0 = 0)")
                        return zero
                if isinstance(l, NumberNode):
                    if l.value == 1:
                        self.log(node, r, "Identity Multiplication (1 * x = x)")
                        return r
                    if l.value == 0:
                        zero = NumberNode(0, l.token)
                        self.log(node, zero, "Multiplication by Zero (0 * x = 0)")
                        return zero

            # Division: x / 1 -> x, 0 / x -> 0
            elif node.op == '/':
                if isinstance(r, NumberNode) and r.value == 1:
                    self.log(node, l, "Identity Division (x / 1 = x)")
                    return l
                if isinstance(l, NumberNode) and l.value == 0:
                    # Divisor should not be zero (handled by semantic check, but safeguard)
                    if not (isinstance(r, NumberNode) and r.value == 0):
                        zero = NumberNode(0, l.token)
                        self.log(node, zero, "Zero Numerator Division (0 / x = 0)")
                        return zero

            # Exponentiation: x ^ 1 -> x, x ^ 0 -> 1
            elif node.op == '^':
                if isinstance(r, NumberNode):
                    if r.value == 1:
                        self.log(node, l, "Identity Exponentiation (x ^ 1 = x)")
                        return l
                    if r.value == 0:
                        one = NumberNode(1, r.token)
                        self.log(node, one, "Exponentiation to Zero (x ^ 0 = 1)")
                        return one

            return node

        elif isinstance(node, AssignNode):
            node.expr = self.visit(node.expr)
            return node

        elif isinstance(node, StatementsNode):
            node.statements = [self.visit(s) for s in node.statements]
            return node

        return node
