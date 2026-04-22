import json
import base64
import os
from typing import Dict, Any
from prompt_boundary.graph.models import PromptGraph

class HTMLExporter:
    """
    Exports a PromptGraph to a high-fidelity Design System report.
    Implements Linear/Raycast/Obsidian aesthetics with glassmorphism.
    """

    TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>prompt-boundary | Design System Graph</title>
    <script type="text/javascript" src="https://cdnjs.cloudflare.com/ajax/libs/vis/4.21.0/vis.min.js"></script>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/vis/4.21.0/vis.min.css" rel="stylesheet" type="text/css" />
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    <style>
        :root {
            /* Colors */
            --bg: #0b101a;
            --panel: rgba(20, 26, 38, 0.7);
            --panel-solid: #141a26;
            --border: rgba(255, 255, 255, 0.08);
            --text: #e2e8f0;
            --muted: #94a3b8;
            --accent: #3b82f6;
            --accent2: #8b5cf6;
            
            /* Semantic */
            --ok: #2dd4bf;
            --warn: #fbbf24;
            --danger: #f87171;
            --dead: #475569;
            
            /* Layout */
            --header-h: 52px;
            --footer-h: 28px;
            --sidebar-w: 480px; /* 420-520px range */
            
            /* Radius */
            --r-md: 10px;
            --r-lg: 12px;
            --r-pill: 999px;
            
            --glass: saturate(180%) blur(12px);
        }

        * { box-sizing: border-box; }
        body {
            font-family: 'Inter', system-ui, sans-serif;
            margin: 0;
            padding: 0;
            background-color: var(--bg);
            color: var(--text);
            height: 100vh;
            display: grid;
            grid-template-areas: "top top" "main side" "bottom bottom";
            grid-template-rows: var(--header-h) 1fr var(--footer-h);
            grid-template-columns: 1fr var(--sidebar-w);
            overflow: hidden;
            transition: grid-template-columns 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        }

        body.sidebar-collapsed { grid-template-columns: 1fr 0px; }

        /* UI Hider for Export */
        body.exporting header, body.exporting aside, body.exporting footer, body.exporting .mobile-btn {
            display: none !important;
        }
        body.exporting { grid-template-rows: 1fr; grid-template-columns: 1fr; }

        /* Header */
        header {
            grid-area: top;
            background: rgba(11, 16, 26, 0.8);
            backdrop-filter: var(--glass);
            border-bottom: 1px solid var(--border);
            display: flex;
            align-items: center;
            padding: 0 20px;
            justify-content: space-between;
            z-index: 100;
        }

        .logo { font-weight: 700; font-size: 0.9rem; color: var(--text); display: flex; align-items: center; gap: 8px; }
        .logo span { color: var(--accent); }

        .search-pill {
            background: rgba(0,0,0,0.2);
            border: 1px solid var(--border);
            height: 32px;
            border-radius: var(--r-pill);
            display: flex;
            align-items: center;
            padding: 0 16px;
            color: var(--muted);
            font-size: 0.8rem;
            cursor: pointer;
            transition: all 0.2s;
            width: 260px;
        }
        .search-pill:hover { border-color: var(--accent); color: var(--text); }
        .cmd-hint { margin-left: auto; font-size: 0.7rem; color: var(--muted); background: var(--border); padding: 1px 4px; border-radius: 4px; }

        .chip-group { display: flex; gap: 8px; margin-left: 12px; }
        .chip {
            padding: 4px 12px;
            border-radius: var(--r-pill);
            font-size: 0.75rem;
            border: 1px solid var(--border);
            background: transparent;
            color: var(--muted);
            cursor: pointer;
            transition: all 0.2s;
        }
        .chip.active { background: var(--accent); color: white; border-color: var(--accent); }

        .action-group { display: flex; gap: 10px; }
        .btn {
            background: rgba(255,255,255,0.05);
            border: 1px solid var(--border);
            color: var(--text);
            padding: 6px 14px;
            border-radius: var(--r-md);
            font-size: 0.8rem;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
        }
        .btn:hover { background: rgba(255,255,255,0.1); transform: translateY(-1px); border-color: var(--accent); }
        .btn-primary { background: var(--accent); color: white; border: none; }
        .btn-primary:hover { background: #2563eb; }

        /* Canvas */
        main {
            grid-area: main;
            position: relative;
            background-color: var(--bg);
            background-image: radial-gradient(rgba(255,255,255,0.05) 1px, transparent 1px);
            background-size: 40px 40px;
            overflow: hidden;
        }
        main::after {
            content: ""; position: absolute; inset: 0;
            background: radial-gradient(circle at center, transparent 20%, rgba(0,0,0,0.4) 100%);
            pointer-events: none;
        }
        #mynetwork { width: 100%; height: 100%; outline: none; }

        /* Sidebar */
        aside {
            grid-area: side;
            background: var(--panel);
            backdrop-filter: var(--glass);
            border-left: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            z-index: 90;
        }

        .inspector-header { padding: 24px; border-bottom: 1px solid var(--border); }
        .h2 { font-size: 1.5rem; font-weight: 700; margin: 0 0 16px 0; letter-spacing: -0.02em; }
        
        .pills { display: flex; gap: 6px; flex-wrap: wrap; }
        .pill { font-size: 0.7rem; font-weight: 600; padding: 2px 10px; border-radius: var(--r-pill); display: flex; align-items: center; gap: 6px; }
        .pill-fw { background: rgba(59, 130, 246, 0.2); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.4); }
        .pill-status { background: rgba(255,255,255,0.08); border: 1px solid var(--border); color: var(--muted); }

        .tabs { display: flex; padding: 0 20px; background: rgba(0,0,0,0.15); border-bottom: 1px solid var(--border); }
        .tab {
            padding: 14px 16px; font-size: 0.8rem; font-weight: 600; color: var(--muted);
            cursor: pointer; border-bottom: 2px solid transparent; transition: all 0.2s;
        }
        .tab.active { color: var(--accent); border-color: var(--accent); }

        .tab-content { flex: 1; overflow-y: auto; padding: 24px; display: none; }
        .tab-content.active { display: block; }

        .mono { font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; background: rgba(0,0,0,0.4); padding: 16px; border-radius: var(--r-md); border: 1px solid var(--border); color: #cbd5e1; white-space: pre-wrap; word-break: break-all; }

        .edge-list { display: flex; flex-direction: column; gap: 10px; }
        .edge-card {
            background: rgba(255,255,255,0.03); border: 1px solid var(--border);
            padding: 14px; border-radius: var(--r-md); cursor: pointer; transition: all 0.2s;
        }
        .edge-card:hover { border-color: var(--accent); background: rgba(255,255,255,0.06); transform: translateX(4px); }
        .card-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
        .target-name { font-weight: 600; font-size: 0.9rem; }
        .bar-wrap { height: 4px; background: rgba(255,255,255,0.1); border-radius: 2px; overflow: hidden; }
        .bar-fill { height: 100%; background: var(--accent); }

        /* Command Palette */
        #palette-overlay {
            position: fixed; inset: 0; background: rgba(0,0,0,0.7); backdrop-filter: var(--glass);
            display: none; justify-content: center; padding-top: 15vh; z-index: 2000;
        }
        #palette {
            width: 600px; background: var(--panel-solid); border-radius: var(--r-lg);
            border: 1px solid var(--border); box-shadow: 0 30px 60px rgba(0,0,0,0.6), 0 0 0 1px var(--border);
            display: flex; flex-direction: column; overflow: hidden;
        }
        #palette input {
            background: transparent; border: none; padding: 24px; color: white; font-size: 1.1rem;
            outline: none; font-family: inherit; border-bottom: 1px solid var(--border);
        }
        .results { max-height: 400px; overflow-y: auto; }
        .res-item {
            padding: 14px 24px; display: flex; justify-content: space-between; align-items: center;
            cursor: pointer; border-bottom: 1px solid rgba(255,255,255,0.02);
        }
        .res-item.selected { background: var(--bg-accent-trans); border-left: 3px solid var(--accent); padding-left: 21px; }
        .res-item .meta { font-size: 0.7rem; color: var(--muted); }

        /* Footer */
        footer {
            grid-area: bottom; background: var(--panel-solid); border-top: 1px solid var(--border);
            display: flex; align-items: center; padding: 0 16px; font-size: 0.7rem; color: var(--muted); gap: 20px; z-index: 100;
        }
        .btn-toggle { background: transparent; border: 1px solid var(--border); color: var(--muted); padding: 2px 8px; border-radius: 4px; cursor: pointer; }
        .btn-toggle.active { background: var(--accent); color: white; border-color: var(--accent); }

        /* Legend */
        #legend {
            position: fixed; bottom: 40px; right: 20px; background: var(--panel-solid); border: 1px solid var(--border);
            padding: 20px; border-radius: var(--r-md); display: none; box-shadow: 0 10px 30px rgba(0,0,0,0.5); z-index: 1500;
        }
    </style>
</head>
<body>
    <header>
        <div class="logo"><span>•</span> PROMPT BOUNDARY</div>
        <div class="search-pill" onclick="openPalette()">
            <span>Search prompts or actions...</span>
            <div class="cmd-hint">⌘K</div>
        </div>
        <div class="chip-group">
            <button class="chip active">All</button>
            <button class="chip">LangChain</button>
            <button class="chip">LlamaIndex</button>
            <button class="chip">DSPy</button>
        </div>
        <div style="flex:1"></div>
        <div class="action-group">
            <button class="btn" onclick="resetView()">Reset</button>
            <button class="btn btn-primary" onclick="exportGraph()">Export PNG</button>
        </div>
    </header>

    <main>
        <div id="mynetwork"></div>
    </main>

    <aside id="inspector">
        <div id="inspector-placeholder" style="flex:1; display:flex; flex-direction:column; align-items:center; justify-content:center; opacity:0.3;">
            <p>Select a node to inspect</p>
        </div>
        <div id="inspector-content" style="display:none; flex:1; flex-direction:column; overflow:hidden;">
            <div class="inspector-header">
                <div id="insp-name" class="h2">Prompt Name</div>
                <div id="insp-tags" class="pills"></div>
                <div class="action-group" style="margin-top:20px;">
                    <button class="btn" onclick="copyVal('template')">Copy Template</button>
                    <button class="btn" onclick="jumpToFile()">Jump to File</button>
                </div>
            </div>
            <div class="tabs">
                <div class="tab active" onclick="setTab('overview')">Overview</div>
                <div class="tab" onclick="setTab('template')">Template</div>
                <div class="tab" onclick="setTab('edges')">Edges</div>
            </div>
            <div id="tab-overview" class="tab-content active">
                <div style="color:var(--muted); font-size:0.75rem; text-transform:uppercase; margin-bottom:12px; font-weight:700;">Metadata</div>
                <div style="display:flex; justify-content:space-between; margin-bottom:8px; font-size:0.85rem;">
                    <span>Location</span>
                    <span id="insp-loc" class="mono" style="padding:2px 6px; border:none;">file.py:42</span>
                </div>
                <!-- Path analysis buttons -->
                <div style="margin-top:30px; display:grid; grid-template-columns: 1fr 1fr; gap:10px;">
                    <button class="btn" style="width:100%" onclick="trace('downstream')">Trace Downstream</button>
                    <button class="btn" style="width:100%" onclick="trace('upstream')">Trace Upstream</button>
                </div>
            </div>
            <div id="tab-template" class="tab-content">
                <div id="insp-template" class="mono"></div>
            </div>
            <div id="tab-edges" class="tab-content">
                <div id="edges-in" class="edge-list"></div>
                <div style="height:30px"></div>
                <div id="edges-out" class="edge-list"></div>
            </div>
        </div>
        <div style="padding: 12px 24px; border-top: 1px solid var(--border); background:rgba(0,0,0,0.2); font-size:0.65rem; color:var(--muted);">
            <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
                <span>Visible Nodes</span>
                <span id="stat-nodes" style="color:var(--text)">0</span>
            </div>
            <div style="display:flex; justify-content:space-between;">
                <span>Total Edges</span>
                <span id="stat-edges" style="color:var(--text)">0</span>
            </div>
        </div>
    </aside>

    <footer>
        <div id="status-text">Stability Locked</div>
        <div style="width:1px; height:12px; background:var(--border);"></div>
        <div>Physics Mode: <button id="spaghetti-toggle" class="btn-toggle" onclick="toggleSpaghetti()">Organic</button></div>
        <div style="flex:1"></div>
        <div onclick="toggleLegend()" style="cursor:pointer;">Legend (?)</div>
    </footer>

    <div id="legend">
        <div style="font-weight:700; margin-bottom:10px;">Graph Codes</div>
        <div style="display:flex; flex-direction:column; gap:8px; font-size:0.75rem;">
            <div style="display:flex; align-items:center; gap:8px;"><div style="width:10px; height:10px; background:var(--danger); border-radius:2px;"></div> Load-Bearing</div>
            <div style="display:flex; align-items:center; gap:8px;"><div style="width:10px; height:10px; background:var(--warn); border-radius:2px;"></div> Branching</div>
            <div style="display:flex; align-items:center; gap:8px;"><div style="width:10px; height:10px; background:var(--ok); border-radius:2px;"></div> Normal</div>
            <div style="display:flex; align-items:center; gap:8px;"><div style="width:10px; height:10px; background:var(--dead); border-radius:2px;"></div> Dead Code</div>
        </div>
    </div>

    <div id="palette-overlay" onclick="closePalette()">
        <div id="palette" onclick="event.stopPropagation()">
            <input id="pal-input" type="text" placeholder="Jump to node or action..." oninput="filterPalette(this.value)">
            <div id="pal-results" class="results"></div>
        </div>
    </div>

    <script>
        const graphData = GRAPH_DATA_JSON;
        let network, nodesDS, edgesDS;
        let selectedId = null;
        let isSpaghetti = false;

        function init() {
            nodesDS = new vis.DataSet(graphData.nodes.map(n => {
                const color = n.is_load_bearing ? '#f87171' : (n.has_implicit_branch ? '#fbbf24' : (n.is_dead_code ? '#475569' : '#2dd4bf'));
                return {
                    id: n.id,
                    label: n.name.length > 20 ? n.name.slice(0, 18) + '...' : n.name,
                    title: n.name,
                    size: 20 + Math.sqrt(n.out_degree) * 10,
                    color: { background: color, border: 'transparent', highlight: { background: '#3b82f6', border: 'white' } },
                    font: { color: 'white', size: 12, face: 'Inter' },
                    data: n
                };
            }));

            edgesDS = new vis.DataSet(graphData.edges.map(e => ({
                id: Math.random().toString(36),
                from: e.source_id,
                to: e.target_id,
                arrows: 'to',
                width: 1 + e.confidence * 2,
                dashes: e.confidence < 0.4 ? [2, 10] : (e.confidence < 0.7 ? [10, 10] : false),
                color: { color: 'rgba(148, 163, 184, 0.2)', highlight: '#3b82f6' },
                data: e
            })));

            const options = {
                nodes: { shape: 'dot', shadow: { color: 'rgba(0,0,0,0.4)', size: 5, x: 2, y: 2 } },
                edges: { smooth: { type: 'continuous' } },
                interaction: { hover: true, tooltipDelay: 300, hideEdgesOnDrag: true },
                physics: {
                    solver: 'forceAtlas2Based',
                    forceAtlas2Based: { gravitationalConstant: -100, centralGravity: 0.015, springLength: 150, springConstant: 0.08 },
                    stabilization: { iterations: 150 }
                }
            };

            network = new vis.Network(document.getElementById('mynetwork'), { nodes: nodesDS, edges: edgesDS }, options);

            network.on("stabilizationIterationsDone", () => {
                if (!isSpaghetti) {
                    network.setOptions({ physics: false });
                    document.getElementById('status-text').innerText = "Stability Locked";
                }
            });

            network.on("click", (params) => {
                if (params.nodes.length) openInspector(params.nodes[0]);
                else resetSelection();
            });

            network.on("hoverNode", (params) => focusNeighbors(params.node));
            network.on("blurNode", resetVisibility);

            window.addEventListener('keydown', (e) => {
                if ((e.metaKey || e.ctrlKey) && e.key === 'k') { e.preventDefault(); openPalette(); }
                if (e.key === 'Escape') { closePalette(); resetSelection(); }
            });

            updateStats();
        }

        function openInspector(id) {
            selectedId = id;
            const node = nodesDS.get(id).data;
            document.getElementById('inspector-placeholder').style.display = 'none';
            document.getElementById('inspector-content').style.display = 'flex';
            
            document.getElementById('insp-name').innerText = node.name;
            document.getElementById('insp-loc').innerText = `${node.file}:${node.line}`;
            document.getElementById('insp-template').innerText = node.template_text;

            let badges = `<span class="pill pill-fw">${node.framework}</span>`;
            if (node.is_load_bearing) badges += `<span class="pill pill-status" style="border-color:var(--danger); color:var(--danger)">Load-Bearing</span>`;
            if (node.has_implicit_branch) badges += `<span class="pill pill-status" style="border-color:var(--warn); color:var(--warn)">Branching</span>`;
            if (node.is_dead_code) badges += `<span class="pill pill-status">Dead Code</span>`;
            document.getElementById('insp-tags').innerHTML = badges;

            // Edges lists
            renderEdgeLists(id);

            // Graph Focus
            focusNeighbors(id);
            network.focus(id, { animation: true, scale: 1.0 });
        }

        function renderEdgeLists(id) {
            const inE = graphData.edges.filter(e => e.target_id === id);
            const outE = graphData.edges.filter(e => e.source_id === id);
            
            const toCard = (e, tId) => `
                <div class="edge-card" onclick="openInspector('${tId}')">
                    <div class="card-row">
                        <span class="target-name">${getName(tId)}</span>
                        <span style="font-size:0.6rem; color:var(--muted)">${e.edge_type}</span>
                    </div>
                    <div class="bar-wrap"><div class="bar-fill" style="width:${e.confidence * 100}%"></div></div>
                </div>
            `;
            
            document.getElementById('edges-in').innerHTML = inE.map(e => toCard(e, e.source_id)).join('') || 'No incoming';
            document.getElementById('edges-out').innerHTML = outE.map(e => toCard(e, e.target_id)).join('') || 'No outgoing';
        }

        function getName(id) { return graphData.nodes.find(n => n.id === id).name; }

        function focusNeighbors(id) {
            const neighbors = network.getConnectedNodes(id);
            const related = [id, ...neighbors];
            
            nodesDS.update(nodesDS.getIds().map(nid => ({
                id: nid,
                opacity: related.includes(nid) ? 1.0 : 0.2
            })));
            
            edgesDS.update(edgesDS.getIds().map(eid => {
                const e = edgesDS.get(eid);
                return { id: eid, opacity: (e.from === id || e.to === id) ? 1.0 : 0.1 };
            }));
        }

        function resetVisibility() {
            if (selectedId) { focusNeighbors(selectedId); return; }
            nodesDS.update(nodesDS.getIds().map(id => ({ id: id, opacity: 1.0 })));
            edgesDS.update(edgesDS.getIds().map(id => ({ id: id, opacity: 1.0 })));
        }

        function resetSelection() {
            selectedId = null;
            document.getElementById('inspector-placeholder').style.display = 'flex';
            document.getElementById('inspector-content').style.display = 'none';
            resetVisibility();
            network.fit({ animation: true });
        }

        function toggleSpaghetti() {
            isSpaghetti = !isSpaghetti;
            const btn = document.getElementById('spaghetti-toggle');
            btn.classList.toggle('active');
            network.setOptions({ physics: isSpaghetti });
            document.getElementById('status-text').innerText = isSpaghetti ? "Physics Active" : "Stability Locked";
        }

        function setTab(t) {
            document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
            event.target.classList.add('active');
            document.getElementById('tab-' + t).classList.add('active');
        }

        // Palette
        let palIdx = 0, palResults = [];
        function openPalette() {
            document.getElementById('palette-overlay').style.display = 'flex';
            document.getElementById('pal-input').focus();
            filterPalette("");
        }
        function closePalette() { document.getElementById('palette-overlay').style.display = 'none'; }
        
        function filterPalette(q) {
            q = q.toLowerCase();
            const nodes = graphData.nodes.map(n => ({ id: n.id, label: n.name, meta: `${n.framework} | ${n.file}` }));
            const acts = [
                { id: 'fit', label: 'Fit to Screen', meta: 'Zoom out to see all nodes' },
                { id: 'export', label: 'Export Graph PNG', meta: 'High quality capture' }
            ];
            palResults = [...acts, ...nodes].filter(it => it.label.toLowerCase().includes(q)).slice(0, 10);
            palIdx = 0;
            renderPalette();
        }

        function renderPalette() {
            document.getElementById('pal-results').innerHTML = palResults.map((r, i) => `
                <div class="res-item ${i === palIdx ? 'selected' : ''}" onclick="palExec(${i})">
                    <span>${r.label}</span>
                    <span class="meta">${r.meta}</span>
                </div>
            `).join('');
        }

        function palExec(i) {
            const it = palResults[i];
            if (!it) return;
            if (it.id === 'fit') network.fit({ animation: true });
            else if (it.id === 'export') exportGraph();
            else openInspector(it.id);
            closePalette();
        }

        function exportGraph() {
            document.body.classList.add('exporting');
            setTimeout(() => {
                const canvas = document.querySelector('canvas');
                const link = document.createElement('a');
                link.download = `graph-${Date.now()}.png`;
                link.href = canvas.toDataURL('image/png');
                link.click();
                document.body.classList.remove('exporting');
            }, 100);
        }

        function updateStats() {
            document.getElementById('stat-nodes').innerText = nodesDS.getIds().length;
            document.getElementById('stat-edges').innerText = edgesDS.getIds().length;
        }

        function toggleLegend() {
            const l = document.getElementById('legend');
            l.style.display = l.style.display === 'block' ? 'none' : 'block';
        }

        function copyVal(type) {
            const n = nodesDS.get(selectedId).data;
            if (type === 'template') navigator.clipboard.writeText(n.template_text).then(() => alert('Copied!'));
        }

        function jumpToFile() {
            const n = nodesDS.get(selectedId).data;
            const path = `${n.file}:${n.line}`;
            navigator.clipboard.writeText(path).then(() => alert('Copied: ' + path + '\\n(Paste in VS Code CMD+P)'));
        }

        window.onload = init;
    </script>
</body>
</html>
"""

    @classmethod
    def export(cls, graph: PromptGraph, output_path: str):
        node_list = []
        out_degrees = {}
        for edge in graph.edges:
            out_degrees[edge.source_id] = out_degrees.get(edge.source_id, 0) + 1

        for node in graph.nodes.values():
            node_list.append({
                "id": node.id,
                "name": node.name,
                "file": node.file,
                "line": node.line,
                "framework": node.framework,
                "template_text": node.template_text,
                "is_dead_code": node.is_dead_code,
                "is_load_bearing": node.is_load_bearing,
                "has_implicit_branch": node.has_implicit_branch,
                "out_degree": out_degrees.get(node.id, 0),
                "variables": node.variables
            })

        data_json = json.dumps({
            "nodes": node_list,
            "edges": [
                {
                    "source_id": e.source_id,
                    "target_id": e.target_id,
                    "edge_type": e.edge_type,
                    "confidence": e.confidence
                } for e in graph.edges
            ]
        })

        html_content = cls.TEMPLATE.replace("GRAPH_DATA_JSON", data_json)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
