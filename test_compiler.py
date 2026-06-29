import sys
import os

# Add root folder to path so we can import compiler modules
sys.path.append(os.path.dirname(__file__))

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic import SemanticAnalyzer
from compiler.optimizer import Optimizer
from compiler.evaluator import Evaluator
from compiler.tac import TACGenerator

def test_lexer():
    print("Testing Lexer...")
    expression = "(5 + 4) * 7.2 - x"
    lexer = Lexer(expression)
    tokens, errors = lexer.tokenize()
    
    assert len(errors) == 0, f"Expected no lexer errors, got: {errors}"
    
    token_types = [t.type for t in tokens]
    expected_types = [
        'LPAREN', 'NUMBER', 'OP_ADD', 'NUMBER', 'RPAREN',
        'OP_MUL', 'NUMBER', 'OP_SUB', 'IDENTIFIER', 'EOF'
    ]
    assert token_types == expected_types, f"Expected {expected_types}, got {token_types}"
    print("PASSED: Lexer.")

def test_parser():
    print("Testing Parser...")
    expression = "a = 2 + 3 * 4"
    lexer = Lexer(expression)
    tokens, _ = lexer.tokenize()
    
    parser = Parser(tokens)
    ast, errors = parser.parse()
    
    assert len(errors) == 0, f"Expected no parser errors, got: {errors}"
    assert ast is not None
    assert ast.to_dict()['type'] == 'Assign'
    print("PASSED: Parser.")

def test_semantic():
    print("Testing Semantic Analyzer...")
    # Uninitialized variable check
    lexer = Lexer("a + 5")
    tokens, _ = lexer.tokenize()
    parser = Parser(tokens)
    ast, _ = parser.parse()
    
    analyzer = SemanticAnalyzer()
    _, errors = analyzer.analyze(ast)
    assert len(errors) == 1, "Expected uninitialized variable error"
    assert "referenced before assignment" in errors[0]['message']

    # Division by zero check
    lexer = Lexer("10 / (5 - 5)")
    tokens, _ = lexer.tokenize()
    parser = Parser(tokens)
    ast, _ = parser.parse()
    
    analyzer = SemanticAnalyzer()
    _, errors = analyzer.analyze(ast)
    assert len(errors) == 1, "Expected division by zero error"
    assert "Division by zero detected" in errors[0]['message']
    print("PASSED: Semantic Analyzer.")

def test_optimizer():
    print("Testing Optimizer...")
    # Constant folding
    lexer = Lexer("2 + 3 * 4")
    tokens, _ = lexer.tokenize()
    parser = Parser(tokens)
    ast, _ = parser.parse()
    
    optimizer = Optimizer()
    opt_ast, logs = optimizer.optimize(ast)
    
    # 3*4 = 12, 2+12 = 14 -> should reduce to 14
    assert opt_ast.to_dict()['label'] == '14'
    assert len(logs) == 2 # 3*4 and 2+12

    # Algebraic simplification
    lexer = Lexer("x * 1 + 0")
    tokens, _ = lexer.tokenize()
    parser = Parser(tokens)
    ast, _ = parser.parse()
    
    opt_ast, logs = optimizer.optimize(ast)
    # x*1 -> x, x+0 -> x
    assert opt_ast.to_dict()['label'] == 'x'
    print("PASSED: Optimizer.")

def test_evaluator():
    print("Testing Evaluator...")
    expression = "a = 5\nb = a * 2\nb + 3"
    lexer = Lexer(expression)
    tokens, _ = lexer.tokenize()
    parser = Parser(tokens)
    ast, _ = parser.parse()
    
    evaluator = Evaluator()
    result, steps = evaluator.evaluate(ast)
    
    assert result == 13, f"Expected 13, got {result}"
    assert len(steps) > 0
    print("PASSED: Evaluator.")

def test_tac():
    print("Testing TAC Generator...")
    expression = "a = b + c * d"
    lexer = Lexer(expression)
    tokens, _ = lexer.tokenize()
    parser = Parser(tokens)
    ast, _ = parser.parse()
    
    tac_gen = TACGenerator()
    quads = tac_gen.generate(ast)
    
    assert len(quads) == 3
    # First: c * d
    assert quads[0].op == '*'
    assert quads[0].arg1 == 'c'
    assert quads[0].arg2 == 'd'
    
    # Second: b + t0
    assert quads[1].op == '+'
    assert quads[1].arg1 == 'b'
    assert quads[1].arg2 == 't0'
    
    # Third: a = t1
    assert quads[2].op == '='
    assert quads[2].arg1 == 't1'
    assert quads[2].result == 'a'
    print("PASSED: TAC Generator.")

if __name__ == "__main__":
    print("=== Running CompilerX Test Suite ===")
    test_lexer()
    test_parser()
    test_semantic()
    test_optimizer()
    test_evaluator()
    test_tac()
    print("=== All tests PASSED successfully! ===")
