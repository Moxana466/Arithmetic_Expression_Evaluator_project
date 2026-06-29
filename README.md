# CompilerX - Interactive Arithmetic Expression Compiler & Visual Evaluator

**CompilerX** is a web-based educational IDE and mini-compiler designed for CSE students to explore, analyze, and visualize the inner workings of a compiler pipeline. It takes arithmetic expressions and variables-based equations, parses them, builds an Abstract Syntax Tree (AST), validates semantics, applies optimizations, generates intermediate code representation (Three-Address Code), and performs step-by-step mathematical evaluations.

---

## Key Features

1. **Interactive Multi-Line Editor:** VS Code style text workspace with line numbers, bracket highlighting, and validation suggestions.
2. **Dynamic Compiler Pipeline:** Displays a horizontal progress track showing the current compiler state (Lexical ➔ Syntax ➔ Semantic ➔ Optimizer ➔ Evaluator) with success/failure indications.
3. **AST Parse Tree Visualization:** Renders an interactive SVG-based representation of the AST. Nodes are colored by type (Constant, Operator, Variable), glow on hover, and display popup info details on click.
4. **Postfix & Prefix Conversions:** Formats the syntax tree into infix translations.
5. **Intermediate Code Generation:** Displays generated Three-Address Code, Quadruples Table, Triples Table, and Indirect Triples Table.
6. **Symbol Table:** Dynamically registers declared variables, data types, and values.
7. **Optimization Module:** Logs AST-level optimizations such as **Constant Folding** and **Algebraic Simplification** (e.g. `x * 1 ➔ x`, `y + 0 ➔ y`).
8. **Step-by-Step Evaluator:** Play, pause, or step through evaluation steps, watching mathematical reductions in real-time.
9. **Interactive Canvas Function Plotter:** If the expression contains the variable `x` (e.g. `y = 2*x + 5`), plots the curve on a 2D Cartesian plane coordinate grid with mouse cursor coordinates tracking.
10. **AI Tutor Explanation:** Provides a detailed text block explaining the evaluation order and operator precedence logic.
11. **Performance & Complexity Metrics:** Timer graphics detailing compilation speed and AST metrics (depth, height, nodes, operand counts).
12. **Gamification Badge System:** Tracks compilation counts in localStorage, unlocking level badges (`Beginner` ➔ `Intermediate` ➔ `Expert`) and progress achievements.
13. **Downloadable PDF/TXT/JSON Reports:** Export the complete compiler output table and statistics.

---

## Folder Structure

```text
CompilerX/
│
├── app.py                 # Flask backend API & routing
├── requirements.txt       # Dependencies
├── test_compiler.py       # Automated unit test suite
├── README.md              # Documentation
│
├── compiler/
│   ├── lexer.py           # Lexical tokenizer
│   ├── parser.py          # AST parser
│   ├── semantic.py        # Semantic checker
│   ├── optimizer.py       # AST simplifier
│   ├── evaluator.py       # Stepwise tree evaluator
│   ├── postfix.py         # Postfix/prefix translator
│   ├── tac.py             # Three-Address Code generator
│   ├── quadruples.py      # Quadruple representation formatter
│   ├── triples.py         # Triples & Indirect Triples formatter
│   └── reports.py         # TXT, JSON, PDF report compiler
│
├── database/
│   └── db.py              # SQLite database manager
│
├── static/
│   ├── css/
│   │   ├── style.css      # Core theme layouts
│   │   ├── compiler.css   # IDE panels & tables
│   │   └── animations.css # CSS keyframe animations
│   │
│   └── js/
│       ├── ui.js          # Theme toggles & shortcuts
│       ├── compiler.js    # Compile driver
│       ├── parser.js      # Editor bracket highlights
│       ├── tree.js        # SVG tree render
│       ├── graph.js       # Canvas graphing
│       └── history.js     # Session loader
│
└── templates/
    ├── base.html          # Base frame layout
    ├── index.html         # Landing page
    ├── compiler.html      # IDE panel
    ├── theory.html        # Viva prep theory guide
    ├── dashboard.html     # Stats & badges progress
    ├── history.html       # Saved expressions table
    └── about.html         # System details
```

---

## Setup & Running Guide

### 1. Requirements

Make sure you have **Python 3.8+** installed.

### 2. Installation

Install the required backend libraries (Flask, ReportLab):

```bash
pip install -r requirements.txt
```

### 3. Run Automated Tests

Before running the server, execute the unit test suite to verify the compiler logic:

```bash
python test_compiler.py
```

### 4. Run the Web App

Launch the Flask development server:

```bash
python app.py
```

Open your browser and navigate to:
```text
http://127.0.0.1:5000
```
