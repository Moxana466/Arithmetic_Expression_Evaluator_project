from compiler.parser import NumberNode, VariableNode, BinOpNode, UnaryOpNode, AssignNode, StatementsNode

class QuadrupleObj:
    def __init__(self, op, arg1, arg2, result):
        self.op = op
        self.arg1 = str(arg1) if arg1 is not None else '-'
        self.arg2 = str(arg2) if arg2 is not None else '-'
        self.result = str(result)

    def to_dict(self):
        return {
            'op': self.op,
            'arg1': self.arg1,
            'arg2': self.arg2,
            'result': self.result
        }

    def __repr__(self):
        return f"({self.op}, {self.arg1}, {self.arg2}, {self.result})"

class TACGenerator:
    def __init__(self):
        self.temp_counter = 0
        self.quads = []

    def new_temp(self):
        temp_name = f"t{self.temp_counter}"
        self.temp_counter += 1
        return temp_name

    def generate(self, node):
        self.temp_counter = 0
        self.quads = []
        self.visit(node)
        return self.quads

    def visit(self, node):
        if node is None:
            return None

        if isinstance(node, NumberNode):
            return str(node.value)

        elif isinstance(node, VariableNode):
            return node.name

        elif isinstance(node, UnaryOpNode):
            expr_val = self.visit(node.expr)
            t = self.new_temp()
            # op: 'neg' or 'pos'
            op = 'neg' if node.op == '-' else 'pos'
            self.quads.append(QuadrupleObj(op, expr_val, None, t))
            return t

        elif isinstance(node, BinOpNode):
            left_val = self.visit(node.left)
            right_val = self.visit(node.right)
            t = self.new_temp()
            self.quads.append(QuadrupleObj(node.op, left_val, right_val, t))
            return t

        elif isinstance(node, AssignNode):
            expr_val = self.visit(node.expr)
            self.quads.append(QuadrupleObj('=', expr_val, None, node.name))
            return node.name

        elif isinstance(node, StatementsNode):
            for stmt in node.statements:
                self.visit(stmt)
            return None

        return None

    def get_tac_strings(self, quads):
        tac_lines = []
        for q in quads:
            if q.op == '=':
                tac_lines.append(f"{q.result} = {q.arg1}")
            elif q.op in ('neg', 'pos'):
                sym = '-' if q.op == 'neg' else '+'
                tac_lines.append(f"{q.result} = {sym}{q.arg1}")
            else:
                tac_lines.append(f"{q.result} = {q.arg1} {q.op} {q.arg2}")
        return tac_lines
