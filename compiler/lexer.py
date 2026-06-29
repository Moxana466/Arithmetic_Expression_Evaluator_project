import re

class Token:
    def __init__(self, type_, value, line, column):
        self.type = type_
        self.value = value
        self.line = line
        self.column = column

    def to_dict(self):
        return {
            'type': self.type,
            'value': self.value,
            'line': self.line,
            'column': self.column,
            'color': self.get_color()
        }

    def get_color(self):
        # Color schemes matching compiler themes
        colors = {
            'NUMBER': '#4ec9b0',      # Teal
            'IDENTIFIER': '#9cdcfe',  # Light Blue
            'OP_ASSIGN': '#c586c0',    # Pink/Magenta
            'OP_ADD': '#d4d4d4',       # White/Gray
            'OP_SUB': '#d4d4d4',
            'OP_MUL': '#d4d4d4',
            'OP_DIV': '#d4d4d4',
            'OP_MOD': '#d4d4d4',
            'OP_POW': '#d4d4d4',
            'LPAREN': '#ffd700',      # Gold
            'RPAREN': '#ffd700',
            'NEWLINE': '#6a9955',     # Green (for line endings/delimiters)
            'INVALID': '#f44336'      # Red
        }
        return colors.get(self.type, '#d4d4d4')

    def __repr__(self):
        return f"Token({self.type}, {repr(self.value)}, L={self.line}, C={self.column})"

class Lexer:
    def __init__(self, text):
        self.text = text
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens = []
        self.errors = []

    def error(self, char, line, col):
        self.errors.append({
            'phase': 'Lexical',
            'message': f"Unexpected character '{char}'",
            'line': line,
            'column': col,
            'length': 1,
            'severity': 'error',
            'suggestion': f"Remove the invalid character '{char}'"
        })

    def tokenize(self):
        while self.pos < len(self.text):
            char = self.text[self.pos]

            if char == '\n':
                self.tokens.append(Token('NEWLINE', '\n', self.line, self.column))
                self.line += 1
                self.column = 1
                self.pos += 1
                continue
            elif char == ';':
                self.tokens.append(Token('NEWLINE', ';', self.line, self.column))
                self.column += 1
                self.pos += 1
                continue
            elif char.isspace():
                # We skip spaces but track column numbers
                self.column += 1
                self.pos += 1
                continue

            # Multi-character matches
            # Numbers (integers and decimals)
            if char.isdigit() or (char == '.' and self.pos + 1 < len(self.text) and self.text[self.pos + 1].isdigit()):
                num_str = ''
                start_col = self.column
                dot_count = 0
                
                while self.pos < len(self.text):
                    c = self.text[self.pos]
                    if c.isdigit():
                        num_str += c
                    elif c == '.':
                        dot_count += 1
                        if dot_count > 1:
                            # Multiple decimal points is a lexical/syntax error
                            num_str += c
                        else:
                            num_str += c
                    else:
                        break
                    self.pos += 1
                    self.column += 1
                
                if dot_count > 1:
                    # Treat it as an invalid token
                    self.tokens.append(Token('INVALID', num_str, self.line, start_col))
                    self.errors.append({
                        'phase': 'Lexical',
                        'message': f"Malformed decimal number '{num_str}'",
                        'line': self.line,
                        'column': start_col,
                        'length': len(num_str),
                        'severity': 'error',
                        'suggestion': f"Check the decimal points in '{num_str}'"
                    })
                else:
                    self.tokens.append(Token('NUMBER', num_str, self.line, start_col))
                continue

            # Identifiers (variables)
            if char.isalpha() or char == '_':
                id_str = ''
                start_col = self.column
                while self.pos < len(self.text) and (self.text[self.pos].isalnum() or self.text[self.pos] == '_'):
                    id_str += self.text[self.pos]
                    self.pos += 1
                    self.column += 1
                self.tokens.append(Token('IDENTIFIER', id_str, self.line, start_col))
                continue

            # Operators and Delimiters
            single_tokens = {
                '+': 'OP_ADD',
                '-': 'OP_SUB',
                '*': 'OP_MUL',
                '/': 'OP_DIV',
                '%': 'OP_MOD',
                '^': 'OP_POW',
                '=': 'OP_ASSIGN',
                '(': 'LPAREN',
                ')': 'RPAREN'
            }

            if char in single_tokens:
                self.tokens.append(Token(single_tokens[char], char, self.line, self.column))
                self.column += 1
                self.pos += 1
                continue

            # Invalid character
            self.tokens.append(Token('INVALID', char, self.line, self.column))
            self.error(char, self.line, self.column)
            self.column += 1
            self.pos += 1

        self.tokens.append(Token('EOF', '', self.line, self.column))
        return self.tokens, self.errors
