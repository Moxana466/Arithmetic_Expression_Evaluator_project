/* history.js - History page and sidebar actions */

function loadHistoryList(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;

    fetch('/api/history')
        .then(res => res.json())
        .then(data => {
            if (data.length === 0) {
                container.innerHTML = '<div class="no-data-msg">No compilation records found.</div>';
                return;
            }

            let html = '<div class="history-sidebar-list">';
            data.forEach(item => {
                html += `
                    <div class="history-sidebar-item" onclick="loadHistoryItem(${item.id})">
                        <span class="hist-expr"><code>${escapeHtml(item.expression.substring(0, 20))}</code></span>
                        <span class="hist-time">${new Date(item.timestamp).toLocaleDateString()}</span>
                    </div>
                `;
            });
            html += '</div>';
            container.innerHTML = html;
        });
}

function deleteHistoryItem(id) {
    // Optional endpoint for deleting a specific record
    logToConsole(`Deleting record ID: ${id}...`, 'warning-msg');
}
