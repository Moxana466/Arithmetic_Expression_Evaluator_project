/* ui.js - Theme toggle, shortcuts, levels, badges */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Theme Management (Light / Dark Mode)
    initTheme();

    // 2. Compile Rank & Badges init
    updateUserLevelBadge();

    // 3. Global Keyboard Shortcuts
    initKeyboardShortcuts();
});

// Theme Management
function initTheme() {
    const themeToggle = document.getElementById('theme-toggle');
    const htmlNode = document.documentElement;

    // Load theme from localStorage
    const savedTheme = localStorage.getItem('compilerx_theme') || 'dark';
    if (savedTheme === 'light') {
        htmlNode.classList.remove('dark');
        htmlNode.classList.add('light');
    } else {
        htmlNode.classList.remove('light');
        htmlNode.classList.add('dark');
    }

    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            if (htmlNode.classList.contains('dark')) {
                htmlNode.classList.remove('dark');
                htmlNode.classList.add('light');
                localStorage.setItem('compilerx_theme', 'light');
            } else {
                htmlNode.classList.remove('light');
                htmlNode.classList.add('dark');
                localStorage.setItem('compilerx_theme', 'dark');
            }
        });
    }
}

// User Level Badge (Gamification)
function updateUserLevelBadge() {
    // We increment this count in compiler.js upon successful compile
    const compileCount = parseInt(localStorage.getItem('compilerx_compile_count') || '0');
    const badges = document.querySelectorAll('#level-badge');

    let rank = 'Beginner';
    let className = 'beginner';

    if (compileCount >= 30) {
        rank = 'Expert';
        className = 'expert';
    } else if (compileCount >= 10) {
        rank = 'Intermediate';
        className = 'intermediate';
    }

    badges.forEach(b => {
        b.textContent = rank;
        b.className = `level-badge ${className}`;
    });
}

// Global Keyboard Shortcuts
function initKeyboardShortcuts() {
    document.addEventListener('keydown', (e) => {
        // Ctrl + Enter: Compile
        if (e.ctrlKey && e.key === 'Enter') {
            e.preventDefault();
            const compileBtn = document.getElementById('compile-btn');
            if (compileBtn) compileBtn.click();
        }

        // Ctrl + S: Save/Download PDF (only on compiler page)
        if (e.ctrlKey && e.key === 's') {
            if (window.location.pathname.includes('/compiler')) {
                e.preventDefault();
                // Trigger download report of format pdf
                if (typeof window.downloadReport === 'function') {
                    window.downloadReport('pdf');
                }
            }
        }

        // Ctrl + R: Reset IDE
        if (e.ctrlKey && e.key === 'r' && !e.shiftKey) {
            const resetBtn = document.getElementById('reset-btn');
            if (resetBtn) {
                e.preventDefault();
                resetBtn.click();
            }
        }
    });
}

// Helper to flash console messages from UI
function logToConsole(message, type = 'system-msg') {
    const consoleBody = document.getElementById('compiler-console');
    if (!consoleBody) return;

    const time = new Date().toLocaleTimeString();
    const line = document.createElement('div');
    line.className = `console-line ${type}`;
    line.innerHTML = `<span style="color: rgba(255,255,255,0.2); margin-right: 8px;">[${time}]</span> ${message}`;
    consoleBody.appendChild(line);

    // Auto scroll to bottom
    consoleBody.scrollTop = consoleBody.scrollHeight;
}
