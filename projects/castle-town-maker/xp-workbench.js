'use strict';

(() => {
  const Game = window.MakerGame;
  const map = document.querySelector('#map-canvas');
  const palette = document.querySelector('#terrain-palette');
  const selectionText = document.querySelector('#terrain-selection');
  const layerLabel = document.querySelector('#map-mode-label');
  const coordinateLabel = document.querySelector('#coordinates');
  const layerButtons = [...document.querySelectorAll('[data-layer]')];
  const layersNames = ['Ground', 'Details', 'Upper'];
  const tileNames = {
    stone: 'Stone', paving: 'Paving', 'stone-left': 'Path left edge', 'stone-right': 'Path right edge',
    moss: 'Moss', 'grass-edge': 'Grass edge', 'grass-trim': 'Grass trim', 'grass-corner': 'Grass corner',
    rail: 'Rail', 'rail-post': 'Rail corner', 'wall-light': 'Wall light', star: 'Town star',
    lantern: 'Lantern', 'book-pillar': 'Book pillar', 'leaf-tail': 'Hedge corner',
  };
  const tiles = new Map(Object.keys(tileNames).map((id, index) => [id, index]));
  const atlas = new Image();
  atlas.src = new URL('assets/terrain-palette.png', document.baseURI).href;
  const ready = atlas.decode();
  let activeLayer = 0;
  let brush = 'stone';
  let activeMode = 'paint';
  let cursor = null;
  let stroke = null;
  let editor = null;

  function isTile(x, y) {
    return Number.isInteger(x) && Number.isInteger(y) && x >= 0 && x < Game.cols && y >= 0 && y < Game.rows;
  }

  function normalizeLayers(data) {
    return Array.from({ length: 3 }, (_, index) => {
      const cells = new Map();
      if (!Array.isArray(data?.[index])) return [];
      for (const row of data[index]) {
        if (!row || !isTile(row.x, row.y) || !tiles.has(row.tile)) continue;
        cells.set(row.y * Game.cols + row.x, { x: row.x, y: row.y, tile: row.tile });
      }
      return [...cells.values()].sort((a, b) => a.y - b.y || a.x - b.x);
    });
  }

  function drawTile(ctx, id, x, y) {
    const index = tiles.get(id);
    if (index === undefined || !atlas.naturalWidth) return;
    const sourceSize = 24;
    const tile = Game.tile;
    ctx.drawImage(atlas, index % 4 * sourceSize, Math.floor(index / 4) * sourceSize,
      sourceSize, sourceSize, x * tile, y * tile, tile, tile);
  }

  function drawLayers(ctx, layers, { preview = false } = {}) {
    const decoded = preview && stroke ? stroke.layers : layers;
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    for (let index = 0; index < 3; index++) {
      const cells = decoded?.[index] ?? [];
      for (const cell of cells) drawTile(ctx, cell.tile, cell.x, cell.y);
      if (preview) {
        if (activeMode === 'paint' && index === activeLayer && cursor && brush && !stroke) {
          ctx.save();
          ctx.globalAlpha = .58;
          drawTile(ctx, brush, cursor.x, cursor.y);
          ctx.restore();
        }
        const output = document.querySelector('[data-layer-count="' + (index + 1) + '"]');
        const count = String(cells.length);
        if (output.textContent !== count) output.textContent = count;
      }
    }
    ctx.restore();
  }

  function drawCursor(ctx) {
    if (activeMode !== 'paint' || !cursor) return;
    const tile = Game.tile;
    const x = cursor.x * tile;
    const y = cursor.y * tile;
    ctx.save();
    ctx.fillStyle = '#dbc49b';
    for (const dx of [1, tile - 2]) {
      for (const dy of [1, tile - 2]) {
        ctx.fillRect(x + dx, y + dy, dx < 2 ? 4 : -4, 1);
        ctx.fillRect(x + dx, y + dy, 1, dy < 2 ? 4 : -4);
      }
    }
    ctx.restore();
  }

  function paint(cell) {
    const cells = stroke.layers[stroke.layer];
    const at = cells.findIndex((other) => other.x === cell.x && other.y === cell.y);
    if (!stroke.brush) {
      if (at >= 0) {
        cells.splice(at, 1);
        stroke.changed = true;
      }
    } else if (at < 0) {
      cells.push({ ...cell, tile: stroke.brush });
      stroke.changed = true;
    } else if (cells[at].tile !== stroke.brush) {
      cells[at].tile = stroke.brush;
      stroke.changed = true;
    }
  }

  function paintThrough(cell) {
    let { x, y } = stroke.last ?? cell;
    const dx = Math.abs(cell.x - x);
    const dy = -Math.abs(cell.y - y);
    const stepX = x < cell.x ? 1 : -1;
    const stepY = y < cell.y ? 1 : -1;
    let error = dx + dy;
    for (;;) {
      paint({ x, y });
      if (x === cell.x && y === cell.y) break;
      const doubled = error * 2;
      if (doubled >= dy) { error += dy; x += stepX; }
      if (doubled <= dx) { error += dx; y += stepY; }
    }
    stroke.last = cell;
  }

  function finishStroke(save) {
    const current = stroke;
    stroke = null;
    if (!current) return;
    if (current.pointer != null && map.hasPointerCapture(current.pointer)) map.releasePointerCapture(current.pointer);
    if (save && current.changed) {
      const next = { ...editor.snapshot(), layers: normalizeLayers(current.layers) };
      const verb = current.brush ? 'Painted' : 'Erased';
      editor.commit(next, verb + ' tiles on layer ' + (current.layer + 1) + ' · ' + layersNames[current.layer] + '.');
    } else {
      editor.drawMap();
    }
  }

  function startStroke(cell, pointer = null) {
    stroke = { pointer, layer: activeLayer, brush, layers: normalizeLayers(editor.snapshot().layers), changed: false };
    paintThrough(cell);
  }

  function setCursor(cell) {
    cursor = cell;
    coordinateLabel.textContent = cursor ? 'Tile ' + cursor.x + ', ' + cursor.y : 'Tile —';
  }

  function reflectMode(mode) {
    if (mode !== activeMode) {
      finishStroke(false);
      cursor = null;
    }
    activeMode = mode;
    for (const button of layerButtons) {
      button.setAttribute('aria-pressed', String(mode === 'paint' && Number(button.dataset.layer) === activeLayer + 1));
    }
    if (mode === 'paint') layerLabel.textContent = 'Layer ' + (activeLayer + 1) + ' · ' + layersNames[activeLayer];
  }

  function chooseLayer(index) {
    if (!editor || index < 0 || index > 2) return;
    if (stroke) finishStroke(true);
    activeLayer = index;
    editor.setMode('paint');
    reflectMode('paint');
  }

  function chooseBrush(id) {
    if (stroke) finishStroke(true);
    brush = id !== 'erase' ? id : null;
    for (const button of palette.children) button.setAttribute('aria-pressed', String(button.dataset.tile === id));
    selectionText.textContent = brush ? tileNames[brush] : 'Erase active layer';
    if (activeMode !== 'paint') chooseLayer(activeLayer);
    editor.drawMap();
  }

  function populate() {
    for (const id of [...tiles.keys(), 'erase']) {
      const button = document.createElement('button');
      button.className = 'terrain-cell';
      button.type = 'button';
      button.dataset.tile = id;
      button.title = id === 'erase' ? 'Erase active layer' : tileNames[id];
      button.setAttribute('aria-label', button.title);
      button.setAttribute('aria-pressed', String(id === brush));
      if (id === 'erase') {
        const icon = document.createElement('span');
        icon.className = 'erase-icon';
        icon.setAttribute('aria-hidden', 'true');
        button.append(icon);
      } else {
        const mini = document.createElement('canvas');
        mini.width = mini.height = Game.tile;
        mini.setAttribute('aria-hidden', 'true');
        drawTile(mini.getContext('2d'), id, 0, 0);
        button.append(mini);
      }
      button.addEventListener('click', () => chooseBrush(id));
      palette.append(button);
    }
  }

  const keySteps = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] };

  function mount(hooks) {
    if (editor) return;
    editor = hooks;
    populate();
    for (const button of layerButtons) {
      button.disabled = false;
      button.addEventListener('click', () => chooseLayer(Number(button.dataset.layer) - 1));
    }
    document.querySelector('#map-tree').addEventListener('click', () => map.focus());
    map.addEventListener('pointerdown', (event) => {
      if (activeMode !== 'paint' || event.button !== 0 || stroke) return;
      const cell = editor.tileFromClient(event.clientX, event.clientY);
      if (!cell) return;
      event.preventDefault();
      map.focus({ preventScroll: true });
      map.setPointerCapture(event.pointerId);
      setCursor(cell);
      startStroke(cell, event.pointerId);
      editor.drawMap();
    });
    map.addEventListener('pointermove', (event) => {
      if (activeMode !== 'paint') return;
      const cell = editor.tileFromClient(event.clientX, event.clientY);
      if (!cell && !cursor) return;
      if (cell && cursor?.x === cell.x && cursor?.y === cell.y) return;
      setCursor(cell);
      if (cell && stroke?.pointer === event.pointerId) paintThrough(cell);
      editor.drawMap();
    });
    map.addEventListener('pointerup', (event) => {
      if (stroke?.pointer === event.pointerId) finishStroke(true);
    });
    map.addEventListener('pointercancel', (event) => {
      if (stroke?.pointer === event.pointerId) finishStroke(false);
    });
    map.addEventListener('lostpointercapture', (event) => {
      if (stroke?.pointer === event.pointerId) finishStroke(false);
    });
    map.addEventListener('pointerleave', () => {
      if (activeMode !== 'paint' || stroke) return;
      setCursor(null);
      editor.drawMap();
    });
    map.addEventListener('blur', () => {
      if (activeMode !== 'paint' || stroke) return;
      setCursor(null);
      editor.drawMap();
    });
    map.addEventListener('keydown', (event) => {
      if (activeMode !== 'paint' || stroke) return;
      const direction = keySteps[event.key];
      if (direction) {
        event.preventDefault();
        const from = cursor ?? editor.snapshot().start;
        const x = from.x + direction[0];
        const y = from.y + direction[1];
        setCursor(isTile(x, y) ? { x, y } : from);
        editor.drawMap();
      } else if (event.key === 'Enter' && cursor) {
        event.preventDefault();
        startStroke(cursor);
        finishStroke(true);
      }
    });
    window.addEventListener('keydown', (event) => {
      if (document.querySelector('dialog[open]')) return;
      const layer = ['F5', 'F6', 'F7'].indexOf(event.key);
      if (layer < 0 && event.key !== 'F8' && event.key !== 'F12') return;
      event.preventDefault();
      event.stopImmediatePropagation();
      if (layer >= 0) chooseLayer(layer);
      else if (event.key === 'F8') document.querySelector('#tool-events').click();
      else document.querySelector('#playtest-button').click();
    }, true);
    chooseLayer(0);
  }

  window.MakerWorkbench = { ready, normalizeLayers, drawLayers, drawCursor, reflectMode, mount };
})();
