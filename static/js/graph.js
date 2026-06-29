/* graph.js - Canvas-based math function plotter */

let graphPoints = [];

function initGraphPlotter(canvasId) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;

    canvas.addEventListener('mousemove', (e) => {
        if (!graphPoints || graphPoints.length === 0) return;
        renderGraph(canvas, graphPoints, e);
    });

    canvas.addEventListener('mouseleave', () => {
        if (!graphPoints || graphPoints.length === 0) return;
        renderGraph(canvas, graphPoints, null);
    });
}

function plotGraph(points, canvasId = 'graph-canvas') {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;

    graphPoints = points;
    renderGraph(canvas, points, null);
}

function renderGraph(canvas, points, mouseEvent = null) {
    const ctx = canvas.getContext('2d');
    const width = canvas.width;
    const height = canvas.height;

    // Clear
    ctx.clearRect(0, 0, width, height);

    // Padding around graph
    const pad = 40;
    const graphWidth = width - pad * 2;
    const graphHeight = height - pad * 2;

    // Find limits
    const xMin = -10;
    const xMax = 10;
    
    let yValues = points.map(p => p.y);
    let yMin = Math.min(...yValues, -10);
    let yMax = Math.max(...yValues, 10);
    
    // Add small buffer to y bounds to prevent plotting exactly on borders
    const yBuffer = (yMax - yMin) * 0.1 || 1.0;
    yMax += yBuffer;
    yMin -= yBuffer;

    // Map function coordinates to screen coordinates
    function mapX(x) {
        return pad + ((x - xMin) / (xMax - xMin)) * graphWidth;
    }
    
    function mapY(y) {
        return pad + (graphHeight - ((y - yMin) / (yMax - yMin)) * graphHeight);
    }

    // Map screen coordinates back to graph coordinates
    function unmapX(sx) {
        return xMin + ((sx - pad) / graphWidth) * (xMax - xMin);
    }

    // 1. Draw grid lines
    ctx.strokeStyle = '#1e293b';
    ctx.lineWidth = 1;
    ctx.font = '10px Outfit';
    ctx.fillStyle = '#64748b';
    ctx.textAlign = 'center';
    
    // Vertical grid lines
    for (let x = -10; x <= 10; x += 2) {
        const sx = mapX(x);
        ctx.beginPath();
        ctx.moveTo(sx, pad);
        ctx.lineTo(sx, height - pad);
        ctx.stroke();
        
        // X Labels
        ctx.fillText(x, sx, height - pad + 15);
    }

    // Horizontal grid lines
    ctx.textAlign = 'right';
    const yStep = (yMax - yMin) / 6;
    for (let i = 0; i <= 6; i++) {
        const yVal = yMin + yStep * i;
        const sy = mapY(yVal);
        ctx.beginPath();
        ctx.moveTo(pad, sy);
        ctx.lineTo(width - pad, sy);
        ctx.stroke();

        // Y Labels
        ctx.fillText(yVal.toFixed(1), pad - 8, sy + 3);
    }

    // 2. Draw Main Axes (Origin Lines)
    ctx.strokeStyle = '#475569';
    ctx.lineWidth = 2;

    // Draw Y Axis (x = 0)
    if (xMin <= 0 && xMax >= 0) {
        const sx = mapX(0);
        ctx.beginPath();
        ctx.moveTo(sx, pad);
        ctx.lineTo(sx, height - pad);
        ctx.stroke();
    }

    // Draw X Axis (y = 0)
    if (yMin <= 0 && yMax >= 0) {
        const sy = mapY(0);
        ctx.beginPath();
        ctx.moveTo(pad, sy);
        ctx.lineTo(width - pad, sy);
        ctx.stroke();
    }

    // 3. Plot Curve
    ctx.strokeStyle = '#6366f1'; // Indigo line
    ctx.lineWidth = 3;
    ctx.beginPath();

    let first = true;
    points.forEach(p => {
        const sx = mapX(p.x);
        const sy = mapY(p.y);
        
        // Skip rendering points outside of graph bounds
        if (sy >= pad && sy <= height - pad) {
            if (first) {
                ctx.moveTo(sx, sy);
                first = false;
            } else {
                ctx.lineTo(sx, sy);
            }
        } else {
            first = true; // disconnect curve if outside viewport boundaries (e.g. infinite limit)
        }
    });
    ctx.stroke();

    // 4. Hover effect coordinate calculation
    if (mouseEvent) {
        const rect = canvas.getBoundingClientRect();
        const sxMouse = mouseEvent.clientX - rect.left;
        const syMouse = mouseEvent.clientY - rect.top;

        // If inside actual graph region
        if (sxMouse >= pad && sxMouse <= width - pad) {
            // Find closest data point
            const xValMouse = unmapX(sxMouse);
            let closestPoint = points[0];
            let minDiff = Math.abs(points[0].x - xValMouse);

            points.forEach(p => {
                const diff = Math.abs(p.x - xValMouse);
                if (diff < minDiff) {
                    minDiff = diff;
                    closestPoint = p;
                }
            });

            if (closestPoint) {
                const sxPt = mapX(closestPoint.x);
                const syPt = mapY(closestPoint.y);

                // Draw vertical crosshair
                ctx.strokeStyle = 'rgba(99, 102, 241, 0.3)';
                ctx.lineWidth = 1.5;
                ctx.beginPath();
                ctx.moveTo(sxPt, pad);
                ctx.lineTo(sxPt, height - pad);
                ctx.stroke();

                // Draw horizontal crosshair
                ctx.beginPath();
                ctx.moveTo(pad, syPt);
                ctx.lineTo(width - pad, syPt);
                ctx.stroke();

                // Draw node circle indicator
                ctx.fillStyle = '#818cf8';
                ctx.beginPath();
                ctx.arc(sxPt, syPt, 7, 0, Math.PI * 2);
                ctx.fill();

                ctx.fillStyle = '#ffffff';
                ctx.beginPath();
                ctx.arc(sxPt, syPt, 4, 0, Math.PI * 2);
                ctx.fill();

                // Draw Hover Info Card
                ctx.fillStyle = '#0f172a';
                ctx.fillRect(sxPt + 10, syPt - 35, 120, 26);
                ctx.strokeStyle = '#6366f1';
                ctx.lineWidth = 1;
                ctx.strokeRect(sxPt + 10, syPt - 35, 120, 26);

                ctx.fillStyle = '#ffffff';
                ctx.font = '11px Outfit';
                ctx.textAlign = 'left';
                ctx.fillText(`(x: ${closestPoint.x.toFixed(1)}, y: ${closestPoint.y.toFixed(2)})`, sxPt + 15, syPt - 18);
            }
        }
    }
}
