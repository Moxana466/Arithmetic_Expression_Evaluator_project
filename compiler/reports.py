import json
import os

class ReportGenerator:
    @staticmethod
    def generate_txt(data):
        lines = []
        lines.append("=" * 60)
        lines.append("         COMPILERX COMPILATION REPORT")
        lines.append("=" * 60)
        lines.append(f"Input Expression:\n{data['expression']}")
        lines.append("-" * 60)
        
        # Performance
        p = data.get('performance', {})
        lines.append("Performance Meter:")
        lines.append(f"  Lexical Analysis: {p.get('lex_time', 0):.2f} ms")
        lines.append(f"  Syntax Analysis:  {p.get('parse_time', 0):.2f} ms")
        lines.append(f"  Semantic Check:   {p.get('semantic_time', 0):.2f} ms")
        lines.append(f"  Optimization:     {p.get('opt_time', 0):.2f} ms")
        lines.append(f"  Evaluation:       {p.get('eval_time', 0):.2f} ms")
        lines.append(f"  Total Time:       {p.get('total_time', 0):.2f} ms")
        lines.append("-" * 60)

        # Complexity
        c = data.get('complexity', {})
        lines.append("Expression Complexity:")
        lines.append(f"  AST Height: {c.get('height', 0)}")
        lines.append(f"  AST Depth: {c.get('depth', 0)}")
        lines.append(f"  Node Count: {c.get('node_count', 0)}")
        lines.append(f"  Operators:  {c.get('operator_count', 0)}")
        lines.append(f"  Operands:   {c.get('operand_count', 0)}")
        lines.append("-" * 60)

        # Tokens
        lines.append("1. Lexical Analysis (Tokens):")
        lines.append(f"{'Lexeme':<15} | {'Token Type':<15} | {'Line':<5} | {'Col':<5}")
        lines.append("-" * 48)
        for t in data.get('tokens', []):
            lines.append(f"{t['value']:<15} | {t['type']:<15} | {t['line']:<5} | {t['column']:<5}")
        lines.append("-" * 60)

        # Syntax / Postfix / Prefix
        lines.append("2. Syntax Analysis:")
        lines.append(f"  Postfix: {data.get('postfix', '')}")
        lines.append(f"  Prefix:  {data.get('prefix', '')}")
        lines.append("-" * 60)

        # Symbol Table
        lines.append("3. Symbol Table:")
        symbols = data.get('symbol_table', [])
        if symbols:
            lines.append(f"{'Variable':<15} | {'Value':<10} | {'Type':<10} | {'Scope':<10}")
            lines.append("-" * 51)
            for s in symbols:
                lines.append(f"{s['name']:<15} | {str(s['value']):<10} | {s['type']:<10} | {s['scope']:<10}")
        else:
            lines.append("  No variables declared.")
        lines.append("-" * 60)

        # Intermediate Code
        lines.append("4. Intermediate Code Generation:")
        lines.append("  Three Address Code (TAC):")
        for line in data.get('tac', []):
            lines.append(f"    {line}")
        lines.append("")
        
        lines.append("  Quadruples:")
        lines.append(f"  {'Op':<6} | {'Arg1':<10} | {'Arg2':<10} | {'Result':<10}")
        lines.append("  " + "-" * 42)
        for q in data.get('quadruples', []):
            lines.append(f"  {q['op']:<6} | {q['arg1']:<10} | {q['arg2']:<10} | {q['result']:<10}")
        lines.append("")

        lines.append("  Triples:")
        lines.append(f"  {'Index':<6} | {'Op':<6} | {'Arg1':<10} | {'Arg2':<10}")
        lines.append("  " + "-" * 38)
        for t in data.get('triples', []):
            lines.append(f"  ({t['index']})   | {t['op']:<6} | {t['arg1']:<10} | {t['arg2']:<10}")
        lines.append("-" * 60)

        # Optimizations
        lines.append("5. Optimizations Applied:")
        opts = data.get('optimizations', [])
        if opts:
            for o in opts:
                lines.append(f"  - [{o['rule']}] : '{o['original']}' -> '{o['optimized']}'")
        else:
            lines.append("  No optimizations performed (constant folding/algebraic simplifications not applicable).")
        lines.append("-" * 60)

        # Step-by-step evaluation
        lines.append("6. Step-by-Step Evaluation Trace:")
        for idx, step in enumerate(data.get('steps', [])):
            lines.append(f"  Step {idx+1}: {step['expression']}")
            lines.append(f"          ({step['description']})")
        lines.append("-" * 60)
        lines.append(f"Final Result: {data.get('result', 'N/A')}")
        lines.append("=" * 60)

        return "\n".join(lines)

    @staticmethod
    def generate_json(data):
        return json.dumps(data, indent=2)

    @staticmethod
    def generate_pdf(data, filepath):
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
        except ImportError:
            # Fallback if reportlab is not installed: write a beautiful txt report to the filepath
            txt_content = ReportGenerator.generate_txt(data)
            with open(filepath, 'w') as f:
                f.write(txt_content)
            return False

        doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontSize=22,
            textColor=colors.HexColor('#0f172a'),
            alignment=1, # Centered
            spaceAfter=20
        )
        h2_style = ParagraphStyle(
            'H2Style',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#1e293b'),
            spaceBefore=12,
            spaceAfter=6,
            borderColor=colors.HexColor('#e2e8f0'),
            borderWidth=1,
            borderPadding=4
        )
        body_style = ParagraphStyle(
            'BodyStyle',
            parent=styles['BodyText'],
            fontSize=10,
            textColor=colors.HexColor('#334155'),
            spaceAfter=8
        )
        code_style = ParagraphStyle(
            'CodeStyle',
            parent=styles['Code'],
            fontSize=9,
            textColor=colors.HexColor('#0f172a'),
            backColor=colors.HexColor('#f1f5f9'),
            borderPadding=6,
            spaceAfter=8
        )

        elements = []

        # Title
        elements.append(Paragraph("CompilerX Compilation Report", title_style))
        elements.append(Spacer(1, 10))

        # Expression
        elements.append(Paragraph("<b>Input Expression:</b>", h2_style))
        elements.append(Paragraph(data['expression'].replace('\n', '<br/>'), code_style))

        # Stats Table
        elements.append(Paragraph("<b>Performance & Complexity Metrics</b>", h2_style))
        p = data.get('performance', {})
        c = data.get('complexity', {})
        stats_data = [
            ["Phase", "Time (ms)", "Complexity Metric", "Value"],
            ["Lexical Analyzer", f"{p.get('lex_time', 0):.2f}", "AST Height", str(c.get('height', 0))],
            ["Parser", f"{p.get('parse_time', 0):.2f}", "AST Depth", str(c.get('depth', 0))],
            ["Semantic Analyzer", f"{p.get('semantic_time', 0):.2f}", "Node Count", str(c.get('node_count', 0))],
            ["Optimizer", f"{p.get('opt_time', 0):.2f}", "Operator Count", str(c.get('operator_count', 0))],
            ["Evaluator", f"{p.get('eval_time', 0):.2f}", "Operand Count", str(c.get('operand_count', 0))],
            ["Total Time", f"{p.get('total_time', 0):.2f}", "Final Result", str(data.get('result', 'N/A'))]
        ]
        t_stats = Table(stats_data, colWidths=[120, 100, 150, 100])
        t_stats.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f172a')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f8fafc'), colors.white]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
        ]))
        elements.append(t_stats)
        elements.append(Spacer(1, 12))

        # Token Table
        elements.append(Paragraph("<b>1. Lexical Analysis (Tokens)</b>", h2_style))
        tokens_headers = ["Lexeme", "Token Type", "Line", "Column"]
        tokens_rows = [[t['value'], t['type'], str(t['line']), str(t['column'])] for t in data.get('tokens', [])[:50]] # Limit to 50
        if len(data.get('tokens', [])) > 50:
            tokens_rows.append(["...", "TRUNCATED", "...", "..."])
        t_tokens = Table([tokens_headers] + tokens_rows, colWidths=[120, 150, 100, 100])
        t_tokens.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#334155')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor('#f8fafc'), colors.white]),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(t_tokens)
        elements.append(Spacer(1, 12))

        # Syntax Analysis
        elements.append(Paragraph("<b>2. Syntax Analysis</b>", h2_style))
        syntax_p = f"<b>Postfix notation:</b> {data.get('postfix', '')}<br/><b>Prefix notation:</b> {data.get('prefix', '')}"
        elements.append(Paragraph(syntax_p, body_style))
        elements.append(Spacer(1, 10))

        # Intermediate Code Table (Quadruples)
        elements.append(Paragraph("<b>3. Quadruples (Three Address Code)</b>", h2_style))
        quad_headers = ["Index", "Operator", "Arg 1", "Arg 2", "Result"]
        quad_rows = [[str(q.get('index', idx)), q['op'], q['arg1'], q['arg2'], q['result']] for idx, q in enumerate(data.get('quadruples', []))]
        t_quad = Table([quad_headers] + quad_rows, colWidths=[60, 100, 100, 100, 110])
        t_quad.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#475569')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(t_quad)
        elements.append(Spacer(1, 12))

        # Optimizations
        elements.append(Paragraph("<b>4. Optimizations</b>", h2_style))
        opts = data.get('optimizations', [])
        if opts:
            opt_lines = []
            for o in opts:
                opt_lines.append(f"• <b>[{o['rule']}]</b>: '{o['original']}' → '{o['optimized']}'")
            elements.append(Paragraph("<br/>".join(opt_lines), body_style))
        else:
            elements.append(Paragraph("No constant folding or algebraic simplifications applied.", body_style))
        elements.append(Spacer(1, 12))

        # Step-by-Step Evaluation
        elements.append(Paragraph("<b>5. Step-by-Step Evaluation Trace</b>", h2_style))
        trace_lines = []
        for idx, step in enumerate(data.get('steps', [])):
            trace_lines.append(f"<b>Step {idx+1}:</b> {step['expression']}  —  <i>({step['description']})</i>")
        elements.append(Paragraph("<br/>".join(trace_lines), body_style))

        # Build PDF
        doc.build(elements)
        return True
