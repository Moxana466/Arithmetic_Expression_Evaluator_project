class ASTNode:
    def to_dict(self):
        raise NotImplementedError()

class NumberNode(ASTNode):
    def __init__(self, value, token):
        self.value = value
        self.token = token

    def to_dict(self):
        return {
            'type': 'Number',
            'label': str(self.value),
            'details': f"Constant numeric value: {self.value}",
            'line': self.token.line,
            'column': self.token.column,
            'children': []
        }

    def __repr__(self):
        return f"Num({self.value})"

class VariableNode(ASTNode):
    def __init__(self, name, token):
        self.name = name
        self.token = token

    def to_dict(self):
        return {
            'type': 'Variable',
            'label': self.name,
            'details': f"Variable reference: '{self.name}'",
            'line': self.token.line,
            'column': self.token.column,
            'children': []
        }

    def __repr__(self):
        return f"Var({self.name})"

class BinOpNode(ASTNode):
    def __init__(self, left, op, right, token):
        self.left = left
        self.op = op
        self.right = right
        self.token = token

    def to_dict(self):
        op_names = {
            '+': 'Addition',
            '-': 'Subtraction',
            '*': 'Multiplication',
            '/': 'Division',
            '%': 'Modulo',
            '^': 'Exponentiation'
        }
        return {
            'type': 'BinOp',
            'label': self.op,
            'details': f"{op_names.get(self.op, 'Binary Operation')} ({self.op})",
            'line': self.token.line,
            'column': self.token.column,
            'children': [self.left.to_dict(), self.right.to_dict()]
        }

    def __repr__(self):
        return f"BinOp({self.left}, {self.op}, {self.right})"

class UnaryOpNode(ASTNode):
    def __init__(self, op, expr, token):
        self.op = op
        self.expr = expr
        self.token = token

    def to_dict(self):
        return {
            'type': 'UnaryOp',
            'label': self.op,
            'details': f"Unary operation ({self.op})",
            'line': self.token.line,
            'column': self.token.column,
            'children': [self.expr.to_dict()]
        }

    def __repr__(self):
        return f"UnaryOp({self.op}, {self.expr})"

class AssignNode(ASTNode):
    def __init__(self, name, expr, token):
        self.name = name
        self.expr = expr
        self.token = token

    def to_dict(self):
        return {
            'type': 'Assign',
            'label': '=',
            'details': f"Assignment: '{self.name} = ...'",
            'line': self.token.line,
            'column': self.token.column,
            'children': [
                {
                    'type': 'Variable',
                    'label': self.name,
                    'details': f"Target variable: '{self.name}'",
                    'line': self.token.line,
                    'column': self.token.column,
                    'children': []
                },
                self.expr.to_dict()
            ]
        }

    def __repr__(self):
        return f"Assign({self.name}, {self.expr})"

class StatementsNode(ASTNode):
    def __init__(self, statements):
        self.statements = statements

    def to_dict(self):
        return {
            'type': 'Program',
            'label': 'Block',
            'details': "Root node of execution",
            'children': [s.to_dict() for s in self.statements]
        }

    def __repr__(self):
        return f"Statements({self.statements})"

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errors = []

    @property
    def current_token(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected_type=None):
        tok = self.current_token
        if tok is None:
            return None
        if expected_type and tok.type != expected_type:
            # Generate a helpful error
            self.error(f"Expected token type '{expected_type}', found '{tok.type}'")
            return None
        self.pos += 1
        return tok

    def peek(self, offset=1):
        idx = self.pos + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return None

    def error(self, msg, token=None):
        tok = token or self.current_token or self.tokens[-1]
        
        # Check error patterns for suggestions
        suggestion = "Check syntax of the expression."
        if tok.type == 'OP_ADD' and self.peek(-1) and self.peek(-1).type == 'OP_ADD':
            suggestion = f"Did you mean '+' instead of '++'?"
        elif tok.type == 'OP_MUL' and self.peek(-1) and self.peek(-1).type == 'OP_MUL':
            suggestion = f"Did you mean '*' or '^' instead of '**'?"
        elif tok.type == 'EOF' and any(t.type == 'LPAREN' for t in self.tokens):
            suggestion = "Add a closing parenthesis ')'"
        elif tok.type == 'RPAREN' and not any(t.type == 'LPAREN' for t in self.tokens[:self.pos]):
            suggestion = "Remove the unmatched closing parenthesis ')' or add an opening '('"
        elif tok.type in ('OP_ADD', 'OP_SUB', 'OP_MUL', 'OP_DIV', 'OP_MOD', 'OP_POW') and self.peek(-1) and self.peek(-1).type in ('OP_ADD', 'OP_SUB', 'OP_MUL', 'OP_DIV', 'OP_MOD', 'OP_POW'):
            prev_tok = self.peek(-1)
            suggestion = f"Double operator '{prev_tok.value}{tok.value}' is invalid. Use a single operator."

        self.errors.append({
            'phase': 'Syntax',
            'message': msg,
            'line': tok.line,
            'column': tok.column,
            'length': len(tok.value) if tok.value else 1,
            'severity': 'error',
            'suggestion': suggestion
        })

    def parse(self):
        statements = []
        # Skip leading newlines
        while self.current_token and self.current_token.type == 'NEWLINE':
            self.consume()

        while self.current_token and self.current_token.type != 'EOF':
            stmt = self.statement()
            if stmt:
                statements.append(stmt)
            else:
                # Synchronize parser after error
                self.synchronize()
            
            # Expect newline or EOF
            if self.current_token and self.current_token.type == 'NEWLINE':
                while self.current_token and self.current_token.type == 'NEWLINE':
                    self.consume()
            elif self.current_token and self.current_token.type != 'EOF':
                self.error(f"Unexpected token '{self.current_token.value}' after statement")
                self.synchronize()

        if self.errors:
            return None, self.errors
        
        if len(statements) == 1:
            return statements[0], []
        return StatementsNode(statements), []

    def synchronize(self):
        # Discard tokens until we see a newline or EOF to recover from errors
        while self.current_token and self.current_token.type not in ('NEWLINE', 'EOF'):
            self.pos += 1
        if self.current_token and self.current_token.type == 'NEWLINE':
            self.consume()

    def statement(self):
        # Check for assignment: ID = expr
        if self.current_token and self.current_token.type == 'IDENTIFIER':
            next_tok = self.peek(1)
            if next_tok and next_tok.type == 'OP_ASSIGN':
                id_tok = self.consume()
                assign_tok = self.consume() # consume '='
                expr = self.expr()
                if expr is None:
                    self.error("Expected expression after '='")
                    return None
                return AssignNode(id_tok.value, expr, assign_tok)

        # Otherwise it's just an expression
        return self.expr()

    def expr(self):
        # expr ::= term (( '+' | '-' ) term)*
        left = self.term()
        if left is None:
            return None

        while self.current_token and self.current_token.type in ('OP_ADD', 'OP_SUB'):
            op_tok = self.consume()
            right = self.term()
            if right is None:
                self.error(f"Expected expression after operator '{op_tok.value}'")
                return None
            left = BinOpNode(left, op_tok.value, right, op_tok)
        return left

    def term(self):
        # term ::= factor (( '*' | '/' | '%' ) factor)*
        left = self.factor()
        if left is None:
            return None

        while self.current_token and self.current_token.type in ('OP_MUL', 'OP_DIV', 'OP_MOD'):
            op_tok = self.consume()
            right = self.factor()
            if right is None:
                self.error(f"Expected expression after operator '{op_tok.value}'")
                return None
            left = BinOpNode(left, op_tok.value, right, op_tok)
        return left

    def factor(self):
        # factor ::= power (( '^' ) power)*
        left = self.power()
        if left is None:
            return None

        while self.current_token and self.current_token.type == 'OP_POW':
            op_tok = self.consume()
            right = self.power()
            if right is None:
                self.error("Expected expression after exponentiation operator '^'")
                return None
            left = BinOpNode(left, op_tok.value, right, op_tok)
        return left

    def power(self):
        # power ::= ( '+' | '-' ) factor | primary
        if self.current_token and self.current_token.type in ('OP_ADD', 'OP_SUB'):
            op_tok = self.consume()
            fact = self.factor()
            if fact is None:
                self.error(f"Expected expression after unary operator '{op_tok.value}'")
                return None
            return UnaryOpNode(op_tok.value, fact, op_tok)

        return self.primary()

    def primary(self):
        # primary ::= NUMBER | ID | '(' expr ')'
        tok = self.current_token
        if tok is None:
            self.error("Unexpected end of input")
            return None

        if tok.type == 'NUMBER':
            self.consume()
            try:
                val = float(tok.value)
                if val.is_integer():
                    val = int(val)
            except ValueError:
                val = tok.value
            return NumberNode(val, tok)

        elif tok.type == 'IDENTIFIER':
            self.consume()
            return VariableNode(tok.value, tok)

        elif tok.type == 'LPAREN':
            self.consume()
            expr = self.expr()
            if expr is None:
                return None
            if self.current_token and self.current_token.type == 'RPAREN':
                self.consume()
                return expr
            else:
                self.error("Unmatched opening parenthesis '('", tok)
                return None
        
        else:
            self.error(f"Unexpected token '{tok.value}' in expression")
            return None
