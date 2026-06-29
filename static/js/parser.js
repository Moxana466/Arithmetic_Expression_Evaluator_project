/* parser.js - Editor syntax coloring and bracket matching helpers */

document.addEventListener('DOMContentLoaded', () => {
    initBracketHighlighting();
});

// Highlight brackets matching in Editor
function initBracketHighlighting() {
    const editor = document.getElementById('expression-input');
    if (!editor) return;

    editor.addEventListener('input', () => {
        // We can do real-time validation or brackets checks
        const text = editor.value;
        const stack = [];
        const unmatchedOpen = [];
        const unmatchedClose = [];
        
        for (let i = 0; i < text.length; i++) {
            const char = text[i];
            if (char === '(') {
                stack.push(i);
            } else if (char === ')') {
                if (stack.length > 0) {
                    stack.pop();
                } else {
                    unmatchedClose.push(i);
                }
            }
        }
        
        // Remaining elements in stack are unmatched opening brackets
        const unmatchedCount = stack.length + unmatchedClose.length;
        if (unmatchedCount > 0) {
            // Log warning to console if something is unbalanced
            // We only log if user has finished typing a statement (avoid spam)
            if (text.endsWith('\n') || text.endsWith(';')) {
                logToConsole("Warning: Unmatched parenthesis detected. Check brackets alignment.", "warning-msg");
            }
        }
    });
}
