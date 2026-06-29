import copy
from compiler.parser import NumberNode, VariableNode, BinOpNode, UnaryOpNode, AssignNode, StatementsNode
from compiler.optimizer import node_to_str

class Evaluator:
    def __init__(self):
        self.steps = []
        self.symbol_table = {}

    def copy_tree(self, node):
        """
        Deep copy an AST tree.
        """
        if node is None:
            return None
        if isinstance(node, NumberNode):
            return NumberNode(node.value, node.token)
        elif isinstance(node, VariableNode):
            return VariableNode(node.name, node.token)
        elif isinstance(node, UnaryOpNode):
            return UnaryOpNode(node.op, self.copy_tree(node.expr), node.token)
        elif isinstance(node, BinOpNode):
            return BinOpNode(self.copy_tree(node.left), node.op, self.copy_tree(node.right), node.token)
        elif isinstance(node, AssignNode):
            return AssignNode(node.name, self.copy_tree(node.expr), node.token)
        elif isinstance(node, StatementsNode):
            return StatementsNode([self.copy_tree(s) for s in node.statements])
        return None

    def replace_variables(self, node, symbols, logs):
        """
        Recursively replace VariableNode with its constant NumberNode from symbols.
        Returns true if any replacement was made.
        """
        if node is None:
            return False

        changed = False

        if isinstance(node, UnaryOpNode):
            if isinstance(node.expr, VariableNode) and node.expr.name in symbols:
                val = symbols[node.expr.name]['value']
                if val != 'undefined':
                    node.expr = NumberNode(val, node.expr.token)
                    logs.append(f"Substitute variable '{node.expr.token.value}' with its value {val}")
                    changed = True
            else:
                changed = self.replace_variables(node.expr, symbols, logs)

        elif isinstance(node, BinOpNode):
            # Left child
            if isinstance(node.left, VariableNode) and node.left.name in symbols:
                val = symbols[node.left.name]['value']
                if val != 'undefined':
                    node.left = NumberNode(val, node.left.token)
                    logs.append(f"Substitute variable '{node.left.token.value}' with its value {val}")
                    changed = True
            else:
                changed = changed or self.replace_variables(node.left, symbols, logs)

            # Right child
            if isinstance(node.right, VariableNode) and node.right.name in symbols:
                val = symbols[node.right.name]['value']
                if val != 'undefined':
                    node.right = NumberNode(val, node.right.token)
                    logs.append(f"Substitute variable '{node.right.token.value}' with its value {val}")
                    changed = True
            else:
                changed = changed or self.replace_variables(node.right, symbols, logs)

        elif isinstance(node, AssignNode):
            if isinstance(node.expr, VariableNode) and node.expr.name in symbols:
                val = symbols[node.expr.name]['value']
                if val != 'undefined':
                    node.expr = NumberNode(val, node.expr.token)
                    logs.append(f"Substitute variable '{node.expr.token.value}' with its value {val}")
                    changed = True
            else:
                changed = self.replace_variables(node.expr, symbols, logs)

        return changed

    def find_and_reduce(self, node):
        """
        Finds the first operation with constant leaf children and reduces it.
        Returns (reduced_node, success, description)
        """
        if node is None or isinstance(node, NumberNode) or isinstance(node, VariableNode):
            return node, False, ""

        if isinstance(node, UnaryOpNode):
            if isinstance(node.expr, NumberNode):
                # Reduce unary
                val = node.expr.value
                res = -val if node.op == '-' else val
                new_node = NumberNode(res, node.token)
                desc = f"Evaluate unary {node.op}{val} = {res}"
                return new_node, True, desc
            else:
                new_expr, success, desc = self.find_and_reduce(node.expr)
                if success:
                    node.expr = new_expr
                    return node, True, desc

        elif isinstance(node, BinOpNode):
            # If both children are numbers, reduce this node
            if isinstance(node.left, NumberNode) and isinstance(node.right, NumberNode):
                l = node.left.value
                r = node.right.value
                res = None
                if node.op == '+':
                    res = l + r
                elif node.op == '-':
                    res = l - r
                elif node.op == '*':
                    res = l * r
                elif node.op == '/':
                    if r == 0:
                        raise ZeroDivisionError("Division by zero")
                    res = l / r
                elif node.op == '%':
                    if r == 0:
                        raise ZeroDivisionError("Modulo by zero")
                    res = l % r
                elif node.op == '^':
                    res = l ** r

                if res is not None:
                    if isinstance(res, float) and res.is_integer():
                        res = int(res)
                    new_node = NumberNode(res, node.token)
                    desc = f"Evaluate operation {l} {node.op} {r} = {res}"
                    return new_node, True, desc

            # Otherwise, search left then right
            new_left, success, desc = self.find_and_reduce(node.left)
            if success:
                node.left = new_left
                return node, True, desc

            new_right, success, desc = self.find_and_reduce(node.right)
            if success:
                node.right = new_right
                return node, True, desc

        elif isinstance(node, AssignNode):
            if isinstance(node.expr, NumberNode):
                # Done, it's a number. No reduction on Assignment node itself, handled by step
                return node, False, ""
            else:
                new_expr, success, desc = self.find_and_reduce(node.expr)
                if success:
                    node.expr = new_expr
                    return node, True, desc

        return node, False, ""

    def evaluate(self, node):
        """
        Evaluate AST line by line, generating list of execution step details.
        Returns (final_result, steps)
        """
        self.steps = []
        self.symbol_table = {}
        
        if node is None:
            return None, []

        if isinstance(node, StatementsNode):
            final_val = None
            for idx, stmt in enumerate(node.statements):
                stmt_val = self.evaluate_statement(stmt, f"Line {idx + 1}")
                if stmt_val is not None:
                    final_val = stmt_val
            return final_val, self.steps
        else:
            final_val = self.evaluate_statement(node, "Expression")
            return final_val, self.steps

    def evaluate_statement(self, stmt, label):
        # We work on a copy of the statement
        stmt_copy = self.copy_tree(stmt)
        
        # Initial state representation
        orig_str = node_to_str(stmt_copy)
        self.steps.append({
            'label': label,
            'expression': orig_str,
            'description': f"Begin execution: {orig_str}"
        })

        # Step 1: Replace variables
        sub_logs = []
        if self.replace_variables(stmt_copy, self.symbol_table, sub_logs):
            for log in sub_logs:
                self.steps.append({
                    'label': label,
                    'expression': node_to_str(stmt_copy),
                    'description': log
                })

        # Step 2: Reduce expression stepwise
        # Loop until no more reductions are possible
        while True:
            try:
                # Special check for assignments.
                # E.g. a = NumberNode(5) is fully evaluated.
                if isinstance(stmt_copy, AssignNode) and isinstance(stmt_copy.expr, NumberNode):
                    var_name = stmt_copy.name
                    val = stmt_copy.expr.value
                    self.symbol_table[var_name] = {'value': val, 'type': 'number'}
                    self.steps.append({
                        'label': label,
                        'expression': f"{var_name} = {val}",
                        'description': f"Assign value {val} to variable '{var_name}'"
                    })
                    return val

                # If it's a NumberNode, it's fully evaluated
                if isinstance(stmt_copy, NumberNode):
                    return stmt_copy.value

                # Reduce
                stmt_copy, reduced, desc = self.find_and_reduce(stmt_copy)
                if not reduced:
                    # If not reduced and it is AssignNode, check if expression is variable
                    if isinstance(stmt_copy, AssignNode) and isinstance(stmt_copy.expr, VariableNode):
                        var_name = stmt_copy.name
                        src_name = stmt_copy.expr.name
                        if src_name in self.symbol_table:
                            val = self.symbol_table[src_name]['value']
                            stmt_copy.expr = NumberNode(val, stmt_copy.expr.token)
                            self.symbol_table[var_name] = {'value': val, 'type': 'number'}
                            self.steps.append({
                                'label': label,
                                'expression': f"{var_name} = {val}",
                                'description': f"Assign variable '{src_name}' value {val} to '{var_name}'"
                            })
                            return val
                        else:
                            self.steps.append({
                                'label': label,
                                'expression': node_to_str(stmt_copy),
                                'description': f"Error: variable '{src_name}' is not initialized"
                            })
                            return None
                    break

                self.steps.append({
                    'label': label,
                    'expression': node_to_str(stmt_copy),
                    'description': desc
                })

            except ZeroDivisionError:
                self.steps.append({
                    'label': label,
                    'expression': node_to_str(stmt_copy),
                    'description': "Error: Division by zero detected!"
                })
                return None
            except Exception as e:
                self.steps.append({
                    'label': label,
                    'expression': node_to_str(stmt_copy),
                    'description': f"Error: {str(e)}"
                })
                return None

        # Return final value
        if isinstance(stmt_copy, NumberNode):
            return stmt_copy.value
        return None
