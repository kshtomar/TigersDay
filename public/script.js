/**
 * The Tiger's Day – Anglo-Mysore Wars
 * 100% Client-Side WebAssembly Game Engine & P2P Multiplayer UX Controller
 * 
 * Direct Point-and-Click Engine Interface (Zero Server Dependencies / Zero Modals)
 */

// ==========================================================================
// 1. CONSTANTS & GAME MAP GEOMETRY
// ==========================================================================
const SVG_NS = 'http://www.w3.org/2000/svg';
const WAR_CUT_MS = 3000;
const WARS = [
  ['First War', '1767–1769'],
  ['Second War', '1780–1784'],
  ['Third War', '1790–1792'],
  ['Fourth War', '1798–1799']
];

var NODES = {
  Bombay:        { x: 66, y:  88,  owner:'british', armyType:'active',  key:true,  coast:true },
  Hyderabad:     { x:500, y:  95,  owner:'british', armyType:'active',  key:true,  coast:false },
  Madras:        { x:601, y: 297,  owner:'british', armyType:'active',  key:true,  coast:true },
  Seringapatam:  { x:288, y: 416,  owner:'mysore',  armyType:'fort',    key:true,  coast:false },
  Coimbatore:    { x:378, y: 546,  owner:'mysore',  armyType:'fort',    key:true,  coast:false },
  Satara:        { x:220, y: 122,  owner:'empty',   armyType:'empty',   key:false, coast:false },
  Poona:         { x:320, y:  75,   owner:'empty',   armyType:'empty',   key:false, coast:false },
  Raichur:       { x:356, y: 191,  owner:'empty',   armyType:'empty',   key:false, coast:false },
  Masulipatam:   { x:694, y: 155,  owner:'empty',   armyType:'empty',   key:false, coast:true },
  Goa:           { x:102, y: 211,  owner:'empty',   armyType:'empty',   key:false, coast:true },
  Darwar:        { x:215, y: 210,  owner:'mysore',  armyType:'fort',    key:false, coast:false },
  Anantapur:     { x:464, y: 215,  owner:'empty',   armyType:'empty',   key:false, coast:false },
  Chitaldoorg:   { x:282, y: 291,  owner:'mysore',  armyType:'fort',    key:false, coast:false },
  Mangalore:     { x:164, y: 333,  owner:'mysore',  armyType:'fort',    key:false, coast:true },
  Bangalore:     { x:380, y: 342,  owner:'mysore',  armyType:'fort',    key:false, coast:false },
  Vellore:       { x:489, y: 331,  owner:'empty',   armyType:'empty',   key:false, coast:false },
  'Mahé':        { x:244, y: 518,  owner:'mysore',  armyType:'fort',    key:false, coast:true },
  Pondicherry:   { x:625, y: 432,  owner:'empty',   armyType:'empty',   key:false, coast:true },
  Erode:         { x:458, y: 448,  owner:'mysore',  armyType:'fort',    key:false, coast:false },
  Trichy:        { x:542, y: 545,  owner:'empty',   armyType:'empty',   key:false, coast:false },
  Alwaye:        { x:344, y: 667,  owner:'mysore',  armyType:'empty',   key:false, coast:false },
  Dindigul:      { x:468, y: 622,  owner:'empty',   armyType:'fort',    key:false, coast:false },
  Ramnad:        { x:476, y: 735,  owner:'empty',   armyType:'empty',   key:false, coast:true },
  Travancore:    { x:373, y: 805,  owner:'british', armyType:'active',  key:false, coast:true },
  Ceylon:        { x:602, y: 753,  owner:'empty',   armyType:'empty',   key:false, coast:true  },
};

// Roads join a node at a face center (N/E/S/W), as on the physical board,
// then follow Bezier control points traced from it
const FACES = { N: [0, -1], E: [1, 0], S: [0, 1], W: [-1, 0] };
const EDGES = [
  ['Bombay', 'Satara', 'E', 'W', [105, 88, 137, 89, 149, 106, 159, 120, 193, 122]],
  ['Bombay', 'Goa', 'E', 'E', [115, 88, 137, 118, 140, 145, 141, 157, 139, 169, 136, 179, 133, 188, 126, 211]],
  ['Hyderabad', 'Raichur', 'W', 'N', [454, 95, 427, 102, 405, 115, 383, 129, 356, 153]],
  ['Hyderabad', 'Masulipatam', 'E', 'W', [545, 95, 595, 98, 603, 126, 608, 141, 629, 145, 641, 148, 654, 152, 670, 155]],
  ['Hyderabad', 'Anantapur', 'S', 'E', [500, 133, 500, 150, 496, 168, 495, 176, 493, 184, 491, 191, 489, 197, 484, 215]],
  ['Madras', 'Masulipatam', 'N', 'W', [601, 252, 601, 221, 614, 200, 629, 175, 655, 155]],
  ['Madras', 'Anantapur', 'N', 'E', [601, 250, 566, 233, 543, 226, 521, 220, 499, 215]],
  ['Madras', 'Vellore', 'W', 'E', [567, 297, 546, 300, 540, 315, 534, 329, 512, 331]],
  ['Madras', 'Pondicherry', 'W', 'W', [566, 297, 559, 324, 556, 336, 554, 348, 551, 362, 554, 374, 559, 402, 583, 432]],
  ['Seringapatam', 'Mangalore', 'W', 'E', [242, 416, 227, 400, 222, 374, 217, 352, 199, 333]],
  ['Seringapatam', 'Bangalore', 'E', 'W', [329, 416, 338, 399, 340, 379, 342, 365, 353, 342]],
  ['Seringapatam', 'Mahé', 'S', 'E', [288, 452, 287, 468, 282, 484, 278, 497, 271, 518]],
  ['Seringapatam', 'Erode', 'E', 'W', [331, 416, 364, 417, 380, 435, 393, 450, 428, 448]],
  ['Coimbatore', 'Mahé', 'W', 'E', [340, 546, 318, 549, 306, 532, 298, 521, 268, 518]],
  ['Coimbatore', 'Erode', 'N', 'S', [378, 478, 458, 508]],
  ['Coimbatore', 'Alwaye', 'S', 'N', [378, 583, 377, 603, 360, 612, 345, 619, 344, 643]],
  ['Coimbatore', 'Dindigul', 'E', 'W', [440, 546, 411, 622]],
  ['Satara', 'Raichur', 'E', 'W', [252, 122, 285, 130, 288, 157, 290, 181, 325, 191]],
  ['Satara', 'Darwar', 'S', 'E', [220, 143, 221, 152, 228, 160, 235, 168, 244, 165, 251, 174, 267, 194, 244, 210]],
  ['Poona', 'Satara', 'W', 'E', [294, 75, 274, 80, 270, 98, 267, 113, 245, 122]],
  ['Poona', 'Hyderabad', 'E', 'W', [352, 75, 388, 71, 404, 84, 423, 99, 458, 95]],
  ['Poona', 'Bombay', 'N', 'E', [320, 53, 299, 49, 291, 47, 281, 45, 271, 44, 262, 43, 242, 41, 222, 44, 204, 48, 181, 52, 174, 76, 151, 81, 129, 85, 108, 88]],
  ['Raichur', 'Anantapur', 'E', 'W', [381, 191, 400, 192, 409, 204, 418, 215, 440, 215]],
  ['Raichur', 'Chitaldoorg', 'S', 'E', [356, 237, 335, 291]],
  ['Goa', 'Darwar', 'E', 'W', [143, 211, 174, 210]],
  ['Goa', 'Mangalore', 'E', 'E', [137, 211, 152, 243, 160, 262, 163, 271, 166, 281, 169, 291, 169, 296, 171, 301, 171, 306, 171, 310, 176, 333]],
  ['Darwar', 'Chitaldoorg', 'E', 'N', [260, 210, 282, 251]],
  ['Anantapur', 'Vellore', 'S', 'N', [464, 242, 464, 263, 477, 273, 488, 282, 489, 307]],
  ['Chitaldoorg', 'Mangalore', 'W', 'E', [255, 291, 229, 295, 224, 313, 219, 330, 189, 333]],
  ['Chitaldoorg', 'Bangalore', 'E', 'N', [308, 291, 326, 293, 340, 299, 354, 304, 380, 313]],
  ['Bangalore', 'Vellore', 'E', 'W', [423, 342, 446, 331]],
  ['Vellore', 'Erode', 'S', 'N', [489, 357, 487, 381, 473, 390, 460, 398, 458, 423]],
  ['Pondicherry', 'Erode', 'W', 'E', [561, 432, 521, 448]],
  ['Pondicherry', 'Trichy', 'W', 'N', [568, 432, 542, 495]],
  ['Erode', 'Trichy', 'S', 'W', [458, 498, 488, 545]],
  ['Trichy', 'Dindigul', 'S', 'E', [542, 590, 513, 622]],
  ['Trichy', 'Ceylon', 'E', 'N', [570, 545, 579, 581, 583, 594, 587, 609, 592, 626, 594, 642, 597, 675, 602, 708]],
  ['Alwaye', 'Travancore', 'S', 'N', [344, 698, 343, 724, 360, 736, 374, 746, 373, 778]],
  ['Alwaye', 'Ramnad', 'E', 'W', [368, 667, 378, 672, 387, 683, 395, 693, 392, 704, 402, 714, 417, 729, 444, 735]],
  ['Dindigul', 'Ramnad', 'S', 'W', [468, 645, 467, 654, 462, 666, 457, 679, 444, 677, 437, 688, 421, 710, 440, 735]],
  ['Ramnad', 'Ceylon', 'E', 'W', [526, 735, 552, 753]],
  ['Ramnad', 'Travancore', 'W', 'E', [415, 735, 435, 805]],
  ['Travancore', 'Ceylon', 'E', 'S', [421, 805, 458, 802, 494, 798, 512, 797, 530, 795, 547, 789, 556, 787, 566, 786, 574, 783, 581, 780, 602, 775]]
];

const BRITISH_CARD_DATA = [
  { name: 'Wall Breach',      strength: 3, desc: 'Powerful' },
  { name: 'Highlanders',      strength: 2, desc: 'Deploy a Fresh Army on Coast' },
  { name: 'Royal Navy',       strength: 2, desc: 'Move an Army to any Coast' },
  { name: 'Divide and Rule',  strength: 1, desc: 'Move a Fort not in a Key' },
  { name: 'Force March',      strength: 1, desc: 'Move a Tired Army' },
  { name: 'Princely States',  strength: 1, desc: 'Deploy a Tired Army in a Key' },
];

const MYSORE_CARD_DATA = [
  { name: 'Iron Rockets',     strength: 3, desc: 'Powerful' },
  { name: 'Sepoy Mutiny',     strength: 2, desc: 'Remove an Army not in a Key' },
  { name: 'French Alliance',  strength: 2, desc: 'Deploy a Fort next to a Fort' },
  { name: 'Monsoon',          strength: 1, desc: 'Flip a Fresh Army to Tired' },
  { name: 'Cavalry Raid',     strength: 1, desc: 'British discard' },
  { name: 'Sea Trade',        strength: 1, desc: 'Move a Fort from Coast to any' },
];

// ==========================================================================
// 2. RUNTIME STATE MACHINE & ENGINES
// ==========================================================================
let currentGameState = null;
let currentBitString = "";
let lastUiState = null;
let lastWinner = 0;
let warTimer = null;
let aiTimer = null;
let tutorialOpen = true;
let firstWarPending = true;
let tutorialStep = 0;
let demoTimer = null;
let currentMoves = [];                 // Array of { idx, type, desc }
let selectedUnit = null;               // Selected territory string on map
let activeSelection = null;            // Selected card name

let matchMode = "human_vs_ai";        // "human_vs_ai" | "human" | "p2p_multiplayer" | "ai_vs_ai"
let humanPlayerSide = "british";       // "british" | "mysore"
let players = { british: 'human', mysore: 'ai' };
let currentEvalLoopState = null;

let settings = {
  showEval: false,
  showDebugMoves: false
};

// Client-Side AI & MCTS Singletons
const multiplayerManager = new TDMultiplayer.MultiplayerManager();
let mctsSims = 400;

// Preload ONNX model in background
// eval and AI search concurrently, so each gets its own worker
const modelPath = `./alphatiger.onnx?v=${ALPHATIGER.version}-${ALPHATIGER.released}`;
const evalSearch = new TDMCTS.SearchWorker(modelPath);
const aiSearch = new TDMCTS.SearchWorker(modelPath);

/**
 * Central state reset — clears ALL interactive UI state (unit selection,
 * card targeting highlights, trade staging) and refreshes the map + cards.
 */
function clearAllInteractionState() {
  selectedUnit = null;
  activeSelection = null; // Replaces all card modes
  refreshMapHighlights();
  renderAllCards();
  updateActionButtons();
}

// ==========================================================================
// 3. SVG MAP RENDERING & INITIALIZATION
// ==========================================================================
function faceCenter(name, face) {
  const { x, y, key } = NODES[name];
  const half = key ? 18 : 10;
  const [dx, dy] = FACES[face];
  return [x + dx * half, y + dy * half];
}

function renderEdges() {
  const layer = document.getElementById('edge-layer');
  if (!layer) return;
  layer.innerHTML = '';
  for (const edge of EDGES) {
    const [aName, bName, aFace, bFace, controls] = edge;
    const [ax, ay] = faceCenter(aName, aFace), [bx, by] = faceCenter(bName, bFace);
    const path = document.createElementNS(SVG_NS, 'path');
    path.setAttribute('d', `M ${ax},${ay} C ${controls.join(' ')} ${bx},${by}`);
    path.setAttribute('fill', 'none');
    path.setAttribute('stroke', 'var(--border)');
    path.setAttribute('stroke-width', '1.8');
    path.setAttribute('stroke-linecap', 'round');
    path.setAttribute('opacity', '0.7');
    layer.appendChild(path);
  }
}

window.renderNodes = function renderNodes(nodes = window.NODES, layer = document.getElementById('node-layer')) {
  if (!layer) return;
  layer.innerHTML = '';

  for (const [name, data] of Object.entries(nodes)) {
    const { x, y, owner, key, coast } = data;
    const armyType = data.armyType || 'empty';

    const g = document.createElementNS(SVG_NS, 'g');
    g.setAttribute('class', 'node-group');
    g.setAttribute('id', `node-group-${name.replace(/[^a-zA-Z0-9]/g, '_')}`);
    g.setAttribute('transform', `translate(${x},${y})`);
    g.dataset.name = name;
    g.dataset.owner = owner;
    g.dataset.armyType = armyType;
    g.dataset.key = String(key);
    g.dataset.coast = String(coast);

    // Event listeners
    g.addEventListener('click', (e) => {
      e.stopPropagation();
      handleNodeClick(name);
    });

    // Selection ring
    const ring = document.createElementNS(SVG_NS, 'circle');
    ring.setAttribute('class', 'sel-ring');
    ring.setAttribute('r', key ? '24' : '18');
    ring.setAttribute('fill', 'none');
    ring.setAttribute('stroke', 'var(--mysore-gold)');
    ring.setAttribute('stroke-width', '2.5');
    ring.setAttribute('opacity', '0');
    g.appendChild(ring);

    // Glowing target pulse ring
    const targetRing = document.createElementNS(SVG_NS, 'circle');
    targetRing.setAttribute('class', 'target-glow-ring');
    targetRing.setAttribute('r', '20');
    targetRing.setAttribute('fill', 'none');
    targetRing.setAttribute('stroke', 'var(--highlight)');
    targetRing.setAttribute('stroke-width', '3');
    targetRing.setAttribute('opacity', '0');
    g.appendChild(targetRing);

    // Territory shape
    if (key) {
      const sq = document.createElementNS(SVG_NS, 'rect');
      sq.setAttribute('x', '-18');
      sq.setAttribute('y', '-18');
      sq.setAttribute('width', '36');
      sq.setAttribute('height', '36');
      sq.setAttribute('fill', '#000');
      sq.setAttribute('stroke', 'var(--border)');
      sq.setAttribute('stroke-width', '1.6');
      sq.setAttribute('stroke-opacity', '0.7');
      g.appendChild(sq);
    } else {
      const circ = document.createElementNS(SVG_NS, 'circle');
      circ.setAttribute('r', '10');
      circ.setAttribute('fill', '#000');
      circ.setAttribute('stroke', 'var(--border)');
      circ.setAttribute('stroke-width', '1.4');
      circ.setAttribute('stroke-opacity', '0.7');
      g.appendChild(circ);
    }

    // Unit overlay
    if (armyType === 'fort') {
      const p = document.createElementNS(SVG_NS, 'polygon');
      p.setAttribute('points', '0,-22 22,0 0,22 -22,0');
      p.setAttribute('fill', 'var(--mysore-green)');
      p.setAttribute('stroke', 'var(--mysore-green-light)');
      p.setAttribute('stroke-width', '1.2');
      p.setAttribute('filter', 'url(#nshadow)');
      g.appendChild(p);
    } else if (armyType === 'active' || armyType === 'tired') {
      const isTired = armyType === 'tired';
      const opacity = isTired ? '0.55' : '1';

      if (owner === 'british') {
        const p = document.createElementNS(SVG_NS, 'rect');
        p.setAttribute('x', '-18');
        p.setAttribute('y', '-18');
        p.setAttribute('width', '36');
        p.setAttribute('height', '36');
        p.setAttribute('fill', 'var(--british-red)');
        p.setAttribute('stroke', 'var(--british-red-light)');
        p.setAttribute('stroke-width', '1.2');
        p.setAttribute('opacity', opacity);
        p.setAttribute('filter', 'url(#nshadow)');
        g.appendChild(p);
      } else if (owner === 'mysore') {
        const p = document.createElementNS(SVG_NS, 'polygon');
        p.setAttribute('points', '0,-24 24,0 0,24 -24,0');
        p.setAttribute('fill', 'var(--mysore-green)');
        p.setAttribute('stroke', 'var(--mysore-green-light)');
        p.setAttribute('stroke-width', '1.2');
        p.setAttribute('opacity', opacity);
        p.setAttribute('filter', 'url(#nshadow)');
        g.appendChild(p);
      }

      if (isTired) {
        const slash = document.createElementNS(SVG_NS, 'line');
        slash.setAttribute('x1', '-13');
        slash.setAttribute('y1', '-13');
        slash.setAttribute('x2', '13');
        slash.setAttribute('y2', '13');
        slash.setAttribute('stroke', 'rgba(255,255,255,0.9)');
        slash.setAttribute('stroke-width', '3');
        slash.setAttribute('stroke-linecap', 'round');
        g.appendChild(slash);
      }
    }

    // Labels
    const makeLabel = (isHalo) => {
      const t = document.createElementNS(SVG_NS, 'text');
      t.setAttribute('dy', key ? '-24' : '-20');
      t.setAttribute('text-anchor', 'middle');
      t.setAttribute('font-family', 'var(--font-map)');
      t.setAttribute('font-size', '19');
      t.setAttribute('font-weight', key ? '700' : '400');
      if (isHalo) {
        t.setAttribute('stroke', 'var(--parchment)');
        t.setAttribute('stroke-width', '4');
        t.setAttribute('stroke-linejoin', 'round');
        t.setAttribute('fill', 'none');
        t.setAttribute('paint-order', 'stroke');
      } else {
        t.setAttribute('fill', '#000');
        if (!key) {
          // A thin stroke adds weight without jumping to Baskerville Bold.
          t.setAttribute('stroke', '#000');
          t.setAttribute('stroke-width', '0.35');
          t.setAttribute('paint-order', 'stroke');
        }
      }
      t.textContent = key ? name.toUpperCase() : name;
      return t;
    };
    g.appendChild(makeLabel(true));
    g.appendChild(makeLabel(false));

    layer.appendChild(g);
  }

  if (layer.id === 'node-layer') refreshMapHighlights();
};

// Pieces of any position, leaving the live NODES untouched
function boardNodes(uiState) {
  return Object.fromEntries(uiState.nodes.map(node => [node.name, {
    ...NODES[node.name], armyType: node.armyType === 'fresh' ? 'active' : node.armyType,
    owner: node.armyType === 'fort' ? 'mysore' : node.armyType === 'empty' ? 'empty' : 'british'
  }]));
}

// ==========================================================================
// 4. MAP HIGHLIGHTS & PULSE MANAGEMENT
// ==========================================================================
function clearMapHighlights() {
  document.querySelectorAll('.node-group').forEach(el => {
    el.classList.remove('selected-unit', 'valid-map-target');
    const ring = el.querySelector('.sel-ring');
    const glowRing = el.querySelector('.target-glow-ring');
    if (ring) ring.setAttribute('opacity', '0');
    if (glowRing) glowRing.setAttribute('opacity', '0');
  });
}

function refreshMapHighlights() {
  clearMapHighlights();

  if (selectedUnit) {
    const el = getNodeElement(selectedUnit);
    if (el) {
      el.classList.add('selected-unit');
      const ring = el.querySelector('.sel-ring');
      if (ring) ring.setAttribute('opacity', '1');
    }

    const validDests = getValidMoveDestinations(selectedUnit);
    validDests.forEach(destName => {
      const destEl = getNodeElement(destName);
      if (destEl) {
        destEl.classList.add('valid-map-target');
        const glowRing = destEl.querySelector('.target-glow-ring');
        if (glowRing) glowRing.setAttribute('opacity', '1');
      }
    });
  }

  if (activeSelection) {
    if (!activeSelection.isTwoStep) {
      Object.keys(activeSelection.mapTargets).forEach(nodeName => {
        const el = getNodeElement(nodeName);
        if (el) {
          el.classList.add('valid-map-target');
          const glowRing = el.querySelector('.target-glow-ring');
          if (glowRing) glowRing.setAttribute('opacity', '1');
        }
      });
    } else {
      if (activeSelection.step === 1) {
        Object.keys(activeSelection.validSources).forEach(srcName => {
          const el = getNodeElement(srcName);
          if (el) {
            el.classList.add('valid-map-target');
            const glowRing = el.querySelector('.target-glow-ring');
            if (glowRing) glowRing.setAttribute('opacity', '1');
          }
        });
      } else if (activeSelection.step === 2 && activeSelection.sourceNode) {
        const srcEl = getNodeElement(activeSelection.sourceNode);
        if (srcEl) {
          srcEl.classList.add('selected-unit');
          const ring = srcEl.querySelector('.sel-ring');
          if (ring) ring.setAttribute('opacity', '1');
        }

        const dests = activeSelection.validSources[activeSelection.sourceNode] || [];
        dests.forEach(d => {
          const destEl = getNodeElement(d.dest);
          if (destEl) {
            destEl.classList.add('valid-map-target');
            const glowRing = destEl.querySelector('.target-glow-ring');
            if (glowRing) glowRing.setAttribute('opacity', '1');
          }
        });
      }
    }
  }
}

function getNodeElement(name) {
  return document.getElementById(`node-group-${name.replace(/[^a-zA-Z0-9]/g, '_')}`);
}

function getValidMoveDestinations(sourceName) {
  const dests = new Set();
  const prefix = sourceName + " -> ";
  currentMoves.forEach(m => {
    if (m.type === 'Move' && m.desc.startsWith(prefix)) {
      const dest = m.desc.substring(prefix.length).trim();
      dests.add(dest);
    }
  });
  return dests;
}

function getValidTwoStepDestinations(cardName, sourceName) {
  const dests = new Set();
  const prefix = sourceName + " -> ";
  currentMoves.forEach(m => {
    if (m.type === cardName && m.desc.startsWith(prefix)) {
      const dest = m.desc.substring(prefix.length).trim();
      dests.add(dest);
    }
  });
  return dests;
}

// ==========================================================================
// 5. DIRECT POINT-AND-CLICK MAP INTERACTIONS
// ==========================================================================
function handleNodeClick(nodeName) {
  if (isTurnBlockedForLocalPlayer()) return;

  if (activeSelection) {
    if (!activeSelection.isTwoStep) {
      if (activeSelection.mapTargets[nodeName] !== undefined) {
        const moveIdx = activeSelection.mapTargets[nodeName];
        clearAllInteractionState();
        window.applyMove(moveIdx);
      }
      return;
    } 
    
    if (activeSelection.step === 1) {
      if (activeSelection.validSources[nodeName]) {
        activeSelection.sourceNode = nodeName;
        activeSelection.step = 2;
        refreshMapHighlights();
      }
      return;
    } 
    
    if (activeSelection.step === 2) {
      if (nodeName === activeSelection.sourceNode) {
        activeSelection.sourceNode = null;
        activeSelection.step = 1;
        refreshMapHighlights();
        return;
      }

      const dests = activeSelection.validSources[activeSelection.sourceNode] || [];
      const destMove = dests.find(d => d.dest === nodeName);
      
      if (destMove) {
        clearAllInteractionState();
        window.applyMove(destMove.idx);
      }
      return;
    }
  }

  if (selectedUnit === nodeName) {
    selectedUnit = null;
    refreshMapHighlights();
    updateActionButtons();
    return;
  }

  if (selectedUnit !== null) {
    const targetMoveStr = `${selectedUnit} -> ${nodeName}`;
    const move = currentMoves.find(m => m.type === 'Move' && m.desc === targetMoveStr);

    if (move) {
      selectedUnit = null;
      refreshMapHighlights();
      updateActionButtons();
      window.applyMove(move.idx);
      return;
    }
  }

  const hasMoveMoves = currentMoves.some(m => m.type === 'Move' && m.desc.startsWith(nodeName + " -> "));
  const hasTireMove = currentMoves.some(m => m.type === 'Tire' && m.desc === nodeName);

  if (hasMoveMoves || hasTireMove) {
    selectedUnit = nodeName;
    refreshMapHighlights();
    updateActionButtons();
  }
}

// ==========================================================================
// 6. CARD INTERACTIONS
// ==========================================================================
function renderAllCards() {
  if (!lastUiState) return;
  renderCardDeck('mysore', lastUiState.mysore_cards);
  renderCardDeck('british', lastUiState.british_cards);

}

function renderCardDeck(faction, availArray) {
  const container = document.getElementById(`${faction}-cards-list`);
  if (!container) return;
  container.innerHTML = '';

  const cardDataList = faction === 'mysore' ? MYSORE_CARD_DATA : BRITISH_CARD_DATA;

  cardDataList.forEach((card, index) => {
    const isUsable = Boolean(availArray[index]);
    const cardDiv = document.createElement('div');

    let classNames = ['player-card', `${faction}-card`];
    if (!isUsable) classNames.push('card-activated', 'used');

    if (activeSelection && activeSelection.faction === faction && activeSelection.cardName === card.name) {
      classNames.push('targeting-active');
    }

    if (activeSelection && activeSelection.faction === faction && !isUsable) {
      if (activeSelection.tradeTargets && activeSelection.tradeTargets[card.name] !== undefined) {
        classNames.push('valid-trade-target');
      }
    }

    cardDiv.className = classNames.join(' ');

    // Seal
    const seal = document.createElement('div');
    seal.className = 'card-strength-seal';
    seal.textContent = card.strength;
    seal.title = `Commit +${card.strength} Combat Strength`;
    seal.addEventListener('click', (e) => {
      e.stopPropagation();
      handleCardStrengthClick(faction, index, card.name);
    });
    cardDiv.appendChild(seal);

    // Header
    const headerRow = document.createElement('div');
    headerRow.className = 'card-header-row';
    headerRow.innerHTML = `
      <span class="card-name">${card.name}</span>
    `;
    cardDiv.appendChild(headerRow);

    // Desc
    const desc = document.createElement('div');
    desc.className = 'card-desc';
    desc.textContent = card.desc;
    cardDiv.appendChild(desc);

    cardDiv.addEventListener('click', (e) => {
      e.stopPropagation();
      handleCardBodyClick(faction, index, card.name, isUsable);
    });

    container.appendChild(cardDiv);
  });
}

function handleCardStrengthClick(faction, index, cardName) {
  if (isTurnBlockedForLocalPlayer()) return;

  const powerType = faction === 'mysore' ? 'Mysore Power' : 'British Power';
  const move = currentMoves.find(m => m.type === powerType && m.desc === cardName);

  if (!move) return;
  setDrawer('');
  window.applyMove(move.idx);
}

function handleCardBodyClick(faction, index, cardName, isUsable) {
  if (isTurnBlockedForLocalPlayer()) return;

  // 1. Resolve a Trade if clicking an exhausted card while a selection is active
  if (!isUsable) {
    if (activeSelection && activeSelection.tradeTargets && activeSelection.tradeTargets[cardName] !== undefined) {
      const moveIdx = activeSelection.tradeTargets[cardName];
      clearAllInteractionState();
      setDrawer('');
      window.applyMove(moveIdx);
      return;
    }
    return;
  }

  // 2. Toggle off if clicking the same card
  if (activeSelection && activeSelection.cardName === cardName) {
    clearAllInteractionState();
    return;
  }

  // 3. Generate Unified Selection Object
  clearAllInteractionState(); 

  const newSelection = {
    cardName: cardName,
    faction: faction,
    mapTargets: {},      // Format: { "NodeName": moveIdx }
    tradeTargets: {},    // Format: { "ExhaustedCardName": moveIdx }
    validSources: {},    // Format: { "SourceName": [{ dest: "DestName", idx: moveIdx }] } (For 2-step)
    isTwoStep: false,
    step: 1,
    sourceNode: null
  };

  // A. Scan for map targets (type: cardName)
  const abilityMoves = currentMoves.filter(m => m.type === cardName);
  const twoStepCards = ['Divide and Rule', 'Force March', 'Royal Navy', 'Sea Trade'];

  if (abilityMoves.length > 0) {
    // Immediate Execute (e.g., Cavalry Raid)
    if (cardName === 'Cavalry Raid') { 
      setDrawer('');
      window.applyMove(abilityMoves[0].idx);
      return;
    }

    if (twoStepCards.includes(cardName)) {
      newSelection.isTwoStep = true;
      abilityMoves.forEach(m => {
        const [src, dest] = m.desc.split(' -> ');
        if (!newSelection.validSources[src]) newSelection.validSources[src] = [];
        newSelection.validSources[src].push({ dest: dest, idx: m.idx });
      });
    } else {
      abilityMoves.forEach(m => {
        newSelection.mapTargets[m.desc] = m.idx;
      });
    }
  }

  // B. Scan for trade targets (type: "Draw cardName")
  const tradeType = `Draw ${cardName}`;
  const tradeMoves = currentMoves.filter(m => m.type === tradeType);
  tradeMoves.forEach(m => {
    newSelection.tradeTargets[m.desc] = m.idx;
  });

  // Validate state
  if (Object.keys(newSelection.mapTargets).length === 0 &&
      Object.keys(newSelection.tradeTargets).length === 0 &&
      Object.keys(newSelection.validSources).length === 0) return;

  // 4. Mount the Unified State & Render
  activeSelection = newSelection;
  // Map targets need the map, so get the drawer out of the way
  if (abilityMoves.length > 0) setDrawer('');
  renderAllCards();
  refreshMapHighlights();
  updateActionButtons();
}

// ==========================================================================
// 7. HEADER INSTRUCTIONS & ACTION BUTTONS
// ==========================================================================
const IMPULSE = ['British Move', 'Mysore Card', 'British Card'];
const IMPULSE_VERB = ['to move an army', 'to play a card', 'to play a card'];
const stepSide = step => step.split(' ')[0];
const stepLabel = step => step[0] + step.slice(1).toLowerCase();

function trackHTML() {
  return `<ol class="war-pips">${WARS.map(([name], i) => `<li title="${name}">${['I', 'II', 'III', 'IV'][i]}</li>`).join('')}</ol>`
    + `<ol class="impulse-steps">${IMPULSE.map(step => `<li class="${stepSide(step).toLowerCase()}"></li>`).join('')}<li class="battle">Resolve battle</li></ol>`
    + '<p class="track-outcome"></p>';
}
document.getElementById('impulse-track').insertAdjacentHTML('afterbegin', trackHTML());

// The step to move reads as a sentence, the rest as labels
function renderTrack(track, uiState) {
  track.classList.remove('over');
  track.querySelectorAll('.war-pips li').forEach((li, i) => {
    li.classList.toggle('done', i + 1 < uiState.turn);
    li.classList.toggle('now', i + 1 === uiState.turn);
  });
  const at = IMPULSE.indexOf(uiState.who_to_move);
  const steps = track.querySelectorAll('.impulse-steps li');
  IMPULSE.forEach((step, i) => {
    steps[i].classList.toggle('now', i === at);
    steps[i].innerHTML = i === at ? `<b>${stepSide(step)}</b> ${IMPULSE_VERB[i]}` : stepLabel(step);
  });
  steps[IMPULSE.length].classList.toggle('pending', uiState.attacker !== 'None');
}

function showGameOver(winner, detail) {
  const track = document.getElementById('impulse-track');
  track.classList.add('over');
  track.querySelector('.track-outcome').innerHTML = `<b class="${winner === 1 ? 'british' : 'mysore'}">${winner === 1 ? 'British' : 'Mysore'}</b> victory<small>${detail}</small>`;
}

function updateTurnHeader(uiState, winner) {
  if (winner !== 0) {
    showGameOver(winner, winner === 1 ? 'Army in all 5 keys' : '4th war ended');
    return;
  }
  renderTrack(document.getElementById('impulse-track'), uiState);
  renderBattleMarker(uiState);
  updateActionButtons();
}

function updateActionButtons() {
  const hasPass = currentMoves.some(m => m.type === 'Pass Mysore' || m.type === 'Pass British');
  document.getElementById('rest-btn').hidden = !currentMoves.some(m => m.type === 'Tire' && m.desc === selectedUnit);
  document.getElementById('pass-btn').hidden = !hasPass || !!activeSelection;
}

function handleRestClick() {
  if (isTurnBlockedForLocalPlayer()) return;
  if (!selectedUnit) return;
  const tireMove = currentMoves.find(m => m.type === 'Tire' && m.desc === selectedUnit);
  if (tireMove) {
    clearAllInteractionState();
    window.applyMove(tireMove.idx);
  }
}

function handlePassClick() {
  if (isTurnBlockedForLocalPlayer()) return;
  const passMove = currentMoves.find(m => m.type === 'Pass Mysore' || m.type === 'Pass British');
  if (passMove) {
    clearAllInteractionState();
    window.applyMove(passMove.idx);
  }
}

function handleResignClick() {
  if (!currentGameState || getStateWinner(currentGameState) !== 0) return;

  const confirmMsg = 'Are you sure you want to resign? This will concede the match.';
  if (!confirm(confirmMsg)) return;

  // Determine which side is resigning
  const uiState = lastUiState;
  let resigningSide = humanPlayerSide || 'british';

  // In P2P multiplayer, notify opponent
  if (matchMode === 'p2p_multiplayer') {
    multiplayerManager.sendResign(resigningSide);
  }

  // Declare the opponent the winner
  const winnerVal = resigningSide === 'british' ? -1 : 1;
  showVictoryTransition(winnerVal, `${resigningSide.toUpperCase()} RESIGNED`);

  // Update the turn header to show victory state
  showGameOver(winnerVal, `${resigningSide[0].toUpperCase() + resigningSide.slice(1)} resigned`);

  // Disable further interaction
  currentMoves = [];
  updateActionButtons();
  clearAllInteractionState();
}

function handleCancelClick() {
  clearAllInteractionState();
}

// Logarithmic MCTS Simulations Slider (400 – 1,000,000)
const SIMS_MIN = Math.log10(400);
const SIMS_MAX = Math.log10(1000000); // 6.0

function simsSliderToValue(sliderPos) {
  // sliderPos is 0–100, map logarithmically to 400–1,000,000
  const logVal = SIMS_MIN + (sliderPos / 100) * (SIMS_MAX - SIMS_MIN);
  const raw = Math.round(Math.pow(10, logVal));
  // Snap to clean values
  if (raw <= 500) return Math.round(raw / 50) * 50;
  if (raw <= 5000) return Math.round(raw / 100) * 100;
  if (raw <= 50000) return Math.round(raw / 1000) * 1000;
  if (raw <= 500000) return Math.round(raw / 10000) * 10000;
  return Math.round(raw / 100000) * 100000;
}

function formatSimsLabel(val) {
  if (val >= 1000000) return (val / 1000000).toFixed(0) + 'M';
  if (val >= 1000) return (val / 1000).toFixed(val % 1000 === 0 ? 0 : 1) + 'K';
  return val.toString();
}

function handleSimsSliderInput(sliderPos) {
  const sims = simsSliderToValue(Number(sliderPos));
  mctsSims = sims;
  document.getElementById('mcts-sims-slider').style.setProperty('--fill', `${sliderPos}%`);
  const label = document.getElementById('mcts-sims-label');
  if (label) label.textContent = `${formatSimsLabel(sims)} sims`;
}

// ==========================================================================
// 8. STOCKFISH-STYLE EVALUATION BAR
// ==========================================================================
function handleEvalToggle(enabled) {
  settings.showEval = enabled;
  const panel = document.getElementById('eval-panel');
  if (enabled) {
    panel.classList.remove('hidden');
    if (currentBitString) startProgressiveEval(currentBitString);
  } else {
    panel.classList.add('hidden');
  }
  renderForecast();
}

function setEvalBar(score) {
  const bar = document.getElementById('eval-bar-mysore');
  const scoreLabel = document.getElementById('eval-bar-score');

  if (!bar || !scoreLabel) return;

  const mysorePercentage = (1 - score) / 2 * 100;
  bar.style.width = `${mysorePercentage}%`;

  const sign = score > 0 ? '+' : '';
  scoreLabel.textContent = `${sign}${score.toFixed(2)}`;
}

// Lines from the latest search, and the position they start from
let engineLines = { state: null, lines: [] };
// Line and step under the cursor, drawn on the board in place of the live game
let hoveredStep = null;
// Line step whose position was just copied, which says so in place of its move for a moment
let copiedStep = null;
const COPIED_MS = 1000;

async function startProgressiveEval(stateStr) {
  if (!settings.showEval || !currentGameState) return;
  currentEvalLoopState = stateStr;
  const state = currentGameState;
  forecast.tree = [];
  forecast.given = {};
  renderForecast();

  try {
    const stale = () => stateStr !== currentBitString || !settings.showEval;
    // stream like Stockfish, redrawing as the search deepens
    const render = ({ score, lines, moves }) => {
      setEvalBar(score);
      forecast.tree = moves;
      renderForecast();
      if (lines.length === 0) return;
      engineLines = { state, lines };
      renderEngineLines();
    };
    render(await evalSearch.search(currentGameState, mctsSims, stale, render));
  } catch (err) {
    console.warn("Client eval error:", err);
  }
}

function renderEngineLines() {
  const container = document.getElementById('engine-lines-container');
  container.innerHTML = '';
  engineLines.lines.forEach((item, line) => {
    const evalVal = item.eval;
    let evalStr = evalVal.toFixed(2);
    if (evalVal > 0) evalStr = '+' + evalStr;
    const squareClass = evalVal > 0.05 ? 'british-favored' : (evalVal < -0.05 ? 'mysore-favored' : 'neutral');

    const lineDiv = document.createElement('div');
    lineDiv.className = 'engine-line';
    // steps sit in fixed columns, so a cursor at rest always means the same line and step
    lineDiv.innerHTML = `
      <span class="engine-eval-square ${squareClass}">${evalStr}</span>
      <span class="engine-move">${item.names.map((name, step) => copiedStep?.line === line && copiedStep.step === step
        ? `<span class="engine-step copied" data-line="${line}" data-step="${step}">copied</span>`
        : `<span class="engine-step" data-line="${line}" data-step="${step}">${name}</span>`).join('')}${
        item.discards.length ? `<span class="engine-step engine-discard" data-line="${line}" data-step="${item.moves.length - 1}">${item.discards.map(side => dieIcon(side)).join('')}</span>` : ''}</span>
      <span class="engine-visits">(${item.visits}v)</span>
    `;
    container.appendChild(lineDiv);
  });
  // lines move under a resting cursor as the search deepens
  if (hoveredStep) previewStep(hoveredStep);
}

// Die face in the colour of the side whose random discard is still to come
function dieIcon(side) {
  const pips = [[6, 6], [14, 6], [10, 10], [6, 14], [14, 14]];
  return `<svg class="die" viewBox="0 0 20 20"><rect x="1" y="1" width="18" height="18" rx="4" fill="var(--${side === 'british' ? 'british-red' : 'mysore-green'})"/>${
    pips.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="1.9" fill="#fff"/>`).join('')}</svg>`;
}

function lineState(step) {
  let state = engineLines.state;
  for (const move of engineLines.lines[step.line].moves.slice(0, step.step + 1)) state = TDEngine.getNextState(state, move);
  return state;
}

// Draws the position after a line step without touching the live game
function previewStep(step) {
  hoveredStep = step;
  const item = engineLines.lines[step.line];
  if (!item || step.step >= item.moves.length) {
    showLive();
    return;
  }
  const data = TDEngine.generateGameData(lineState(step));
  window.renderNodes(boardNodes(data.ui_state));
  renderCardDeck('mysore', data.ui_state.mysore_cards);
  renderCardDeck('british', data.ui_state.british_cards);
  // the last move leads into the line's random discards
  if (step.step === item.moves.length - 1) {
    for (const side of new Set(item.discards)) {
      const deck = document.getElementById(`${side}-cards-list`);
      // as tall as the cards, since the column runs on below them in tall windows
      const last = deck.lastElementChild;
      deck.insertAdjacentHTML('beforeend', `<div class="discard-cover" style="height: ${last.offsetTop + last.offsetHeight}px">${
        item.discards.filter(s => s === side).map(dieIcon).join('')}</div>`);
    }
  }
  updateTurnHeader(data.ui_state, data.winner);
  document.body.classList.add('previewing');
  document.querySelectorAll('.engine-step').forEach(el => {
    const sameLine = +el.dataset.line === step.line;
    el.classList.toggle('previewed', sameLine && +el.dataset.step === step.step);
    el.classList.toggle('ahead', sameLine && +el.dataset.step > step.step);
  });
}

function showLive() {
  if (!document.body.classList.contains('previewing')) return;
  document.body.classList.remove('previewing');
  document.querySelectorAll('.engine-step').forEach(el => el.classList.remove('previewed', 'ahead'));
  renderGame();
  refreshMapHighlights();
}

const engineLinesBox = document.getElementById('engine-lines-container');
engineLinesBox.addEventListener('mouseover', e => {
  const el = e.target.closest('.engine-step');
  if (el) previewStep({ line: +el.dataset.line, step: +el.dataset.step });
  else endPreview();
});
engineLinesBox.addEventListener('mouseleave', endPreview);
// a clicked step copies its position, to load later like a saved game
engineLinesBox.addEventListener('click', e => {
  const el = e.target.closest('.engine-step');
  if (!el) return;
  const step = { line: +el.dataset.line, step: +el.dataset.step };
  navigator.clipboard.writeText(TDEngine.generateGameData(lineState(step)).state_str);
  copiedStep = step;
  renderEngineLines();
  setTimeout(() => {
    if (copiedStep !== step) return;
    copiedStep = null;
    renderEngineLines();
  }, COPIED_MS);
});

function endPreview() {
  hoveredStep = null;
  showLive();
}

// ==========================================================================
// 8b. FORECAST PIES: WHAT EACH NODE HOLDS AFTER EACH MOVE OF THE ENGINE LINES
// ==========================================================================
const PIECES = ['Fresh army', 'Tired army', 'Fort', 'Empty'];
const PIECE_FILLS = ['var(--british-red)', 'var(--british-red-light)', 'var(--mysore-green)', 'var(--forecast-empty)'];
const PIE_RADIUS = 18;
// shares of the circle: near the cursor a slice widens to at least LENS_WIDTH, fading out LENS_REACH away
const LENS_WIDTH = 0.1;
const LENS_REACH = 0.08;
// Search tree boards from the latest eval, moves ahead on show, and the slice clicked at each step to filter by
let forecast = { tree: [], step: 0, hover: null, given: {} };

// a game that ended still counts for every later step
const reaches = (entry, step) => entry.step === step || (entry.ended && entry.step < step);

// Sims through each entry, or with slices clicked, only those whose future passes through every one
function forecastWeights() {
  const { tree, given } = forecast;
  const steps = Object.keys(given).map(Number);
  if (!steps.length) return tree.map(e => e.visits);
  const last = Math.max(...steps);
  const weights = tree.map(() => 0);
  const ok = [];
  // entries follow their parents, so the checks pass down the tree in one pass
  tree.forEach((e, i) => {
    ok[i] = (e.parent === -1 || ok[e.parent]) &&
      steps.every(s => !reaches(e, s) || e.board[given[s].node] === given[s].piece);
    if (!ok[i] || !reaches(e, last) && e.step < last) return;
    weights[i] = e.visits;
    // sims that made it through the last filter count for the moves before it
    if (e.step <= last) for (let a = e.parent; a !== -1; a = tree[a].parent) weights[a] += e.visits;
  });
  return weights;
}

// Each node's shares at a step, over the sims that reached it through the filters
function forecastPies(step, weights) {
  const pies = Array.from({ length: TDConstants.NODES }, () => [0, 0, 0, 0]);
  let sims = 0;
  forecast.tree.forEach((e, i) => {
    if (!reaches(e, step) || !weights[i]) return;
    e.board.forEach((piece, node) => pies[node][piece] += weights[i]);
    sims += weights[i];
  });
  return { sims, pies: pies.map(pie => pie.map(w => w / sims)) };
}

function slicePath(r, a0, a1) {
  if (a1 - a0 > 0.9999) return `M ${-r},0 A ${r},${r} 0 1 1 ${r},0 A ${r},${r} 0 1 1 ${-r},0 Z`;
  const point = a => `${r * Math.sin(2 * Math.PI * a)},${-r * Math.cos(2 * Math.PI * a)}`;
  return `M 0,0 L ${point(a0)} A ${r},${r} 0 ${a1 - a0 > 0.5 ? 1 : 0} 1 ${point(a1)} Z`;
}

// Slice spans for shares with the cursor at a point of the circle, measured against the spans on show:
// slices near it widen clockwise from where they start, and the biggest slice gives up the room,
// so no edge jumps across the cursor
function lensSpans(shares, cursor, shown) {
  const starts = shares.map((_, i) => shares.slice(0, i).reduce((a, b) => a + b, 0));
  const distance = a => {
    const d = ((cursor - a) % 1 + 1) % 1;
    return Math.min(d, 1 - d);
  };
  const gap = i => {
    const [a, b] = shown[i];
    return ((cursor - a) % 1 + 1) % 1 < b - a ? 0 : Math.min(distance(a), distance(b));
  };
  const growth = shares.map((share, i) => Math.max(0, LENS_WIDTH * Math.max(0, 1 - gap(i) / LENS_REACH) - share));
  const biggest = shares.indexOf(Math.max(...shares));
  const spans = [];
  let shift = 0;
  // from the slice after the biggest round to it, each slice moves on by the growth before it
  for (let k = 1; k <= shares.length; k++) {
    const i = (biggest + k) % shares.length;
    const start = starts[i] + shift;
    shift += growth[i];
    spans[i] = [start, i === biggest ? starts[i] + shares[i] : starts[i] + shares[i] + shift];
  }
  return spans;
}

const forecastBar = document.getElementById('forecast-bar');
forecastBar.addEventListener('click', e => {
  const el = e.target.closest('[data-step]');
  if (!el) return;
  // clicking the step on show again goes back to the live board
  forecast.step = +el.dataset.step === forecast.step ? 0 : +el.dataset.step;
  renderForecast();
});
forecastBar.addEventListener('mouseover', e => {
  const el = e.target.closest('[data-step]');
  const hover = el ? +el.dataset.step : null;
  // the bar is rebuilt under the cursor, so only a new step renders
  if (hover === forecast.hover) return;
  forecast.hover = hover;
  renderForecast();
});
forecastBar.addEventListener('mouseleave', () => {
  forecast.hover = null;
  renderForecast();
});

function renderForecast() {
  const { tree, given } = forecast;
  const weights = forecastWeights();
  const deepest = Math.max(0, ...tree.map(e => e.step));
  // only moves some sim reached through the filters, where an ended game reaches every later move
  const steps = settings.showEval ? Math.max(0, ...tree.map((e, i) => weights[i] ? (e.ended ? deepest : e.step) : 0)) : 0;
  // a hovered step previews its pies, as hovering a line step previews its board
  const step = Math.min(forecast.hover ?? forecast.step, steps);
  document.body.classList.toggle('forecast', step > 0);
  const { sims, pies } = forecastPies(step, weights);

  // a row like an engine line, each step under the move column it follows
  forecastBar.innerHTML = `<div class="engine-line">
    <button class="engine-eval-square ${step ? '' : 'forecast-shown'}" data-step="0" aria-pressed="${!forecast.step}" title="Live board">Now</button>
    <span class="engine-move">${Array.from({ length: steps }, (_, s) => given[s + 1]
      // a filtered step names its node as the lines do, in the colour of the piece it holds
      ? `<button class="engine-step forecast-given piece-${given[s + 1].piece} ${s + 1 === step ? 'forecast-shown' : ''}" style="--piece: ${PIECE_FILLS[given[s + 1].piece]}" data-step="${s + 1}" aria-pressed="${s + 1 === forecast.step}" title="Only futures where ${TDConstants.INDEX_MAP[given[s + 1].node]} holds ${PIECES[given[s + 1].piece].toLowerCase()}, click the slice again to clear">${TDConstants.NODES_ABBREV[given[s + 1].node]}</button>`
      : `<button class="engine-step ${s + 1 === step ? 'forecast-shown' : ''}" data-step="${s + 1}" aria-pressed="${s + 1 === forecast.step}" title="Board after move ${s + 1}">${s + 1}</button>`).join('')}</span>
    ${step ? `<span class="engine-visits" title="Sims that reached this move through the filters">(${sims}v)</span>` : ''}
  </div>`;

  const layer = document.getElementById('forecast-layer');
  layer.innerHTML = '';
  if (!step) return;
  pies.forEach((pie, node) => {
    const name = TDConstants.INDEX_MAP[node];
    const { x, y } = NODES[name];
    const place = document.createElementNS(SVG_NS, 'g');
    place.setAttribute('transform', `translate(${x},${y})`);
    const g = document.createElementNS(SVG_NS, 'g');
    g.setAttribute('class', 'forecast-pie');
    place.appendChild(g);
    const shown = PIECES.map((_, piece) => piece).filter(piece => pie[piece] > 0);
    const shares = shown.map(piece => pie[piece]);
    const paths = shown.map(piece => {
      const path = document.createElementNS(SVG_NS, 'path');
      path.setAttribute('fill', PIECE_FILLS[piece]);
      path.setAttribute('class', 'forecast-slice');
      path.innerHTML = `<title>${name}: ${pie.map((s, i) => `${PIECES[i]} ${Math.round(100 * s)}%`).join(' · ')}</title>`;
      path.onclick = () => {
        if (given[step]?.node === node && given[step].piece === piece) delete given[step];
        else given[step] = { node, piece };
        renderForecast();
      };
      g.appendChild(path);
      return path;
    });
    const draw = spans => paths.forEach((path, i) => path.setAttribute('d', slicePath(PIE_RADIUS, ...spans[i])));
    const trueSpans = shares.map((share, i) => {
      const start = shares.slice(0, i).reduce((a, b) => a + b, 0);
      return [start, start + share];
    });
    let spans = trueSpans;
    draw(spans);
    // svg stacks in document order, so the pies after a hovered one move before it, letting it grow
    // over its neighbours without leaving the page, which would drop the hover
    place.onmouseenter = () => {
      while (place.nextSibling) layer.insertBefore(place.nextSibling, place);
      place.classList.add('zoomed');
    };
    // the cursor's angle from the centre, clockwise from the top as the slices run
    place.onmousemove = e => {
      const centre = g.getScreenCTM();
      spans = lensSpans(shares, (Math.atan2(e.clientX - centre.e, centre.f - e.clientY) / (2 * Math.PI) + 1) % 1, spans);
      draw(spans);
    };
    place.onmouseleave = () => {
      place.classList.remove('zoomed');
      spans = trueSpans;
      draw(spans);
    };
    if (given[step]?.node === node) {
      const lock = document.createElementNS(SVG_NS, 'g');
      lock.setAttribute('class', 'forecast-lock');
      lock.setAttribute('transform', 'scale(1.5)');
      lock.innerHTML = '<path class="shackle" d="M -3,-1 V -4 A 3,3 0 0 1 3,-4 V -1"/><rect x="-5" y="-1" width="10" height="8" rx="1.5"/>';
      g.appendChild(lock);
    }
    layer.appendChild(place);
  });
}

// ==========================================================================
// 9. DEBUG MOVE CONSOLE & DRAWER MENUS
// ==========================================================================
function handleDebugToggle(enabled) {
  settings.showDebugMoves = enabled;
  const consoleEl = document.getElementById('debug-move-console');
  if (enabled) {
    consoleEl.classList.remove('hidden');
    renderDebugMoveList();
  } else {
    consoleEl.classList.add('hidden');
  }
}

function renderDebugMoveList() {
  if (!settings.showDebugMoves) return;
  const list = document.getElementById('move-list');
  const badge = document.getElementById('move-count-badge');
  if (!list) return;

  badge.textContent = currentMoves.length;
  list.innerHTML = currentMoves.map(m => `
    <div class="move-entry" onclick="window.applyMove(${m.idx})">
      <span style="color:var(--text-muted); min-width:30px;">[${m.idx}]</span>
      <strong style="color:var(--parchment); min-width:130px;">${m.type}</strong>
      <span>${m.desc}</span>
    </div>
  `).join('');
}

// Mobile card drawers; '' closes both
function setDrawer(side) {
  document.body.dataset.drawer = side;
}

function closeSettings() {
  document.getElementById('settings').hidePopover();
}

document.addEventListener('click', (e) => {
  if (!e.target.closest('.faction-column, .drawer-tab')) setDrawer('');
});

document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    setDrawer('');
    // Escape closes open settings itself
    if (!document.querySelector('#settings:popover-open')) handleCancelClick();
  }
});

// ==========================================================================
// 10. CLIENT-SIDE GAME ENGINE CONTROLLER
// ==========================================================================
function buildPlayerMap(mode, humanSide) {
  if (mode === 'human') {
    players = { british: 'human', mysore: 'human' };
  } else if (mode === 'ai_vs_ai') {
    players = { british: 'ai', mysore: 'ai' };
  } else if (mode === 'p2p_multiplayer') {
    const mySide = (multiplayerManager.mySide || 'british').toLowerCase();
    players = {
      british: mySide === 'british' ? 'human' : 'remote',
      mysore: mySide === 'mysore' ? 'human' : 'remote'
    };
  } else {
    const human = (humanSide || 'british').toLowerCase();
    players = { british: 'ai', mysore: 'ai' };
    players[human] = 'human';
  }
}

function isCurrentSideAi(uiState) {
  const whoToMove = (uiState.who_to_move || '').toLowerCase();
  if (whoToMove.includes('british')) return players.british === 'ai';
  if (whoToMove.includes('mysore')) return players.mysore === 'ai';
  return false;
}

function isTurnBlockedForLocalPlayer() {
  if (tutorialOpen || warTimer !== null) return true;
  if (!lastUiState) return true;
  const whoToMove = (lastUiState.who_to_move || '').toLowerCase();
  if (matchMode === 'p2p_multiplayer') {
    if (whoToMove.includes('british')) return players.british !== 'human';
    if (whoToMove.includes('mysore')) return players.mysore !== 'human';
  } else if (matchMode === 'human_vs_ai') {
    if (whoToMove.includes('british')) return players.british !== 'human';
    if (whoToMove.includes('mysore')) return players.mysore !== 'human';
  } else if (matchMode === 'ai_vs_ai') {
    return true;
  }
  return false;
}

function renderTutorial() {
  clearTimeout(demoTimer);
  const lessons = document.querySelectorAll('[data-lesson]');
  const setup = document.getElementById('learn-setup');
  const showSetup = tutorialStep === null;
  setup.hidden = !showSetup;
  document.getElementById('setup-eyebrow').classList.toggle('hidden', !showSetup);
  document.getElementById('learn-eyebrow').classList.toggle('hidden', showSetup);
  document.getElementById('setup-nav').classList.toggle('hidden', !showSetup);
  document.getElementById('learn-nav').classList.toggle('hidden', showSetup);
  lessons.forEach((lesson, i) => { lesson.hidden = i !== tutorialStep; });
  document.getElementById('learn-title').textContent = showSetup ? setup.dataset.title : lessons[tutorialStep].dataset.lesson;
  document.getElementById('learn-body').scrollTop = 0;
  if (showSetup) return;

  document.getElementById('learn-progress').textContent = `${tutorialStep + 1} / ${lessons.length}`;
  document.getElementById('learn-back').disabled = tutorialStep === 0;
  document.getElementById('learn-next').textContent = tutorialStep === lessons.length - 1 ? 'Done' : 'Next';
  const demo = lessons[tutorialStep].querySelector('[data-demo]');
  if (demo) playTutorialDemo(demo.dataset.demo, 0);
}

function stepTutorial(delta) {
  const count = document.querySelectorAll('[data-lesson]').length;
  if (tutorialStep + delta === count) {
    finishTutorial();
    return;
  }
  tutorialStep = Math.max(0, Math.min(count - 1, tutorialStep + delta));
  renderTutorial();
}

function openTutorial(step = 0) {
  tutorialOpen = true;
  tutorialStep = step;
  clearTimeout(aiTimer);
  closeSettings();
  renderTutorial();
  document.getElementById('learn-dialog').showModal();
  document.getElementById(step === null ? 'game-mode-select' : 'learn-next').focus();
}

function finishTutorial() {
  if (tutorialStep === null) return;
  if (firstWarPending) {
    tutorialStep = null;
    renderTutorial();
    document.getElementById('setup-tutorial').focus();
    return;
  }
  closeTutorial();
  scheduleAiMove();
}

function beginFirstWar() {
  firstWarPending = false;
  document.getElementById('settings').prepend(document.getElementById('play-options'));
  closeTutorial();
  showWarTransition(lastUiState.turn);
}

function closeTutorial() {
  tutorialOpen = false;
  clearTimeout(demoTimer);
  document.getElementById('learn-dialog').close();
}

function tutorialScenario(side, index) {
  const state = new GameState();
  state.default_setup();
  for (let i = 0; i < TDConstants.NODES; i++) state.set_node_empty(i);
  const node = TDConstants.NODE_TO_IDX;
  state.set_node_fresh_army(node.Hyderabad);
  state.set_node_fort(node.Mangalore);
  const uses = side === 'uses';
  const faction = uses || side === 'move' || side === 'battle' ? 'british' : side;
  const card = (faction === 'british' ? BRITISH_CARD_DATA : MYSORE_CARD_DATA)[side === 'battle' ? 0 : uses ? (index === 0 ? 1 : 0) : index];
  state.to_move = faction === 'british' ? 2 : 1;
  let type = card.name;
  let target = 'Goa';
  if (side === 'battle') {
    state.set_node_tired_army(node.Goa);
    state.set_node_fort(node.Darwar);
    if (index === 1) state.set_node_fort(node.Chitaldoorg);
    state.attacker = node.Goa;
    state.defender = node.Darwar;
    type = 'Pass British';
    target = '-';
  } else if (side === 'move') {
    state.to_move = 0;
    state.set_node_fresh_army(node.Goa);
    if (index === 1) state.set_node_fort(node.Darwar);
    type = 'Move';
    target = 'Goa -> Darwar';
  } else if (uses && index === 1) {
    state.british_cards[4] = 0;
    type = 'Draw Wall Breach';
    target = 'Force March';
  } else if (card.strength === 3) {
    state.set_node_tired_army(node.Goa);
    state.set_node_fort(node.Darwar);
    state.attacker = node.Goa;
    state.defender = node.Darwar;
    type = faction === 'british' ? 'British Power' : 'Mysore Power';
    target = card.name;
  } else if (card.name === 'Royal Navy' || card.name === 'Divide and Rule') {
    if (card.name === 'Royal Navy') state.set_node_fresh_army(node.Darwar);
    else state.set_node_fort(node.Darwar);
    target = 'Darwar -> Goa';
  } else if (card.name === 'Force March' || card.name === 'Sea Trade') {
    if (card.name === 'Force March') state.set_node_tired_army(node.Goa);
    else state.set_node_fort(node.Goa);
    target = 'Goa -> Darwar';
  } else if (card.name === 'French Alliance') {
    state.set_node_fort(node.Darwar);
  } else if (card.name === 'Princely States') {
    target = 'Bombay';
  } else if (card.name === 'Monsoon' || card.name === 'Sepoy Mutiny') {
    state.set_node_fresh_army(node.Goa);
  } else if (card.name === 'Cavalry Raid') {
    target = '-';
  }
  const move = TDEngine.generateGameData(state).moves.find(move => move.type === type && move.desc === target);
  // Resolve the example with the same legal move and luck code as a live game.
  const after = TDEngine.resolveLuck(TDEngine.getNextState(state, move.idx));
  return { state, after, move, faction, card, mode: side === 'battle' ? 'battle' : side === 'move' ? 'move' : uses && index === 1 ? 'draw' : card.strength === 3 ? 'strength' : 'ability' };
}

function tutorialBoard(state, names) {
  const board = document.getElementById('board').cloneNode(true);
  const layer = board.querySelector('#node-layer');
  layer.removeAttribute('id');
  window.renderNodes(boardNodes(TDEngine.generateGameData(state).ui_state), layer);
  renderBattleMarker(TDEngine.generateGameData(state).ui_state, board.querySelector('#battle-layer'));
  board.querySelector('defs').remove();
  board.removeAttribute('id');
  board.querySelectorAll('[id]').forEach(el => el.removeAttribute('id'));
  const points = names.map(name => NODES[name]);
  const x = Math.min(...points.map(p => p.x)) - 85;
  const y = Math.min(...points.map(p => p.y)) - 65;
  board.setAttribute('viewBox', `${x} ${y} ${Math.max(...points.map(p => p.x)) - x + 85} ${Math.max(...points.map(p => p.y)) - y + 65}`);
  board.classList.add('watch-board');
  return board;
}

function tutorialCard(card, side, used) {
  const cards = side === 'british' ? BRITISH_CARD_DATA : MYSORE_CARD_DATA;
  const clone = document.getElementById(`${side}-cards-list`).children[cards.indexOf(card)].cloneNode(true);
  clone.classList.toggle('used', used);
  clone.classList.toggle('card-activated', used);
  clone.dataset.card = card.name;
  return clone;
}

function tutorialHand(data, side) {
  const hand = document.createElement('div');
  hand.className = 'watch-opponent';
  const label = document.createElement('span');
  label.className = 'watch-hand-label';
  label.textContent = `${side === 'british' ? 'British' : 'Mysore'} hand · discard is random`;
  hand.appendChild(label);
  const cards = side === 'british' ? BRITISH_CARD_DATA : MYSORE_CARD_DATA;
  cards.forEach((card, i) => hand.appendChild(tutorialCard(card, side, !data[`${side}_cards`][i])));
  return hand;
}

function playTutorialDemo(side, index) {
  clearTimeout(demoTimer);
  const host = document.querySelector('[data-lesson]:not([hidden]) [data-demo]');
  host.classList.remove('watch-paused');
  host.querySelectorAll('[data-choice]').forEach((button, i) => button.setAttribute('aria-pressed', i === index));
  const demo = tutorialScenario(side, index);
  const { card, faction, mode, move } = demo;
  const names = move.desc.includes(' -> ') ? move.desc.split(' -> ') : ['Goa', mode === 'strength' ? 'Darwar' : move.desc === 'Bombay' ? 'Bombay' : 'Darwar'];
  if (mode === 'battle' && index === 1) names.push('Chitaldoorg');
  const twoStep = move.desc.includes(' -> ');
  const steps = mode === 'battle' ? [`Strength: British 1 · Mysore ${index}`, 'Click Pass — resolve battle', index === 0 ? 'British win — fort removed, army moves in. Mysore discard randomly.' : 'Mysore win the tie — fort holds, army stays. British discard randomly.']
    : mode === 'move' ? ['Select a Fresh army', index === 1 ? 'Click the adjacent fort' : 'Click a glowing destination', index === 1 ? 'Battle starts — army stays at Goa. Mysore may play a card.' : 'Army becomes Tired']
    : mode === 'draw' ? ['Click the available card', 'Click a used card of lower number', 'Pick up the used card']
    : mode === 'strength' ? ['Battle unresolved', 'Click the number seal', `Add ${card.strength} Strength`]
    : card.name === 'Cavalry Raid' ? ['Click Cavalry Raid', 'British discard randomly']
    : twoStep ? ['Click the card body', 'Select the unit', 'Click a glowing destination', 'Card used']
    : ['Click the card body', 'Click a glowing space', 'Card used'];
  host.querySelector('.watch-replay').onclick = () => playTutorialDemo(side, index);
  host.querySelector('.watch-pause').onclick = () => {
    clearTimeout(demoTimer);
    host.classList.add('watch-paused');
  };
  const frame = host.querySelector('.watch-frame');
  const pointer = host.querySelector('.watch-pointer');
  function show(step) {
    const done = step === steps.length - 1;
    const state = done ? demo.after : demo.state;
    const data = TDEngine.generateGameData(state).ui_state;
    frame.innerHTML = `<div class="watch-map"><nav class="impulse-track">${trackHTML()}<div class="track-actions"><span class="btn track-btn pass-btn">${data.who_to_move === 'British Move' ? 'Rest' : 'Pass'}</span></div></nav></div><div class="watch-hand"></div>`;
    renderTrack(frame.querySelector('.impulse-track'), data);
    frame.inert = true;
    const board = tutorialBoard(state, names);
    frame.querySelector('.watch-map').appendChild(board);
    const hand = frame.querySelector('.watch-hand');
    const avail = faction === 'british' ? data.british_cards : data.mysore_cards;
    const deck = faction === 'british' ? BRITISH_CARD_DATA : MYSORE_CARD_DATA;
    const cardEl = tutorialCard(card, faction, !avail[deck.indexOf(card)]);
    hand.appendChild(cardEl);
    hand.hidden = mode === 'move' || mode === 'battle';
    if (mode === 'draw') hand.appendChild(tutorialCard(BRITISH_CARD_DATA[4], faction, !avail[4]));
    if (mode === 'battle' || card.name === 'Cavalry Raid') {
      frame.appendChild(tutorialHand(data, mode === 'battle' && index === 0 ? 'mysore' : 'british'));
    }
    let target = mode === 'battle' ? frame.querySelector('.pass-btn') : mode === 'strength' ? cardEl.querySelector('.card-strength-seal') : cardEl;
    if (!done && step > 0 && mode === 'draw') {
      cardEl.classList.add('targeting-active');
      target = hand.lastElementChild;
      target.classList.add('valid-trade-target');
    } else if (!done && (mode === 'move' || (step > 0 && mode === 'ability'))) {
      const name = mode === 'move' ? names[step] : twoStep ? names[step === 1 ? 0 : 1] : move.desc;
      target = board.querySelector(`[data-name="${name}"]`);
      target.classList.add('valid-map-target');
      target.querySelector('.target-glow-ring').setAttribute('opacity', '1');
      if ((twoStep && step === 2) || (mode === 'move' && step === 1)) {
        board.querySelector(`[data-name="${names[0]}"] .sel-ring`).setAttribute('opacity', '1');
      }
      if (mode !== 'move') cardEl.classList.add('targeting-active');
    }
    host.querySelector('.watch-caption').textContent = `${step + 1} / ${steps.length} · ${steps[step]}`;
    pointer.hidden = done;
    if (!done) {
      const rect = target.getBoundingClientRect();
      const bounds = host.getBoundingClientRect();
      pointer.style.left = `${rect.left - bounds.left + rect.width / 2}px`;
      pointer.style.top = `${rect.top - bounds.top + rect.height / 2}px`;
    }
    if (!done) demoTimer = setTimeout(() => show(step + 1), 1600);
  }
  show(0);
}

function initTutorial() {
  const released = new Date(`${ALPHATIGER.released}T00:00:00Z`).toLocaleDateString('en-US', { dateStyle: 'long', timeZone: 'UTC' });
  document.getElementById('learn-model-info').textContent = `AlphaTiger ${ALPHATIGER.version} · Browser release: ${released} · Estimated Elo: ${ALPHATIGER.estimated_elo.toLocaleString('en-US')}`;
  const state = new GameState();
  state.default_setup();
  for (let i = 0; i < TDConstants.NODES; i++) state.set_node_empty(i);
  for (const crop of document.querySelectorAll('[data-location]')) {
    const board = tutorialBoard(state, [crop.dataset.location]);
    board.setAttribute('role', 'img');
    board.setAttribute('aria-label', `${crop.textContent} — ${crop.dataset.location}`);
    crop.prepend(board);
  }
  for (const host of document.querySelectorAll('[data-demo]')) {
    const side = host.dataset.demo;
    const choices = side === 'battle' ? ['British win / Mysore lose', 'Mysore win / British lose'] : side === 'uses' ? ['Card text', 'Draw', 'Strength'] : side === 'move' ? ['Move an army', 'Start battle'] : (side === 'british' ? BRITISH_CARD_DATA : MYSORE_CARD_DATA).map(card => card.name);
    host.innerHTML = `<div class="watch-choices">${choices.map((name, i) => `<button data-choice aria-pressed="false" onclick="playTutorialDemo('${side}', ${i})">${name}</button>`).join('')}</div><div class="watch-frame"></div><span class="watch-pointer" aria-hidden="true">➤</span><div class="watch-toolbar"><span class="watch-caption"></span><button class="watch-pause">Pause</button><button class="watch-replay">Replay</button></div>`;
  }
  // Share the live settings controls so choices persist when the tutorial closes.
  document.getElementById('learn-play-options').appendChild(document.getElementById('play-options'));
  openTutorial(null);
}

function hideWarTransition() {
  clearTimeout(warTimer);
  warTimer = null;
  document.getElementById('war-transition').classList.add('hidden');
}

function showTransition(title, detail, resumeAi = true, faction = '') {
  hideWarTransition();
  document.getElementById('war-title').textContent = title;
  document.getElementById('war-dates').textContent = detail;
  const transition = document.getElementById('war-transition');
  transition.classList.remove('british-victory', 'mysore-victory');
  if (faction) transition.classList.add(`${faction}-victory`);
  transition.style.animationDuration = `${WAR_CUT_MS}ms`;
  transition.classList.remove('hidden');
  transition.getAnimations().forEach(animation => {
    animation.cancel();
    animation.play();
  });
  warTimer = setTimeout(() => {
    hideWarTransition();
    if (resumeAi) scheduleAiMove();
  }, WAR_CUT_MS);
}

function showWarTransition(turn) {
  showTransition(...WARS[turn - 1]);
}

function showVictoryTransition(winner, detail) {
  const title = winner === 1 ? 'British Victory' : 'Mysore Victory';
  showTransition(title, detail || (winner === 1 ? 'ARMY IN ALL 5 KEYS' : '4TH WAR ENDED'), false, winner === 1 ? 'british' : 'mysore');
}

function scheduleAiMove() {
  clearTimeout(aiTimer);
  if (tutorialOpen || warTimer !== null || !lastUiState || getStateWinner(currentGameState) !== 0) return;
  if (isCurrentSideAi(lastUiState)) {
    const delay = players.british === 'ai' && players.mysore === 'ai' ? 600 : 250;
    aiTimer = setTimeout(triggerAiMove, delay);
  }
}

function handleLocalGameUpdate(data, announceWar = true) {
  const previousTurn = lastUiState?.turn;
  const previousWinner = lastWinner;
  lastWinner = data.winner;
  clearAllInteractionState();

  currentBitString = data.state_str;
  lastUiState = data.ui_state;
  currentMoves = data.moves || [];

  if (data.ui_state && data.ui_state.nodes) {
    data.ui_state.nodes.forEach(nodeData => {
      const node = window.NODES[nodeData.name];
      if (!node) return;

      if (nodeData.armyType === 'fresh') {
        node.armyType = 'active';
        node.owner = 'british';
      } else if (nodeData.armyType === 'tired') {
        node.armyType = 'tired';
        node.owner = 'british';
      } else if (nodeData.armyType === 'fort') {
        node.armyType = 'fort';
        node.owner = 'mysore';
      } else {
        node.armyType = 'empty';
        node.owner = 'empty';
      }
    });
  }

  renderGame();
  renderDebugMoveList();

  if (data.winner !== 0 && data.winner !== previousWinner) {
    showVictoryTransition(data.winner);
  } else if (!announceWar) {
    hideWarTransition();
  } else if (data.winner === 0 && !tutorialOpen && (previousTurn == null || data.ui_state.turn > previousTurn)) {
    showWarTransition(data.ui_state.turn);
  }

  if (settings.showEval) {
    startProgressiveEval(data.state_str);
  }

  // Handle AI turn execution locally
  scheduleAiMove();
}

function renderGame() {
  window.renderNodes();
  renderAllCards();
  updateTurnHeader(lastUiState, lastWinner);
}

async function triggerAiMove() {
  if (tutorialOpen || warTimer !== null || !currentGameState || getStateWinner(currentGameState) !== 0) return;
  const state = currentGameState;
  const track = document.getElementById('impulse-track');
  track.classList.add('thinking');

  try {
    const { bestMove } = await aiSearch.search(state, mctsSims, () => currentGameState !== state);

    currentGameState = TDEngine.getNextState(currentGameState, bestMove);
    currentGameState = TDEngine.resolveLuck(currentGameState);

    const gameData = TDEngine.generateGameData(currentGameState, matchMode, humanPlayerSide);
    track.classList.remove('thinking');
    handleLocalGameUpdate(gameData);
  } catch (err) {
    console.error("AI execution error:", err);
    track.classList.remove('thinking');
  }
}

window.applyMove = function(moveIdx) {
  if (tutorialOpen || warTimer !== null || !currentGameState) return;

  try {
    currentGameState = TDEngine.getNextState(currentGameState, moveIdx);
    const { finalState, trajectory } = TDEngine.resolveLuckWithTrajectory(currentGameState);
    currentGameState = finalState;

    if (matchMode === 'p2p_multiplayer') {
      multiplayerManager.sendMove(moveIdx, trajectory, currentGameState.toString());
    }

    const gameData = TDEngine.generateGameData(currentGameState, matchMode, humanPlayerSide);
    handleLocalGameUpdate(gameData);
  } catch (err) {
    console.error("Error applying move:", err);
  }
};

function initGame() {
  hideWarTransition();
  lastUiState = null;
  lastWinner = 0;
  renderEdges();
  window.renderNodes();

  currentGameState = new GameState();
  currentGameState.default_setup();
  currentGameState = TDEngine.resolveLuck(currentGameState);

  buildPlayerMap(matchMode, humanPlayerSide);

  const gameData = TDEngine.generateGameData(currentGameState, matchMode, humanPlayerSide);
  handleLocalGameUpdate(gameData);
}

// ==========================================================================
// 11. GAME MODE & P2P MULTIPLAYER INTEGRATION
// ==========================================================================
function handleGameModeChange(newMode) {
  matchMode = newMode;
  const p2pPanel = document.getElementById('multiplayer-panel');
  const humanSideRow = document.getElementById('human-side-row');

  if (newMode === 'p2p_multiplayer') {
    if (p2pPanel) p2pPanel.classList.remove('hidden');
    if (humanSideRow) humanSideRow.classList.remove('hidden');
    setupMultiplayerCallbacks();
  } else {
    if (p2pPanel) p2pPanel.classList.add('hidden');
    if (humanSideRow) {
      if (newMode === 'human_vs_ai') humanSideRow.classList.remove('hidden');
      else humanSideRow.classList.add('hidden');
    }
    multiplayerManager.disconnect();
  }

  buildPlayerMap(matchMode, humanPlayerSide);
  initGame();
}

function handleHumanSideChange(side) {
  humanPlayerSide = side;
  document.querySelectorAll('#human-side-row .side').forEach(b => b.setAttribute('aria-pressed', b.value === side));
  buildPlayerMap(matchMode, humanPlayerSide);
  initGame();
}

function setupMultiplayerCallbacks() {
  const statusPill = document.getElementById('p2p-status-pill');

  multiplayerManager.onStatusChange = ({ status, isHost, mySide, roomCode }) => {
    if (statusPill) statusPill.textContent = status;

    if (status === 'connected') {
      buildPlayerMap('p2p_multiplayer', mySide);
      closeSettings();
    }
  };

  multiplayerManager.onMoveReceived = (moveIdx, luckTrajectory, stateStr) => {
    if (currentGameState) {
      if (stateStr) {
        try {
          currentGameState = new GameState().read_str(stateStr);
        } catch (e) {
          currentGameState = TDEngine.getNextState(currentGameState, moveIdx);
          currentGameState = TDEngine.applyLuckTrajectory(currentGameState, luckTrajectory);
        }
      } else {
        currentGameState = TDEngine.getNextState(currentGameState, moveIdx);
        currentGameState = TDEngine.applyLuckTrajectory(currentGameState, luckTrajectory);
      }
      const gameData = TDEngine.generateGameData(currentGameState, matchMode, humanPlayerSide);
      handleLocalGameUpdate(gameData);
    }
  };

  multiplayerManager.onStateSyncReceived = (stateStr) => {
    if (stateStr && currentGameState) {
      try {
        currentGameState = new GameState().read_str(stateStr);
        const gameData = TDEngine.generateGameData(currentGameState, matchMode, humanPlayerSide);
        handleLocalGameUpdate(gameData);
      } catch (e) {
        console.warn("State sync parse error:", e);
      }
    }
  };

  multiplayerManager.onGameResetReceived = () => {
    initGame();
  };

  multiplayerManager.onResignReceived = (resigningSide) => {
    const winnerVal = resigningSide === 'british' ? -1 : 1;
      showVictoryTransition(winnerVal, `${resigningSide.toUpperCase()} RESIGNED`);

    showGameOver(winnerVal, `${resigningSide[0].toUpperCase() + resigningSide.slice(1)} resigned`);

    currentMoves = [];
    updateActionButtons();
    clearAllInteractionState();
  };

  multiplayerManager.onError = console.error;
}

async function handleHostGameClick() {
  setupMultiplayerCallbacks();
  const code = await multiplayerManager.hostGame(humanPlayerSide);
  const box = document.getElementById('room-code-box');
  const val = document.getElementById('room-code-val');
  if (box && val) {
    box.classList.remove('hidden');
    val.textContent = code;
  }
}

async function handleJoinGameClick() {
  setupMultiplayerCallbacks();
  const input = document.getElementById('join-room-input');
  const code = input ? input.value.trim().toUpperCase() : '';
  if (!code) return;
  await multiplayerManager.joinGame(code);
}

function copyRoomCode() {
  const val = document.getElementById('room-code-val');
  if (!val) return;
  navigator.clipboard.writeText(val.textContent);
}

// ==========================================================================
// 12. ZERO-POPUP STATE SAVE / LOAD & UTILITIES
// ==========================================================================
function saveBinaryState() {
  if (!currentBitString) return;
  navigator.clipboard.writeText(currentBitString);
  closeSettings();
}

function loadBinaryState() {
  const input = document.getElementById('binary-load-input');
  const rawInput = input ? input.value.trim() : '';
  if (!rawInput) return;
  currentGameState = new GameState().read_str(rawInput);
  const gameData = TDEngine.generateGameData(currentGameState, matchMode, humanPlayerSide);
  handleLocalGameUpdate(gameData, false);
  closeSettings();
}

function resetGamePrompt() {
  initGame();
  if (matchMode === 'p2p_multiplayer') {
    multiplayerManager.sendReset();
  }
  closeSettings();
}

// ==========================================================================
// 13. FLOATING TOOLTIPS & TOAST NOTIFICATIONS
// ==========================================================================
function renderBattleMarker(uiState, layer = document.getElementById('battle-layer')) {
  if (!layer) return;
  layer.innerHTML = '';

  if (!uiState || uiState.attacker === 'None' || uiState.defender === 'None') return;

  const attNode = window.NODES[uiState.attacker];
  const defNode = window.NODES[uiState.defender];
  if (!attNode || !defNode) return;

  const mx = (attNode.x + defNode.x) / 2;
  const my = (attNode.y + defNode.y) / 2;

  const netVal = Math.abs(uiState.net_strength);
  const textStr = `${netVal}`;

  const battleColor = uiState.net_strength > 0 ? 'var(--british-red)' : 'var(--mysore-green)';

  const g = document.createElementNS(SVG_NS, 'g');
  g.setAttribute('transform', `translate(${mx},${my})`);
  g.setAttribute('class', 'battle-map-marker'); 

  const icon = document.createElementNS(SVG_NS, 'text');
  icon.setAttribute('text-anchor', 'middle');
  icon.setAttribute('dominant-baseline', 'central'); // Precise vertical centering
  icon.setAttribute('font-size', '42'); // Larger icon as the text is centered *on* it
  // Apply minor drop shadow filter defined in svg defs for overall pop
  icon.setAttribute('filter', 'url(#nshadow)'); 
  icon.textContent = '⚔️';
  g.appendChild(icon);

  const makeText = (isHalo) => {
    const t = document.createElementNS(SVG_NS, 'text');
    t.setAttribute('text-anchor', 'middle');
    t.setAttribute('dominant-baseline', 'central'); // Align with icon center
    t.setAttribute('font-family', 'var(--font-heading)'); // Keeping historic font
    t.setAttribute('font-size', '28');
    t.setAttribute('font-weight', '700');

    if (isHalo) {
      t.setAttribute('stroke', 'var(--chrome)'); 
      t.setAttribute('stroke-width', '3');
      t.setAttribute('fill', 'none');
    } else {
      t.setAttribute('fill', battleColor); 
    }
    t.textContent = textStr;
    return t;
  };

  // Add halo first (bottom), then filled text (top)
  g.appendChild(makeText(true)); 
  g.appendChild(makeText(false)); 

  layer.appendChild(g);
}

function syncUIStateOnLoad() {
  // 1. Sync MCTS Simulations
  const simsSlider = document.getElementById('mcts-sims-slider');
  if (simsSlider && typeof handleSimsSliderInput === 'function') {
    handleSimsSliderInput(simsSlider.value);
  }

  // 2. Sync Eval Toggle
  const evalToggle = document.getElementById('eval-toggle-checkbox');
  if (evalToggle && typeof handleEvalToggle === 'function') {
    handleEvalToggle(evalToggle.checked);
  }

  // 3. Sync Debug Toggle
  const debugToggle = document.getElementById('debug-toggle-checkbox');
  if (debugToggle && typeof handleDebugToggle === 'function') {
    handleDebugToggle(debugToggle.checked);
  }

  // 4. Sync Player Side
  if (typeof handleHumanSideChange === 'function') {
    handleHumanSideChange(humanPlayerSide);
  }

  // 5. Sync Game Mode
  const modeSelect = document.getElementById('game-mode-select');
  if (modeSelect && typeof handleGameModeChange === 'function') {
    handleGameModeChange(modeSelect.value);
  }
}

// Start game client on load
document.addEventListener('DOMContentLoaded', () => {
  syncUIStateOnLoad();
  initGame();
  initTutorial();
});
