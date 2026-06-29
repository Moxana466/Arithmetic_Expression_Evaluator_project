import os
import time
from flask import Flask, render_template, request, jsonify, send_file, make_response

# Import compiler modules
from compiler.lexer import Lexer
from compiler.parser import Parser, NumberNode, VariableNode, BinOpNode, UnaryOpNode, AssignNode, StatementsNode
from compiler.semantic import SemanticAnalyzer
from compiler.optimizer import Optimizer
from compiler.postfix import PostfixPrefixConverter
from compiler.tac import TACGenerator
from compiler.quadruples import format_quadruples
from compiler.triples import format_triples, format_indirect_triples
from compiler.evaluator import Evaluator
from compiler.reports import ReportGenerator

# Import database helper
from database.db import DatabaseHelper

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'database', 'history.db')
db = DatabaseHelper(DB_PATH)

# Ensure report output directories exist
os.makedirs(os.path.join(os.path.dirname(__file__), 'reports', 'pdf'), exist_ok=True)
os.makedirs(os.path.join(os.path.dirname(__file__), 'reports', 'json'), exist_ok=True)
os.makedirs(os.path.join(os.path.dirname(__file__), 'reports', 'txt'), exist_ok=True)


def get_ast_complexity(node):
    if node is None:
        return {'depth': 0, 'height': 0, 'node_count': 0, 'operator_count': 0, 'operand_count': 0}
    
    height = 0
    node_count = 0
    op_count = 0
    operand_count = 0
    
    def walk(n):
        nonlocal node_count, op_count, operand_count
        if n is None:
            return 0
        node_count += 1
        if isinstance(n, (NumberNode, VariableNode)):
            operand_count += 1
            return 1
        elif isinstance(n, UnaryOpNode):
            op_count += 1
            return 1 + walk(n.expr)
        elif isinstance(n, BinOpNode):
            op_count += 1
            return 1 + max(walk(n.left), walk(n.right))
        elif isinstance(n, AssignNode):
            op_count += 1
            return 1 + walk(n.expr)
        elif isinstance(n, StatementsNode):
            if not n.statements:
                return 0
            return max(walk(s) for s in n.statements)
        return 0

    h = walk(node)
    return {
        'depth': max(0, h - 1),
        'height': h,
        'node_count': node_count,
        'operator_count': op_count,
        'operand_count': operand_count
    }


def explain_compilation_node(node):
    if node is None:
        return []
    
    explanations = []
    
    if isinstance(node, StatementsNode):
        for idx, stmt in enumerate(node.statements):
            explanations.append(f"<b>Line {idx+1}:</b>")
            explanations.extend(explain_compilation_node(stmt))
        return explanations
        
    if isinstance(node, AssignNode):
        explanations.append(f"Evaluating assignment statement: target variable is <code>{node.name}</code>.")
        explanations.extend(explain_compilation_node(node.expr))
        explanations.append(f"Finally, we assign the resulting value of the RHS expression to <code>{node.name}</code>, updating the Symbol Table.")
        return explanations
        
    if isinstance(node, BinOpNode):
        # Child explanation first
        if not isinstance(node.left, (NumberNode, VariableNode)):
            explanations.extend(explain_compilation_node(node.left))
        if not isinstance(node.right, (NumberNode, VariableNode)):
            explanations.extend(explain_compilation_node(node.right))
            
        op_names = {
            '+': 'addition', '-': 'subtraction', '*': 'multiplication',
            '/': 'division', '%': 'modulo', '^': 'exponentiation'
        }
        op_name = op_names.get(node.op, 'operation')
        
        left_str = f"variable '{node.left.name}'" if isinstance(node.left, VariableNode) else f"constant '{node.left.value}'"
        right_str = f"variable '{node.right.name}'" if isinstance(node.right, VariableNode) else f"constant '{node.right.value}'"
        
        explanations.append(
            f"Evaluate the <b>{op_name}</b> (<code>{node.op}</code>) between {left_str} and {right_str}."
        )
        return explanations
        
    if isinstance(node, UnaryOpNode):
        if not isinstance(node.expr, (NumberNode, VariableNode)):
            explanations.extend(explain_compilation_node(node.expr))
        val_str = f"variable '{node.expr.name}'" if isinstance(node.expr, VariableNode) else f"constant '{node.expr.value}'"
        op_name = "negation" if node.op == '-' else "positive identity"
        explanations.append(f"Apply unary <b>{op_name}</b> (<code>{node.op}</code>) to {val_str}.")
        return explanations

    return explanations


def get_all_variables(node):
    vars_found = set()
    if node is None:
        return vars_found
    if isinstance(node, VariableNode):
        vars_found.add(node.name)
    elif isinstance(node, UnaryOpNode):
        vars_found.update(get_all_variables(node.expr))
    elif isinstance(node, BinOpNode):
        vars_found.update(get_all_variables(node.left))
        vars_found.update(get_all_variables(node.right))
    elif isinstance(node, AssignNode):
        vars_found.update(get_all_variables(node.expr))
    elif isinstance(node, StatementsNode):
        for s in node.statements:
            vars_found.update(get_all_variables(s))
    return vars_found


def generate_graph_data(node):
    # Check if 'x' is referenced in the AST
    vars_found = get_all_variables(node)
    if 'x' not in vars_found:
        return None

    # Evaluate for x in range -10 to 10 (with steps of 0.5)
    points = []
    evaluator = Evaluator()
    
    # We step by 0.5. To avoid floating point issues, step by integer division
    for x_idx in range(-20, 21):
        x_val = x_idx * 0.5
        evaluator.symbol_table = {'x': {'value': x_val, 'type': 'number'}}
        
        try:
            # Re-evaluate node
            res = None
            if isinstance(node, StatementsNode):
                for stmt in node.statements:
                    res = evaluator.evaluate_statement(stmt, "Graph")
            else:
                res = evaluator.evaluate_statement(node, "Graph")
                
            if res is not None and isinstance(res, (int, float)):
                # If there was an assignment, check if y is assigned, or just return the final expression result
                y_val = res
                if 'y' in evaluator.symbol_table:
                    y_val = evaluator.symbol_table['y']['value']
                
                # Check for nan/inf
                if isinstance(y_val, (int, float)) and not (y_val != y_val): # NaN check
                    points.append({'x': x_val, 'y': y_val})
        except Exception:
            # Skip points that cause division by zero or errors
            pass
            
    return points


@app.route('/')
@app.route('/home')
def index():
    return render_template('index.html')


@app.route('/compiler')
def compiler_page():
    return render_template('compiler.html')


@app.route('/theory')
def theory_page():
    return render_template('theory.html')


@app.route('/dashboard')
def dashboard_page():
    # Load stats from database
    stats = db.get_dashboard_stats()
    return render_template('dashboard.html', stats=stats)


@app.route('/history')
def history_page():
    history_items = db.get_history(limit=50)
    return render_template('history.html', history=history_items)


@app.route('/about')
def about_page():
    return render_template('about.html')


@app.route('/api/compile', methods=['POST'])
def api_compile():
    req_data = request.get_json() or {}
    expression = req_data.get('expression', '').strip()
    
    if not expression:
        return jsonify({'error': 'Expression cannot be empty'}), 400

    performance = {}
    errors = []

    # 1. Lexical Analysis
    t0 = time.perf_counter()
    lexer = Lexer(expression)
    tokens, lex_errors = lexer.tokenize()
    t1 = time.perf_counter()
    performance['lex_time'] = (t1 - t0) * 1000.0 # ms
    errors.extend(lex_errors)

    tokens_dict = [t.to_dict() for t in tokens]

    if lex_errors:
        return jsonify({
            'success': False,
            'phase': 'Lexical',
            'tokens': tokens_dict,
            'errors': errors,
            'performance': performance
        })

    # 2. Syntax Analysis
    t0 = time.perf_counter()
    parser = Parser(tokens)
    ast, parse_errors = parser.parse()
    t1 = time.perf_counter()
    performance['parse_time'] = (t1 - t0) * 1000.0
    errors.extend(parse_errors)

    if parse_errors or ast is None:
        return jsonify({
            'success': False,
            'phase': 'Syntax',
            'tokens': tokens_dict,
            'errors': errors,
            'performance': performance
        })

    # 3. Semantic Analysis
    t0 = time.perf_counter()
    semantic = SemanticAnalyzer()
    symbol_table, semantic_errors = semantic.analyze(ast)
    t1 = time.perf_counter()
    performance['semantic_time'] = (t1 - t0) * 1000.0
    errors.extend(semantic_errors)

    if semantic_errors:
        return jsonify({
            'success': False,
            'phase': 'Semantic',
            'tokens': tokens_dict,
            'errors': errors,
            'performance': performance
        })

    # 4. Optimization
    t0 = time.perf_counter()
    optimizer = Optimizer()
    optimized_ast, optimizations = optimizer.optimize(ast)
    t1 = time.perf_counter()
    performance['opt_time'] = (t1 - t0) * 1000.0

    # 5. Intermediate Code Generation
    tac_gen = TACGenerator()
    quads = tac_gen.generate(optimized_ast)
    tac_strings = tac_gen.get_tac_strings(quads)
    
    quads_formatted = format_quadruples(quads)
    triples_formatted = format_triples(quads)
    indirect_triples = format_indirect_triples(triples_formatted)

    # Postfix / Prefix Conversions
    converter = PostfixPrefixConverter()
    postfix = converter.to_postfix(optimized_ast)
    prefix = converter.to_prefix(optimized_ast)

    # 6. Evaluation
    t0 = time.perf_counter()
    evaluator = Evaluator()
    result, steps = evaluator.evaluate(optimized_ast)
    t1 = time.perf_counter()
    performance['eval_time'] = (t1 - t0) * 1000.0

    # Add total execution time
    performance['total_time'] = sum(performance.values())

    # AST representation for visualization
    ast_visualization = ast.to_dict()

    # Complexity analyzer
    complexity = get_ast_complexity(ast)

    # AI Tutor explanation
    ai_explanation_list = explain_compilation_node(ast)
    if not ai_explanation_list:
        ai_explanation = "The expression contains basic values and operations which require standard precedence evaluation."
    else:
        ai_explanation = "<br/>".join(ai_explanation_list)

    # Graph plotting data
    graph_points = generate_graph_data(ast)

    # Compile result data structure
    compile_result = {
        'success': True,
        'expression': expression,
        'result': result,
        'tokens': tokens_dict,
        'ast': ast_visualization,
        'postfix': postfix,
        'prefix': prefix,
        'tac': tac_strings,
        'quadruples': quads_formatted,
        'triples': triples_formatted,
        'indirect_triples': indirect_triples,
        'optimizations': optimizations,
        'symbol_table': symbol_table,
        'performance': performance,
        'complexity': complexity,
        'steps': steps,
        'ai_explanation': ai_explanation,
        'has_graph': graph_points is not None,
        'graph_points': graph_points
    }

    # Save to history database
    db.save_compilation(compile_result)

    return jsonify(compile_result)


@app.route('/api/history', methods=['GET'])
def api_get_history():
    return jsonify(db.get_history())


@app.route('/api/history/<int:item_id>', methods=['GET'])
def api_get_history_item(item_id):
    item = db.get_compilation_by_id(item_id)
    if item is None:
        return jsonify({'error': 'History item not found'}), 404
    return jsonify(item)


@app.route('/api/history/clear', methods=['POST'])
def api_clear_history():
    db.clear_history()
    return jsonify({'success': True})


@app.route('/api/report/download', methods=['POST'])
def api_download_report():
    req_data = request.get_json() or {}
    format_type = req_data.get('format', 'txt') # txt, json, pdf
    compile_data = req_data.get('data', None)

    if not compile_data:
        return jsonify({'error': 'No compilation data provided'}), 400

    filename = f"compilerx_report_{int(time.time())}"
    
    if format_type == 'txt':
        content = ReportGenerator.generate_txt(compile_data)
        response = make_response(content)
        response.headers["Content-Disposition"] = f"attachment; filename={filename}.txt"
        response.headers["Content-type"] = "text/plain"
        return response

    elif format_type == 'json':
        content = ReportGenerator.generate_json(compile_data)
        response = make_response(content)
        response.headers["Content-Disposition"] = f"attachment; filename={filename}.json"
        response.headers["Content-type"] = "application/json"
        return response

    elif format_type == 'pdf':
        pdf_path = os.path.join(os.path.dirname(__file__), 'reports', 'pdf', f"{filename}.pdf")
        success = ReportGenerator.generate_pdf(compile_data, pdf_path)
        if success and os.path.exists(pdf_path):
            return send_file(pdf_path, as_attachment=True, download_name=f"{filename}.pdf")
        else:
            # If reportlab fails or falls back, send the generated fallback txt report but named .pdf.txt
            fallback_txt = pdf_path + ".txt"
            if os.path.exists(fallback_txt):
                return send_file(fallback_txt, as_attachment=True, download_name=f"{filename}_fallback.txt")
            return jsonify({'error': 'Failed to generate PDF. Make sure reportlab is installed.'}), 500

    return jsonify({'error': 'Invalid format type'}), 400


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
