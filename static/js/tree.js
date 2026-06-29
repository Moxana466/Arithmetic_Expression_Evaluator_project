/* tree.js - SVG Parse Tree visualizer */

function drawAST(astData) {
    const svg = document.getElementById('ast-svg');
    if (!svg) return;
    svg.innerHTML = ''; // Clear SVG contents

    if (!astData || Object.keys(astData).length === 0) return;

    // Measure actual width of viewport
    const container = svg.parentNode;
    const svgWidth = container.getBoundingClientRect().width || 600;
    
    const nodes = [];
    const links = [];

    // Helper: recursively determine nodes position
    function traverse(node, depth, leftBoundary, rightBoundary) {
        if (!node) return null;

        const x = (leftBoundary + rightBoundary) / 2;
        const y = 50 + depth * 80;

        const nodeInfo = {
            label: node.label,
            type: node.type,
            details: node.details,
            line: node.line,
            column: node.column,
            x: x,
            y: y
        };
        nodes.push(nodeInfo);

        const children = node.children || [];
        if (children.length > 0) {
            const count = children.length;
            const segmentSize = (rightBoundary - leftBoundary) / count;

            children.forEach((child, idx) => {
                const childLeft = leftBoundary + idx * segmentSize;
                const childRight = childLeft + segmentSize;
                const childNode = traverse(child, depth + 1, childLeft, childRight);
                if (childNode) {
                    links.push({
                        x1: x,
                        y1: y,
                        x2: childNode.x,
                        y2: childNode.y
                    });
                }
            });
        }

        return nodeInfo;
    }

    // Run traversal
    traverse(astData, 0, 20, svgWidth - 20);

    // Adjust height dynamically based on tree depth
    const maxDepth = Math.max(...nodes.map(n => n.y), 320);
    svg.setAttribute('height', `${maxDepth + 60}px`);

    // 1. Render Link Lines
    links.forEach(l => {
        const line = document.createElementNS('http://www.w3.org/2000/svg', 'line');
        line.setAttribute('x1', l.x1);
        line.setAttribute('y1', l.y1);
        line.setAttribute('x2', l.x2);
        line.setAttribute('y2', l.y2);
        line.setAttribute('class', 'ast-svg-link');
        svg.appendChild(line);
    });

    // 2. Render Node circles and text labels
    nodes.forEach(n => {
        const group = document.createElementNS('http://www.w3.org/2000/svg', 'g');
        group.setAttribute('class', 'ast-svg-node');

        const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
        circle.setAttribute('cx', n.x);
        circle.setAttribute('cy', n.y);
        circle.setAttribute('r', '22');

        // Color theme mapping
        let fill = '#1e293b';
        let stroke = '#6366f1';
        if (n.type === 'Number') {
            fill = '#134e4a';
            stroke = '#4ec9b0';
        } else if (n.type === 'Variable') {
            fill = '#1e3a8a';
            stroke = '#9cdcfe';
        } else if (n.type === 'BinOp' || n.type === 'UnaryOp' || n.type === 'Assign') {
            fill = '#581c87';
            stroke = '#c586c0';
        } else if (n.type === 'Program') {
            fill = '#0f172a';
            stroke = '#f8fafc';
        }

        circle.setAttribute('fill', fill);
        circle.setAttribute('stroke', stroke);
        group.appendChild(circle);

        // Text label
        const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        text.setAttribute('x', n.x);
        text.setAttribute('y', n.y + 4);
        text.setAttribute('class', 'ast-svg-text');
        text.setAttribute('fill', '#ffffff');
        text.textContent = n.label;
        group.appendChild(text);

        // Mouse hover popup triggers
        group.addEventListener('mouseenter', (e) => {
            showNodePopup(n, e, container);
        });
        group.addEventListener('mouseleave', () => {
            hideNodePopup();
        });

        svg.appendChild(group);
    });
}

function showNodePopup(n, e, container) {
    const popup = document.getElementById('ast-node-popup');
    if (!popup) return;

    document.getElementById('popup-node-title').textContent = `Node: ${n.label}`;
    document.getElementById('popup-node-desc').textContent = n.details || `${n.type} Node`;
    
    if (n.line && n.column) {
        document.getElementById('popup-node-pos').textContent = `Line: ${n.line}, Column: ${n.column}`;
        document.getElementById('popup-node-pos').style.display = 'block';
    } else {
        document.getElementById('popup-node-pos').style.display = 'none';
    }

    // Position relative to the container element
    const rect = container.getBoundingClientRect();
    const popupX = e.clientX - rect.left + 15;
    const popupY = e.clientY - rect.top + container.scrollTop - 20;

    popup.style.left = `${popupX}px`;
    popup.style.top = `${popupY}px`;
    popup.style.display = 'block';
}

function hideNodePopup() {
    const popup = document.getElementById('ast-node-popup');
    if (popup) popup.style.display = 'none';
}
