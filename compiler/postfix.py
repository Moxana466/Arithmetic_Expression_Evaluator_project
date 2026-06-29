from compiler.parser import NumberNode, VariableNode, BinOpNode, UnaryOpNode, AssignNode, StatementsNode

class PostfixPrefixConverter:
    def to_postfix(self, node):
        if node is None:
            return ""
        
        if isinstance(node, NumberNode):
            return str(node.value)
        elif isinstance(node, VariableNode):
            return node.name
        elif isinstance(node, UnaryOpNode):
            # Unary operations: add symbol like 'neg' or '-' after expression
            expr_str = self.to_postfix(node.expr)
            op = 'neg' if node.op == '-' else 'pos'
            return f"{expr_str} {op}"
        elif isinstance(node, BinOpNode):
            l = self.to_postfix(node.left)
            r = self.to_postfix(node.right)
            return f"{l} {r} {node.op}"
        elif isinstance(node, AssignNode):
            expr_str = self.to_postfix(node.expr)
            return f"{node.name} {expr_str} ="
        elif isinstance(node, StatementsNode):
            lines = [self.to_postfix(s) for s in node.statements]
            return "\n".join(lines)
        return ""

    def to_prefix(self, node):
        if node is None:
            return ""

        if isinstance(node, NumberNode):
            return str(node.value)
        elif isinstance(node, VariableNode):
            return node.name
        elif isinstance(node, UnaryOpNode):
            expr_str = self.to_prefix(node.expr)
            op = 'neg' if node.op == '-' else 'pos'
            return f"{op} {expr_str}"
        elif isinstance(node, BinOpNode):
            l = self.to_prefix(node.left)
            r = self.to_prefix(node.right)
            return f"{node.op} {l} {r}"
        elif isinstance(node, AssignNode):
            expr_str = self.to_prefix(node.expr)
            return f"= {node.name} {expr_str}"
        elif isinstance(node, StatementsNode):
            lines = [self.to_prefix(s) for s in node.statements]
            return "\n".join(lines)
        return ""
