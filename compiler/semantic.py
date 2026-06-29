from compiler.parser import NumberNode, VariableNode, BinOpNode, UnaryOpNode, AssignNode, StatementsNode

class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = {}
        self.errors = []

    def analyze(self, node):
        self.errors = []
        # Clear/initialize global symbol table representation
        symbols = {}
        self.visit(node, symbols)
        
        # Prepare symbol table representation for output
        table_output = []
        for name, info in symbols.items():
            table_output.append({
                'name': name,
                'value': info['value'],
                'type': info['type'],
                'scope': 'Global'
            })
        return table_output, self.errors

    def visit(self, node, symbols):
        if node is None:
            return None

        if isinstance(node, NumberNode):
            return 'number', node.value

        elif isinstance(node, VariableNode):
            if node.name not in symbols:
                self.errors.append({
                    'phase': 'Semantic',
                    'message': f"Variable '{node.name}' is referenced before assignment (uninitialized variable)",
                    'line': node.token.line,
                    'column': node.token.column,
                    'length': len(node.name),
                    'severity': 'error',
                    'suggestion': f"Initialize variable '{node.name}' first (e.g. '{node.name} = 0')"
                })
                return 'error', None
            return symbols[node.name]['type'], symbols[node.name]['value']

        elif isinstance(node, UnaryOpNode):
            t, val = self.visit(node.expr, symbols)
            if t == 'error' or val is None:
                return 'error', None
            
            if node.op == '-':
                return 'number', -val
            return 'number', val

        elif isinstance(node, BinOpNode):
            lt, lval = self.visit(node.left, symbols)
            rt, rval = self.visit(node.right, symbols)
            
            if lt == 'error' or rt == 'error':
                return 'error', None

            # Type checking (all numeric for our case, but good for structured analysis)
            if lt != 'number' or rt != 'number':
                # For basic compiler, everything is numeric
                pass
            
            # Static check for Division by Zero
            if node.op in ('/', '%') and rval is not None:
                # If right value is exactly 0
                if rval == 0:
                    self.errors.append({
                        'phase': 'Semantic',
                        'message': f"Division by zero detected during evaluation of operator '{node.op}'",
                        'line': node.token.line,
                        'column': node.token.column,
                        'length': len(node.op),
                        'severity': 'error',
                        'suggestion': "Change the divisor to a non-zero value."
                    })
                    return 'error', None

            if lval is None or rval is None:
                return 'number', None

            try:
                if node.op == '+':
                    res = lval + rval
                elif node.op == '-':
                    res = lval - rval
                elif node.op == '*':
                    res = lval * rval
                elif node.op == '/':
                    res = lval / rval
                elif node.op == '%':
                    res = lval % rval
                elif node.op == '^':
                    res = lval ** rval
                else:
                    res = None
                
                # Format to int if it's integer float
                if isinstance(res, float) and res.is_integer():
                    res = int(res)
                return 'number', res
            except Exception as e:
                self.errors.append({
                    'phase': 'Semantic',
                    'message': f"Runtime evaluation error: {str(e)}",
                    'line': node.token.line,
                    'column': node.token.column,
                    'length': len(node.op),
                    'severity': 'error',
                    'suggestion': "Verify arithmetic range and inputs."
                })
                return 'error', None

        elif isinstance(node, AssignNode):
            t, val = self.visit(node.expr, symbols)
            if t != 'error':
                # Save to symbol table
                symbols[node.name] = {
                    'value': val if val is not None else 'undefined',
                    'type': 'number'
                }
            else:
                # Still define to avoid cascading errors, but value is undefined
                symbols[node.name] = {
                    'value': 'undefined',
                    'type': 'error'
                }
            return 'void', None

        elif isinstance(node, StatementsNode):
            for stmt in node.statements:
                self.visit(stmt, symbols)
            return 'void', None

        return 'void', None
