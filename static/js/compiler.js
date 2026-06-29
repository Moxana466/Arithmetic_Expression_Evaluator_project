/* compiler.js - Main IDE driving script */

let currentCompileData = null;
let evalSteps = [];
let currentStepIndex = 0;
let evalInterval = null;

document.addEventListener('DOMContentLoaded', () => {
    // 1. Textarea line numbers synchronization
    initEditorLineNumbers();

    // 2. Tabs Navigation Handler
    initTabsNav();

    // 3. Graph initialization
    initGraphPlotter('graph-canvas');

    // 4. Load states from localStorage (either load a specific history ID, or restore cached code)
    loadStateFromStorage();

    // 5. Button listeners
    document.getElementById('compile-btn').addEventListener('click', compileCode);
    document.getElementById('reset-btn').addEventListener('click', resetIDE);
    document.getElementById('clear-console-btn').addEventListener('click', clearConsole);
    
    // Evaluation Stepper Control Listeners
    document.getElementById('eval-prev').addEventListener('click', prevStep);
    document.getElementById('eval-next').addEventListener('click', nextStep);
    document.getElementById('eval-play').addEventListener('click', togglePlaySteps);
});

// Line numbers update helper
function initEditorLineNumbers() {
    const input = document.getElementById('expression-input');
    const numbers = document.getElementById('line-numbers');

    if (!input || !numbers) return;

    function updateLineNumbers() {
        const lines = input.value.split('\n');
        const count = lines.length;
        
        let html = '';
        for (let i = 1; i <= count; i++) {
            html += `<div>${i}</div>`;
        }
        numbers.innerHTML = html;
    }

    input.addEventListener('input', updateLineNumbers);
    input.addEventListener('scroll', () => {
        // Sync scroll between numbers and textarea
        numbers.scrollTop = input.scrollTop;
    });
    
    // Initial line numbers draw
    updateLineNumbers();
}

// Result tabs display helper
function initTabsNav() {
    const tabButtons = document.querySelectorAll('#results-tabs .tab-btn');
    const tabPanes = document.querySelectorAll('#results-tab-contents .tab-pane');

    tabButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-target');
            
            // Remove active states
            tabButtons.forEach(b => b.classList.remove('active'));
            tabPanes.forEach(p => p.classList.remove('active'));

            // Set active states
            btn.classList.add('active');
            const targetPane = document.getElementById(targetId);
            if (targetPane) targetPane.classList.add('active');

            // Force recalculating AST dimensions if AST Tree tab is active
            if (targetId === 'tab-parse' && currentCompileData) {
                setTimeout(() => {
                    drawAST(currentCompileData.ast);
                }, 50);
            }
        });
    });
}

// Load states from localStorage
function loadStateFromStorage() {
    const editor = document.getElementById('expression-input');
    
    // Check if we requested a load of a historical compilation ID
    const loadId = localStorage.getItem('compilerx_load_id');
    if (loadId) {
        localStorage.removeItem('compilerx_load_id'); // clear key
        logToConsole(`Loading saved expression history (ID: ${loadId})...`, 'info-msg');
        
        fetch(`/api/history/${loadId}`)
            .then(res => res.json())
            .then(data => {
                if (data.error) {
                    logToConsole(`Error: ${data.error}`, 'error-msg');
                    return;
                }
                editor.value = data.expression;
                // Sync line numbers
                editor.dispatchEvent(new Event('input'));
                // Feed compile result
                processCompileResponse(data);
                logToConsole("History item loaded successfully.", 'success-msg');
            })
            .catch(err => {
                logToConsole(`Failed to load history: ${err}`, 'error-msg');
            });
        return;
    }

    // Otherwise, check if we passed a code snippet from the Home page example buttons
    const homeExpr = localStorage.getItem('compilerx_expression');
    if (homeExpr) {
        localStorage.removeItem('compilerx_expression'); // clear
        editor.value = homeExpr;
        editor.dispatchEvent(new Event('input'));
        
        // Auto compile the example!
        compileCode();
    }
}

// Post compilation request
function compileCode() {
    const input = document.getElementById('expression-input').value.trim();
    if (!input) {
        logToConsole("Cannot compile: Editor is empty.", 'warning-msg');
        return;
    }

    logToConsole("Compilation started...", 'system-msg');
    
    // Reset pipeline nodes UI states
    resetPipelineNodes();

    fetch('/api/compile', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ expression: input })
    })
    .then(res => res.json())
    .then(data => {
        processCompileResponse(data);
    })
    .catch(err => {
        logToConsole(`API Error: ${err.message}`, 'error-msg');
    });
}

// Process compile payload response
function processCompileResponse(data) {
    currentCompileData = data;
    
    // Log performance times in console
    const p = data.performance || {};
    
    if (!data.success) {
        // If compilation failed during a specific phase
        const phase = data.phase || 'Compilation';
        logToConsole(`Compilation FAILED during ${phase} Analysis.`, 'error-msg');
        
        // Set pipeline node states
        updatePipelineUI(phase, 'failed');

        // Print errors to console
        if (data.errors && data.errors.length > 0) {
            data.errors.forEach(e => {
                logToConsole(`[${e.phase} Error] L:${e.line} C:${e.column}: ${e.message}`, 'error-msg');
                logToConsole(`Suggestion: ${e.suggestion}`, 'warning-msg');
            });
        }
        
        // Update Tokens table anyway if tokens are resolved
        if (data.tokens) {
            renderTokensTable(data.tokens);
        }
        
        return;
    }

    // Success! Update pipeline nodes to green
    updatePipelineUI('All', 'success');
    logToConsole("Tokenization Successful...", 'success-msg');
    logToConsole("Parsing Successful...", 'success-msg');
    logToConsole("Semantic Analysis Successful...", 'success-msg');
    logToConsole("Optimizations Complete.", 'success-msg');
    logToConsole(`Execution Finished in ${(p.total_time || 0).toFixed(2)}ms.`, 'success-msg');

    // Save Badge compile counts in localStorage
    let count = parseInt(localStorage.getItem('compilerx_compile_count') || '0');
    count += 1;
    localStorage.setItem('compilerx_compile_count', count.toString());
    
    // Unlock achievements depending on results
    checkAchievements(data);

    // Render results panels
    renderTokensTable(data.tokens);
    drawAST(data.ast);
    renderPostfixPrefix(data.postfix, data.prefix);
    renderIntermediateCode(data);
    renderOptimizations(data.optimizations);
    renderEvaluatorSteps(data.steps, data.ai_explanation);
    renderPerformanceMetrics(data.performance, data.complexity);

    // If graph available, toggle the graph tab
    const graphTab = document.getElementById('graph-tab-btn');
    if (data.has_graph) {
        graphTab.style.display = 'inline-block';
        plotGraph(data.graph_points, 'graph-canvas');
        localStorage.setItem('compilerx_badge_graph', 'true');
    } else {
        graphTab.style.display = 'none';
    }

    // Re-initialize gamification badge text
    if (typeof updateUserLevelBadge === 'function') {
        updateUserLevelBadge();
    }
}

// Achievements / Badges unlocking
function checkAchievements(data) {
    if (data.symbol_table && data.symbol_table.length > 0) {
        localStorage.setItem('compilerx_badge_vars', 'true');
    }
    if (data.optimizations && data.optimizations.length > 0) {
        localStorage.setItem('compilerx_badge_opt', 'true');
    }
}

// Reset IDE
function resetIDE() {
    document.getElementById('expression-input').value = '';
    document.getElementById('expression-input').dispatchEvent(new Event('input'));
    clearConsole();
    resetPipelineNodes();
    
    // Clear tabs data
    document.querySelector('#tokens-table tbody').innerHTML = `<tr><td colspan="5" class="table-no-data">No compilation executed yet.</td></tr>`;
    const svg = document.getElementById('ast-svg');
    if (svg) svg.innerHTML = '';
    document.getElementById('postfix-output').textContent = '-';
    document.getElementById('prefix-output').textContent = '-';
    document.getElementById('tac-output').textContent = '// Generated TAC will appear here';
    document.querySelector('#symbol-table tbody').innerHTML = `<tr><td colspan="4" class="table-no-data">No variables stored.</td></tr>`;
    document.querySelector('#quads-table tbody').innerHTML = `<tr><td colspan="5" class="table-no-data">No quadruples generated.</td></tr>`;
    document.querySelector('#triples-table tbody').innerHTML = `<tr><td colspan="4" class="table-no-data">No triples generated.</td></tr>`;
    document.getElementById('indirect-pointers').textContent = '// Pointers';
    document.querySelector('#indirect-triples-table tbody').innerHTML = `<tr><td colspan="4" class="table-no-data">No table compiled.</td></tr>`;
    document.querySelector('#optimizations-table tbody').innerHTML = `<tr><td colspan="3" class="table-no-data">No optimizations recorded.</td></tr>`;
    
    // Stop step player
    stopPlaySteps();
    document.getElementById('eval-prev').disabled = true;
    document.getElementById('eval-next').disabled = true;
    document.getElementById('eval-play').disabled = true;
    document.getElementById('eval-expr-display').innerHTML = `<div class="no-eval-msg">Compile an expression to start execution tracing.</div>`;
    document.getElementById('eval-description-display').innerHTML = '';
    document.getElementById('ai-explanation').textContent = "No active session. Please compile a valid math expression to get an explanation.";
    
    // Reset graphs
    graphPoints = [];
    document.getElementById('graph-tab-btn').style.display = 'none';
    const canvas = document.getElementById('graph-canvas');
    if (canvas) canvas.getContext('2d').clearRect(0, 0, canvas.width, canvas.height);

    // Reset stats
    document.getElementById('perf-time-total').textContent = '0 ms';
    document.getElementById('perf-fill-lex').style.width = '0%';
    document.getElementById('perf-fill-parse').style.width = '0%';
    document.getElementById('perf-fill-semantic').style.width = '0%';
    document.getElementById('perf-fill-opt').style.width = '0%';
    document.getElementById('perf-fill-eval').style.width = '0%';
    
    document.getElementById('perf-time-lex').textContent = '0 ms';
    document.getElementById('perf-time-parse').textContent = '0 ms';
    document.getElementById('perf-time-semantic').textContent = '0 ms';
    document.getElementById('perf-time-opt').textContent = '0 ms';
    document.getElementById('perf-time-eval').textContent = '0 ms';

    document.getElementById('comp-val-height').textContent = '-';
    document.getElementById('comp-val-depth').textContent = '-';
    document.getElementById('comp-val-nodes').textContent = '-';
    document.getElementById('comp-val-ops').textContent = '-';
    document.getElementById('comp-val-operands').textContent = '-';
    
    currentCompileData = null;
    logToConsole("IDE reset complete.", 'system-msg');
}

function clearConsole() {
    const consoleBody = document.getElementById('compiler-console');
    if (consoleBody) {
        consoleBody.innerHTML = `<div class="console-line system-msg">> Console cleared.</div>`;
    }
}

// Pipeline nodes UI states updates
function resetPipelineNodes() {
    const nodes = document.querySelectorAll('.pipeline-node');
    nodes.forEach(n => {
        n.classList.remove('success', 'failed');
    });
    const lines = document.querySelectorAll('.pipeline-line');
    lines.forEach(l => {
        l.classList.remove('success');
    });
}

function updatePipelineUI(targetPhase, status) {
    resetPipelineNodes();
    
    const phases = ['Lexical', 'Syntax', 'Semantic', 'Optimization', 'Evaluation'];
    let targetIndex = phases.indexOf(targetPhase);
    
    if (targetPhase === 'All') {
        targetIndex = phases.length;
    }

    // Fill previous nodes as green/success
    for (let i = 0; i < phases.length; i++) {
        const node = document.getElementById(`node-${getNodeSuffix(phases[i])}`);
        if (!node) continue;
        
        if (i < targetIndex) {
            node.classList.add('success');
            // update connector line
            if (i > 0) {
                const line = node.previousElementSibling;
                if (line) line.classList.add('success');
            }
        } else if (i === targetIndex) {
            node.classList.add(status);
            if (status === 'success' && i > 0) {
                const line = node.previousElementSibling;
                if (line) line.classList.add('success');
            }
        }
    }
    
    if (targetPhase === 'All') {
        // Light up connector lines fully
        document.querySelectorAll('.pipeline-line').forEach(l => l.classList.add('success'));
    }
}

function getNodeSuffix(phase) {
    if (phase === 'Lexical') return 'lex';
    if (phase === 'Syntax') return 'parse';
    if (phase === 'Semantic') return 'semantic';
    if (phase === 'Optimization') return 'opt';
    if (phase === 'Evaluation') return 'eval';
    return '';
}

// Render Lexer Tokens table
function renderTokensTable(tokens) {
    const tbody = document.querySelector('#tokens-table tbody');
    if (!tbody) return;

    if (!tokens || tokens.length === 0) {
        tbody.innerHTML = `<tr><td colspan="5" class="table-no-data">No tokens parsed.</td></tr>`;
        return;
    }

    let html = '';
    tokens.forEach(t => {
        html += `
            <tr>
                <td><code>${escapeHtml(t.value)}</code></td>
                <td><span class="level-badge" style="background-color: ${t.color}20; color: ${t.color}; border: 1px solid ${t.color}40;">${t.type}</span></td>
                <td>${t.line}</td>
                <td>${t.column}</td>
                <td><span class="token-color-block" style="background-color: ${t.color}; box-shadow: 0 0 5px ${t.color}80;"></span></td>
            </tr>
        `;
    });
    tbody.innerHTML = html;
}

// Render syntax Postfix & Prefix outputs
function renderPostfixPrefix(postfix, prefix) {
    document.getElementById('postfix-output').textContent = postfix || '-';
    document.getElementById('prefix-output').textContent = prefix || '-';
}

// Render Intermediate Codes
function renderIntermediateCode(data) {
    // 1. TAC text
    const tacBox = document.getElementById('tac-output');
    if (data.tac && data.tac.length > 0) {
        tacBox.textContent = data.tac.join('\n');
    } else {
        tacBox.textContent = '// No intermediate code generated.';
    }

    // 2. Symbol Table
    const symTbody = document.querySelector('#symbol-table tbody');
    if (data.symbol_table && data.symbol_table.length > 0) {
        let symHtml = '';
        data.symbol_table.forEach(s => {
            symHtml += `
                <tr>
                    <td><strong>${s.name}</strong></td>
                    <td><code>${s.value}</code></td>
                    <td><span style="font-size: 11px; opacity: 0.8; text-transform: uppercase;">${s.type}</span></td>
                    <td><span style="font-size: 11px; color: var(--accent-indigo);">${s.scope}</span></td>
                </tr>
            `;
        });
        symTbody.innerHTML = symHtml;
    } else {
        symTbody.innerHTML = `<tr><td colspan="4" class="table-no-data">No variables stored.</td></tr>`;
    }

    // 3. Quadruples
    const quadTbody = document.querySelector('#quads-table tbody');
    if (data.quadruples && data.quadruples.length > 0) {
        let qHtml = '';
        data.quadruples.forEach(q => {
            qHtml += `
                <tr>
                    <td><code>(${q.index})</code></td>
                    <td><strong style="color: var(--accent-rose);">${q.op}</strong></td>
                    <td><code>${q.arg1}</code></td>
                    <td><code>${q.arg2}</code></td>
                    <td><strong style="color: var(--accent-emerald);">${q.result}</strong></td>
                </tr>
            `;
        });
        quadTbody.innerHTML = qHtml;
    } else {
        quadTbody.innerHTML = `<tr><td colspan="5" class="table-no-data">No quadruples generated.</td></tr>`;
    }

    // 4. Triples
    const tripTbody = document.querySelector('#triples-table tbody');
    if (data.triples && data.triples.length > 0) {
        let tHtml = '';
        data.triples.forEach(t => {
            tHtml += `
                <tr>
                    <td><code>(${t.index})</code></td>
                    <td><strong style="color: var(--accent-rose);">${t.op}</strong></td>
                    <td><code>${t.arg1}</code></td>
                    <td><code>${t.arg2}</code></td>
                </tr>
            `;
        });
        tripTbody.innerHTML = tHtml;
    } else {
        tripTbody.innerHTML = `<tr><td colspan="4" class="table-no-data">No triples generated.</td></tr>`;
    }

    // 5. Indirect Triples
    const indirectPointers = document.getElementById('indirect-pointers');
    const indirectTbody = document.querySelector('#indirect-triples-table tbody');
    
    if (data.indirect_triples && data.indirect_triples.statement_pointers) {
        const it = data.indirect_triples;
        indirectPointers.textContent = it.statement_pointers.map((p, idx) => `${idx}: (${p})`).join('\n');
        
        let itHtml = '';
        it.triples_table.forEach(row => {
            itHtml += `
                <tr>
                    <td><code>(${row.index})</code></td>
                    <td><strong style="color: var(--accent-rose);">${row.op}</strong></td>
                    <td><code>${row.arg1}</code></td>
                    <td><code>${row.arg2}</code></td>
                </tr>
            `;
        });
        indirectTbody.innerHTML = itHtml;
    } else {
        indirectPointers.textContent = '// Pointers';
        indirectTbody.innerHTML = `<tr><td colspan="4" class="table-no-data">No table compiled.</td></tr>`;
    }
}

// Render optimizations applied
function renderOptimizations(opts) {
    const tbody = document.querySelector('#optimizations-table tbody');
    if (!tbody) return;

    if (!opts || opts.length === 0) {
        tbody.innerHTML = `<tr><td colspan="3" class="table-no-data">No optimizations recorded (constant folding/algebraic simplifications not applicable).</td></tr>`;
        return;
    }

    let html = '';
    opts.forEach(o => {
        html += `
            <tr>
                <td><code>${escapeHtml(o.original)}</code></td>
                <td><strong style="color: var(--accent-emerald);">${escapeHtml(o.optimized)}</strong></td>
                <td><span style="font-weight: 600; color: var(--accent-indigo);">${o.rule}</span></td>
            </tr>
        `;
    });
    tbody.innerHTML = html;
}

// Render evaluation trace and player
function renderEvaluatorSteps(steps, explanation) {
    evalSteps = steps || [];
    currentStepIndex = 0;
    stopPlaySteps();

    document.getElementById('ai-explanation').innerHTML = explanation || "No active session.";

    if (evalSteps.length === 0) {
        document.getElementById('eval-prev').disabled = true;
        document.getElementById('eval-next').disabled = true;
        document.getElementById('eval-play').disabled = true;
        document.getElementById('eval-expr-display').innerHTML = `<div class="no-eval-msg">Trace not loaded.</div>`;
        return;
    }

    document.getElementById('eval-prev').disabled = true;
    document.getElementById('eval-play').disabled = false;
    document.getElementById('eval-next').disabled = evalSteps.length <= 1;

    updateStepView();
}

function updateStepView() {
    if (currentStepIndex < 0 || currentStepIndex >= evalSteps.length) return;
    
    const step = evalSteps[currentStepIndex];
    const display = document.getElementById('eval-expr-display');
    const desc = document.getElementById('eval-description-display');
    
    // Animate view text
    display.innerHTML = `<span class="step-highlight" style="padding: 4px 12px; border-radius: 6px;">${escapeHtml(step.expression)}</span>`;
    desc.innerHTML = `<strong>[${step.label}]</strong> ${escapeHtml(step.description)}`;

    // Toggle button active states
    document.getElementById('eval-prev').disabled = currentStepIndex === 0;
    document.getElementById('eval-next').disabled = currentStepIndex === evalSteps.length - 1;
}

function nextStep() {
    if (currentStepIndex < evalSteps.length - 1) {
        currentStepIndex++;
        updateStepView();
    } else {
        stopPlaySteps();
    }
}

function prevStep() {
    if (currentStepIndex > 0) {
        currentStepIndex--;
        updateStepView();
    }
}

function togglePlaySteps() {
    const playBtn = document.getElementById('eval-play');
    if (evalInterval) {
        stopPlaySteps();
    } else {
        playBtn.textContent = 'Pause';
        playBtn.classList.remove('btn-primary');
        playBtn.classList.add('btn-secondary');
        
        // Loop stepper
        evalInterval = setInterval(() => {
            if (currentStepIndex < evalSteps.length - 1) {
                nextStep();
            } else {
                // Loop back to start
                currentStepIndex = 0;
                updateStepView();
            }
        }, 1500);
    }
}

function stopPlaySteps() {
    const playBtn = document.getElementById('eval-play');
    if (evalInterval) {
        clearInterval(evalInterval);
        evalInterval = null;
    }
    if (playBtn) {
        playBtn.textContent = 'Play';
        playBtn.classList.remove('btn-secondary');
        playBtn.classList.add('btn-primary');
    }
}

// Render compilation times and details
function renderPerformanceMetrics(perf, comp) {
    const p = perf || {};
    const c = comp || {};

    const phases = ['lex', 'parse', 'semantic', 'opt', 'eval'];
    const total = p.total_time || 0.1;

    phases.forEach(ph => {
        const timeVal = p[`${ph}_time`] || 0;
        document.getElementById(`perf-time-${ph}`).textContent = `${timeVal.toFixed(2)} ms`;
        
        // Render percentage of total time
        const percentage = Math.min((timeVal / total) * 100, 100);
        document.getElementById(`perf-fill-${ph}`).style.width = `${percentage}%`;
    });

    document.getElementById('perf-time-total').textContent = `${total.toFixed(2)} ms`;

    // Complexity
    document.getElementById('comp-val-height').textContent = c.height || '0';
    document.getElementById('comp-val-depth').textContent = c.depth || '0';
    document.getElementById('comp-val-nodes').textContent = c.node_count || '0';
    document.getElementById('comp-val-ops').textContent = c.operator_count || '0';
    document.getElementById('comp-val-operands').textContent = c.operand_count || '0';
}

// Download report API trigger
window.downloadReport = function(format) {
    if (!currentCompileData) {
        logToConsole("No compiled session to download. Run compile first.", 'warning-msg');
        return;
    }

    logToConsole(`Generating ${format.toUpperCase()} report...`, 'system-msg');

    fetch('/api/report/download', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ format: format, data: currentCompileData })
    })
    .then(response => {
        if (!response.ok) throw new Error('Report compilation failed.');
        return response.blob();
    })
    .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        
        const timestamp = Math.floor(Date.now() / 1000);
        a.download = `compilerx_report_${timestamp}.${format === 'pdf' ? 'pdf' : format}`;
        document.body.appendChild(a);
        a.click();
        a.remove();
        
        logToConsole(`${format.toUpperCase()} report downloaded successfully.`, 'success-msg');
    })
    .catch(err => {
        logToConsole(`Download error: ${err.message}`, 'error-msg');
    });
};

// HTML escape helper
function escapeHtml(text) {
    if (typeof text !== 'string') return text;
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}
