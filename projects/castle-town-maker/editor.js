'use strict';

(() => {
  const $ = (selector) => document.querySelector(selector);
  const $$ = (selector) => Array.from(document.querySelectorAll(selector));
  const Game = window.MakerGame;
  const Workbench = window.MakerWorkbench;
  const params = new URLSearchParams(window.location.search);
  const captureMode = params.get('capture') === '1';
  const storageKey = 'deltarune-maker:castle-town:v1';
  const names = { ralsei: 'Ralsei', susie: 'Susie' };
  const greetings = { ralsei: 'Oh! I like this spot, Kris.', susie: 'Hey, Kris.' };
  const directions = ['down', 'left', 'right', 'up'];
  const map = $('#map-canvas');
  const mapCtx = map.getContext('2d');
  const gameCtx = $('#playtest-canvas').getContext('2d');
  const battleCanvas = document.createElement('canvas');
  battleCanvas.id = 'playtest-battle-canvas';
  battleCanvas.width = Game.battleWidth;
  battleCanvas.height = Game.battleHeight;
  battleCanvas.setAttribute('aria-hidden', 'true');
  gameCtx.canvas.after(battleCanvas);
  const battleCtx = battleCanvas.getContext('2d');
  const eventDialog = $('#event-dialog');
  const graphicDialog = $('#graphic-dialog');
  const commandDialog = $('#insert-command-dialog');
  const messageDialog = $('#message-dialog');
  const playtestWindow = $('#playtest-window');
  const messageInput = $('#message-input');
  const clone = (value) => structuredClone(value);

  let project = { name: 'Castle Town', start: { x: 6, y: 6 }, events: [], layers: [[], [], []] };
  let undo = [];
  let redo = [];
  let ready = false;
  let mode = 'events';
  let grid = false;
  let paletteChoice = null;
  let selection = null;
  let cursor = null;
  let hoverTile = null;
  let eventDraft = null;
  let eventDrag = null;
  let skipDragClick = false;
  let graphicDraft = null;
  let commandIndex = null;
  let messageIndex = null;
  let animationFrame = 0;
  let lastTime = 0;
  const heldKeys = new Map();
  const keyCaps = $$('.playtest-key kbd[data-play-key]');
  const playKey = {
    arrowup: 'up', arrowdown: 'down', arrowleft: 'left', arrowright: 'right',
    w: 'up', s: 'down', a: 'left', d: 'right',
    z: 'action', enter: 'action', ' ': 'action', space: 'action', spacebar: 'action',
  };

  function status(message) {
    $('#status').textContent = message;
  }

  function sameTile(a, b) {
    return a !== null && b !== null && a.x === b.x && a.y === b.y;
  }

  function tileIsValid(x, y) {
    return Number.isInteger(x) && Number.isInteger(y) && x >= 0 && y >= 0
      && x < (Game?.cols ?? 12) && y < (Game?.rows ?? 9);
  }

  function eventNumber(events) {
    let number = 1;
    while (events.some(event => event.number === number)) number++;
    return number;
  }

  function labelNumber(number) {
    return String(number).padStart(3, '0');
  }

  function newEventId(x, y, events) {
    const base = 'event-' + x + '-' + y;
    let id = base;
    let suffix = 2;
    while (events.some(event => event.id === id)) id = base + '-' + suffix++;
    return id;
  }

  function normalize(data) {
    if (!data || typeof data !== 'object' || !Array.isArray(data.events) || !data.start) return null;
    if (!tileIsValid(data.start.x, data.start.y) || !Game.walkable(data.start.x, data.start.y)) return null;
    const events = [];
    for (const item of data.events) {
      if (!item || !Object.hasOwn(names, item.character) || !tileIsValid(item.x, item.y)
        || !Game.walkable(item.x, item.y) || sameTile(item, data.start)
        || events.some((other) => sameTile(other, item))) continue;
      const number = Number.isInteger(item.number) && item.number > 0
        && !events.some(event => event.number === item.number) ? item.number : eventNumber(events);
      const id = typeof item.id === 'string' && item.id.trim() && !events.some(event => event.id === item.id)
        ? item.id : newEventId(item.x, item.y, events);
      const commands = Game.eventCommands(item);
      events.push({
        id,
        number,
        name: String(item.name ?? '').trim().slice(0, 24) || 'EV' + labelNumber(number),
        character: item.character,
        facing: directions.includes(item.facing) ? item.facing : 'down',
        x: item.x,
        y: item.y,
        trigger: 'action',
        commands,
        dialogue: commands.find(command => command.type === 'showText')?.text ?? '',
      });
    }
    return {
      name: 'Castle Town', start: { x: data.start.x, y: data.start.y }, events,
      layers: Workbench?.normalizeLayers(data.layers) ?? [[], [], []],
    };
  }

  function loadSaved() {
    try {
      return normalize(JSON.parse(localStorage.getItem(storageKey)));
    } catch {
      return null;
    }
  }

  function persist(message) {
    try {
      localStorage.setItem(storageKey, JSON.stringify(project));
      $('#save-status').textContent = 'Saved locally';
      if (message) status(message);
    } catch {
      $('#save-status').textContent = 'Session only';
      status('This browser could not save the map locally.');
    }
  }

  function snapshot() {
    return clone(project);
  }

  function changeProject(next, message) {
    undo.push(snapshot());
    if (undo.length > 64) undo.shift();
    redo = [];
    project = next;
    refresh();
    persist(message);
  }

  function restoreHistory(from, to, message) {
    if (!from.length) return;
    finishEventDrag();
    to.push(snapshot());
    project = from.pop();
    selection = null;
    refresh();
    persist(message);
  }

  function eventAt(x, y) {
    return project.events.find((event) => event.x === x && event.y === y);
  }

  function setCoordinate(tile) {
    $('#coordinates').textContent = tile
      ? (sameTile(tile, project.start) ? 'Start ' : 'Tile ') + tile.x + ', ' + tile.y
      : 'Tile —';
  }

  function footprint(ctx, tile, color) {
    const size = Game.tile;
    const x = tile.x * size + size / 2;
    const y = (tile.y + 1) * size - 2;
    ctx.fillStyle = color;
    ctx.fillRect(x - 7, y, 4, 1);
    ctx.fillRect(x - 7, y + 1, 1, 1);
    ctx.fillRect(x + 3, y, 4, 1);
    ctx.fillRect(x + 6, y + 1, 1, 1);
  }

  function brushTile() {
    const tile = hoverTile ?? (map === document.activeElement ? cursor : null);
    if (!tile || !Game.walkable(tile.x, tile.y) || sameTile(tile, project.start)) return null;
    return tile;
  }

  function drawEventDragGrid(ctx, drag) {
    const size = Game.tile;
    ctx.save();
    ctx.strokeStyle = 'rgba(167, 189, 217, .42)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let y = 0; y < Game.rows; y++) {
      for (let x = 0; x < Game.cols; x++) {
        if (!Game.walkable(x, y)) continue;
        const px = x * size + .5;
        const py = y * size + .5;
        ctx.moveTo(px + size, py);
        ctx.lineTo(px, py);
        ctx.lineTo(px, py + size);
        if (!Game.walkable(x + 1, y)) {
          ctx.moveTo(px + size, py);
          ctx.lineTo(px + size, py + size);
        }
        if (!Game.walkable(x, y + 1)) {
          ctx.moveTo(px, py + size);
          ctx.lineTo(px + size, py + size);
        }
      }
    }
    ctx.stroke();

    if (!drag.placing) {
      const originX = drag.source.x * size;
      const originY = drag.source.y * size;
      ctx.fillStyle = 'rgba(225, 195, 143, .11)';
      ctx.fillRect(originX + 1, originY + 1, size - 1, size - 1);
      ctx.strokeStyle = '#e7cca1';
      ctx.setLineDash([3, 2]);
      ctx.strokeRect(originX + 2.5, originY + 2.5, size - 5, size - 5);
      ctx.setLineDash([]);
    }

    if (drag.target) {
      const x = drag.target.x * size;
      const y = drag.target.y * size;
      const valid = canDropEvent(drag.target, drag.source);
      const edge = valid ? '#d4edff' : '#ffa7a2';
      ctx.fillStyle = valid ? 'rgba(132, 192, 235, .26)' : 'rgba(224, 88, 90, .35)';
      ctx.fillRect(x + 1, y + 1, size - 1, size - 1);
      ctx.fillStyle = edge;
      for (const dx of [1, size - 1]) {
        for (const dy of [1, size - 1]) {
          ctx.fillRect(x + dx, y + dy, dx === 1 ? 6 : -6, 1);
          ctx.fillRect(x + dx, y + dy, 1, dy === 1 ? 6 : -6);
        }
      }
      if (!valid) {
        ctx.strokeStyle = edge;
        ctx.beginPath();
        ctx.moveTo(x + 5.5, y + 5.5);
        ctx.lineTo(x + size - 5.5, y + size - 5.5);
        ctx.moveTo(x + size - 5.5, y + 5.5);
        ctx.lineTo(x + 5.5, y + size - 5.5);
        ctx.stroke();
      }
      const coordinate = (valid ? '' : '× ') + drag.target.x + ', ' + drag.target.y;
      ctx.font = '600 9px system-ui, sans-serif';
      ctx.textBaseline = 'top';
      const w = Math.ceil(ctx.measureText(coordinate).width) + 8;
      const labelX = Math.max(1, Math.min(Game.width - w - 1, Math.round(x + (size - w) / 2)));
      const labelY = y + size + 3 < Game.height - 13 ? y + size + 3 : y - 15;
      ctx.fillStyle = '#1d2937';
      ctx.fillRect(labelX, labelY, w, 12);
      ctx.fillStyle = edge;
      ctx.fillText(coordinate, labelX + 4, labelY + 1);
    }
    ctx.restore();
  }

  function drawMap() {
    if (!ready) return;
    mapCtx.imageSmoothingEnabled = false;
    const editing = mode === 'events';
    const moving = editing && eventDrag?.active ? eventDrag : null;
    const active = editing && !eventDraft && !moving ? brushTile() : null;
    const occupied = active ? eventAt(active.x, active.y) : null;
    const actors = project.events.filter(actor => actor.id !== moving?.source.id);
    if (editing) actors.push({ ...project.start, character: 'kris' });
    if (active && !occupied && paletteChoice) actors.push({ ...active, character: paletteChoice, preview: true });
    Game.drawMap(mapCtx, { grid: !moving && grid && mode !== 'view' ? mode : false, layers: project.layers, preview: true });
    if (moving) drawEventDragGrid(mapCtx, moving);
    if (editing) {
      footprint(mapCtx, project.start, 'rgba(145, 171, 198, .7)');
      if (selection && !moving) {
        footprint(mapCtx, selection, '#ccb6e6');
      }
      if (active && (occupied || paletteChoice || map === document.activeElement) && !sameTile(active, selection)) {
        footprint(mapCtx, active, occupied ? '#a99bbb' : '#c9b58b');
      }
    }
    actors.sort((a, b) => a.y - b.y);
    for (const actor of actors) {
      mapCtx.save();
      if (actor.preview) mapCtx.globalAlpha = .46;
      Game.drawActor(mapCtx, actor.character, actor.x, actor.y, actor.facing);
      mapCtx.restore();
    }
    if (moving && (!moving.placing || moving.target)) {
      mapCtx.save();
      const valid = canDropEvent(moving.target, moving.source);
      mapCtx.globalAlpha = valid ? .95 : .57;
      const position = valid ? moving.target : moving;
      Game.drawActor(mapCtx, moving.source.character, position.x, position.y, moving.source.facing);
      mapCtx.restore();
    }
    if (mode === 'paint') Workbench?.drawCursor(mapCtx);
  }

  function drawPortrait(canvas, character, facing = 'down') {
    if (!ready) return;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    if (!character) return;
    ctx.imageSmoothingEnabled = false;
    ctx.save();
    ctx.translate(Math.floor((canvas.width - Game.tile) / 2), canvas.height - Game.tile);
    Game.drawActor(ctx, character, 0, 0, facing);
    ctx.restore();
  }

  function refreshEvents() {
    const list = $('#event-tree');
    list.replaceChildren();
    const sortedEvents = [...project.events].sort((a, b) => a.y - b.y || a.x - b.x);
    $('#event-count').textContent = sortedEvents.length;
    if (!sortedEvents.length) {
      const empty = document.createElement('li');
      empty.className = 'empty-events';
      empty.textContent = 'No events placed yet.';
      list.append(empty);
    }
    for (const event of sortedEvents) {
      const li = document.createElement('li');
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'event-link';
      button.classList.toggle('selected', sameTile(selection, event));
      button.dataset.eventId = event.id;
      button.title = 'Double-click to edit ' + event.name;
      const name = document.createElement('span');
      name.textContent = event.name;
      const loc = document.createElement('span');
      loc.textContent = event.x + ', ' + event.y;
      button.append(name, loc);
      button.addEventListener('click', () => selectEvent(event));
      button.addEventListener('dblclick', () => openEvent(event.x, event.y));
      button.addEventListener('keydown', (input) => {
        if (input.key === 'Enter') {
          input.preventDefault();
          openEvent(event.x, event.y);
        }
      });
      li.append(button);
      list.append(li);
    }
  }

  function refresh() {
    for (const item of $$('[data-action=save], [data-action=export], [data-action=play]')) item.disabled = !ready;
    for (const item of $$('[data-action=undo]')) item.disabled = !undo.length;
    for (const item of $$('[data-action=redo]')) item.disabled = !redo.length;
    for (const item of $$('[data-action=delete]')) item.disabled = !selection || !eventAt(selection.x, selection.y);
    $('#character-palette').hidden = !ready || mode !== 'events';
    for (const item of $$('.palette-sprite')) {
      item.setAttribute('aria-pressed', String(item.dataset.sprite === paletteChoice));
    }
    refreshEvents();
    drawMap();
  }

  function selectEvent(event) {
    selection = { x: event.x, y: event.y };
    cursor = selection;
    setCoordinate(cursor);
    for (const item of $$('.event-link')) item.classList.toggle('selected', item.dataset.eventId === event.id);
    for (const item of $$('[data-action=delete]')) item.disabled = false;
    drawMap();
    status(event.name + ' selected. Drag to move or double-click to edit.');
  }

  function eventTitle() {
    $('#event-dialog-title').textContent = 'Edit Event · ID:' + labelNumber(eventDraft.number);
  }

  function reflectCommandSelection() {
    const selected = eventDraft.commands[commandIndex];
    for (const row of $$('#command-rows .command-row')) {
      row.setAttribute('aria-pressed', String(Number(row.dataset.commandIndex) === commandIndex));
    }
    $('#command-insert').classList.toggle('selected', commandIndex === null);
    $('#command-hint').textContent = !selected
      ? 'Double-click the blank row to insert.'
      : selected.type === 'showText' ? 'Double-click the selected text to edit.' : 'Starts a battle after the preceding text.';
    $('#edit-message-button').textContent = commandIndex === null ? 'Insert…' : 'Edit…';
    $('#edit-message-button').disabled = selected?.type === 'battle';
    $('#command-battle-susie').disabled = !canAddSusieBattle();
    $('#remove-command-button').disabled = commandIndex === null;
  }

  function renderCommand() {
    const firstText = eventDraft.commands.findIndex(command => command.type === 'showText');
    $('#command-rows').replaceChildren(...eventDraft.commands.map((command, index) => {
      const battle = command.type === 'battle';
      const row = document.createElement('button');
      row.type = 'button';
      row.className = 'command-row';
      row.dataset.commandIndex = index;
      row.dataset.commandType = command.type;
      const prefix = document.createElement('span');
      prefix.className = 'command-prefix';
      prefix.textContent = battle ? 'Battle Processing: ' : '@>Text:';
      const preview = document.createElement('span');
      preview.className = 'command-text';
      preview.textContent = battle ? names[command.enemy] : command.text;
      if (index === firstText) {
        row.id = 'command-show-text';
        preview.id = 'command-preview';
      }
      row.append(prefix, preview);
      return row;
    }));
    reflectCommandSelection();
  }

  function renderGraphic() {
    const { character, facing } = eventDraft;
    $('#event-graphic-description').textContent = character ? names[character] : 'Choose…';
    drawPortrait($('#event-preview'), character, facing);
  }

  function chooseGraphic() {
    if (!eventDraft || graphicDialog.open) return;
    graphicDraft = eventDraft.character;
    $('#graphic-facing').value = eventDraft.facing;
    reflectGraphicChoice();
    graphicDialog.showModal();
    $$('.graphic-choice')[0].focus();
  }

  function reflectGraphicChoice() {
    for (const button of $$('.graphic-choice')) {
      button.setAttribute('aria-pressed', String(button.dataset.graphic === graphicDraft));
    }
    $('#graphic-ok').disabled = !graphicDraft;
  }

  function acceptGraphic() {
    if (!eventDraft || !graphicDraft) return;
    eventDraft.character = graphicDraft;
    eventDraft.facing = $('#graphic-facing').value;
    graphicDialog.close();
    $('#event-problem').textContent = '';
    renderGraphic();
  }

  function createEvent(x, y, character, text = '') {
    const number = eventNumber(project.events);
    return {
      id: newEventId(x, y, project.events), number, name: 'EV' + labelNumber(number),
      character, facing: 'down', x, y, trigger: 'action',
      commands: text ? [{ type: 'showText', text }] : [], dialogue: text,
    };
  }

  function openEvent(x, y) {
    if (!ready || mode !== 'events' || eventDialog.open || !tileIsValid(x, y)) return false;
    const existing = eventAt(x, y);
    if (!Game.walkable(x, y) || sameTile({ x, y }, project.start)) {
      status('Place character events on a walkable tile away from the start.');
      return false;
    }
    eventDraft = existing ? clone(existing) : createEvent(x, y, paletteChoice);
    commandIndex = null;
    selection = { x, y };
    cursor = selection;
    setCoordinate(selection);
    refresh();
    eventTitle();
    $('#event-name').value = eventDraft.name;
    $('#event-location').textContent = 'Castle Town · Tile ' + x + ', ' + y;
    $('#event-delete').disabled = !existing;
    $('#event-problem').textContent = '';
    renderGraphic();
    renderCommand();
    eventDialog.showModal();
    $('#event-name').focus();
    return true;
  }

  function editMessage(index) {
    if (!eventDraft || messageDialog.open) return;
    messageIndex = index;
    messageInput.value = index === null ? '' : eventDraft.commands[index].text;
    updateMessageCount();
    messageDialog.showModal();
    messageInput.focus();
  }

  function insertCommand() {
    if (!eventDraft || commandDialog.open || messageDialog.open) return;
    commandDialog.showModal();
    $('#insert-show-text').focus();
  }

  function openCommand() {
    if (!eventDraft) return;
    if (commandIndex === null) insertCommand();
    else if (eventDraft.commands[commandIndex]?.type === 'showText') editMessage(commandIndex);
  }

  function updateMessageCount() {
    messageInput.setCustomValidity('');
    $('#message-count').textContent = messageInput.value.length + ' / ' + messageInput.maxLength;
  }

  function acceptMessage() {
    if (!eventDraft || !messageDialog.open) return;
    const text = messageInput.value.trim();
    if (!text) {
      messageInput.setCustomValidity('Enter text for this command.');
      messageInput.reportValidity();
      return;
    }
    const item = { type: 'showText', text };
    if (messageIndex === null) {
      const battleIndex = eventDraft.commands.findIndex(command => command.type === 'battle');
      commandIndex = battleIndex < 0 ? eventDraft.commands.length : battleIndex;
      eventDraft.commands.splice(commandIndex, 0, item);
    } else {
      commandIndex = messageIndex;
      eventDraft.commands[commandIndex] = item;
    }
    renderCommand();
    messageDialog.close();
    $(`[data-command-index="${commandIndex}"]`).focus();
  }

  function canAddSusieBattle() {
    const commands = eventDraft?.commands ?? [];
    return commands.some(command => command.type === 'showText')
      && !commands.some(command => command.type === 'battle' && command.enemy === 'susie');
  }

  function addSusieBattle() {
    if (!canAddSusieBattle()) return;
    commandIndex = eventDraft.commands.length;
    eventDraft.commands.push({ type: 'battle', enemy: 'susie' });
    renderCommand();
    $(`[data-command-index="${commandIndex}"]`).focus();
  }

  function removeCommand() {
    if (!eventDraft || commandIndex === null) return;
    eventDraft.commands.splice(commandIndex, 1);
    commandIndex = null;
    renderCommand();
    $('#command-insert').focus();
  }

  function saveEvent() {
    if (!eventDraft || !eventDialog.open) return;
    if (!eventDraft.character) {
      $('#event-problem').textContent = 'Choose a character graphic for this event.';
      $('#event-graphic-preview').focus();
      return;
    }
    eventDraft.name = $('#event-name').value.trim() || 'EV' + labelNumber(eventDraft.number);
    eventDraft.dialogue = eventDraft.commands.find(command => command.type === 'showText')?.text ?? '';
    const next = snapshot();
    const existing = next.events.findIndex((item) => sameTile(item, eventDraft));
    if (existing < 0) next.events.push(clone(eventDraft));
    else next.events[existing] = clone(eventDraft);
    const label = eventDraft.name;
    eventDialog.close();
    eventDraft = null;
    changeProject(next, label + ' event saved.');
    map.focus();
  }

  function deleteSelected() {
    if (!selection) return;
    const item = eventAt(selection.x, selection.y);
    if (!item) return;
    const next = snapshot();
    next.events = next.events.filter((event) => event.id !== item.id);
    selection = null;
    if (eventDialog.open) eventDialog.close();
    changeProject(next, item.name + ' event removed. Undo restores it.');
  }

  function tileFromClient(clientX, clientY) {
    const rect = map.getBoundingClientRect();
    const x = Math.floor((clientX - rect.left) * Game.cols / rect.width);
    const y = Math.floor((clientY - rect.top) * Game.rows / rect.height);
    return tileIsValid(x, y) ? { x, y } : null;
  }

  function tileClient(x, y) {
    if (!tileIsValid(x, y)) throw new RangeError('Tile outside Castle Town');
    const rect = map.getBoundingClientRect();
    return {
      x: rect.left + (x + .5) * rect.width / Game.cols,
      y: rect.top + (y + .5) * rect.height / Game.rows,
    };
  }

  function canDropEvent(tile, source) {
    if (!tile || !Game.walkable(tile.x, tile.y) || sameTile(tile, project.start)) return false;
    const occupant = eventAt(tile.x, tile.y);
    return !occupant || occupant.id === source?.id;
  }

  function placeCharacter(tile, character) {
    if (!canDropEvent(tile)) {
      status('Choose an empty walkable tile for ' + names[character] + '.');
      return;
    }
    const next = snapshot();
    next.events.push(createEvent(tile.x, tile.y, character, greetings[character]));
    paletteChoice = null;
    cursor = selection = tile;
    hoverTile = null;
    setCoordinate(tile);
    changeProject(next, names[character] + ' placed at ' + tile.x + ', ' + tile.y + '.');
  }

  function beginEventDrag(event, character = null) {
    if (!ready || mode !== 'events' || eventDrag || event.button !== 0) return;
    const tile = character ? null : tileFromClient(event.clientX, event.clientY);
    const source = character ? { character, name: names[character], facing: 'down' }
      : tile && eventAt(tile.x, tile.y);
    if (!source) return;
    eventDrag = {
      source, pointer: event.pointerId, startX: event.clientX, startY: event.clientY,
      x: source.x, y: source.y, target: tile, active: false, placing: Boolean(character), owner: event.currentTarget,
    };
    event.currentTarget.setPointerCapture(event.pointerId);
  }

  function dropTile(event, placing) {
    if (placing && document.elementFromPoint(event.clientX, event.clientY) !== map) return null;
    return tileFromClient(event.clientX, event.clientY);
  }

  function updateEventDrag(event) {
    const drag = eventDrag;
    if (!drag || drag.pointer !== event.pointerId) return false;
    const dx = event.clientX - drag.startX;
    const dy = event.clientY - drag.startY;
    const first = !drag.active;
    if (first && Math.hypot(dx, dy) < 5) return false;
    const rect = map.getBoundingClientRect();
    const target = dropTile(event, drag.placing);
    if (first) {
      drag.active = true;
      map.dataset.eventDragging = 'true';
      if (!drag.placing) {
        selection = { x: drag.source.x, y: drag.source.y };
        refreshEvents();
      }
    }
    if (first || !sameTile(drag.target, target)) {
      setCoordinate(target);
      if (canDropEvent(target, drag.source)) {
        const instruction = drag.placing ? 'Place ' + drag.source.name + ' at ' : 'Move ' + drag.source.name + ' to ';
        status(instruction + target.x + ', ' + target.y + '.');
      } else {
        status('Choose an empty walkable tile for ' + drag.source.name + '.');
      }
    }
    if (drag.placing) {
      drag.x = (event.clientX - rect.left) * Game.cols / rect.width - .5;
      drag.y = (event.clientY - rect.top) * Game.rows / rect.height - .5;
    } else {
      drag.x = drag.source.x + dx * Game.cols / rect.width;
      drag.y = drag.source.y + dy * Game.rows / rect.height;
    }
    drag.target = target;
    event.preventDefault();
    drawMap();
    return true;
  }

  function finishEventDrag(event, commit = false) {
    const drag = eventDrag;
    if (!drag || (event && event.pointerId !== drag.pointer)) return;
    eventDrag = null;
    delete map.dataset.eventDragging;
    if (drag.owner.hasPointerCapture(drag.pointer)) drag.owner.releasePointerCapture(drag.pointer);
    if (!drag.active) return;
    if (commit) {
      skipDragClick = true;
      window.setTimeout(() => { skipDragClick = false; }, 0);
    }
    const target = commit ? dropTile(event, drag.placing) : null;
    if (drag.placing) {
      if (canDropEvent(target)) {
        placeCharacter(target, drag.source.character);
      } else {
        hoverTile = null;
        setCoordinate(cursor);
        status('Placement canceled. Choose an empty walkable tile.');
        drawMap();
      }
      return;
    }
    if (canDropEvent(target, drag.source) && !sameTile(target, drag.source)) {
      const next = snapshot();
      const moved = next.events.find(item => item.id === drag.source.id);
      if (moved) {
        moved.x = target.x;
        moved.y = target.y;
        cursor = selection = target;
        hoverTile = null;
        setCoordinate(target);
        changeProject(next, moved.name + ' moved to ' + target.x + ', ' + target.y + '.');
        return;
      }
    }
    cursor = selection = { x: drag.source.x, y: drag.source.y };
    hoverTile = null;
    setCoordinate(cursor);
    status('Move canceled. ' + drag.source.name + ' is still at ' + cursor.x + ', ' + cursor.y + '.');
    drawMap();
  }

  function setMode(next) {
    if (next !== mode) finishEventDrag();
    mode = next;
    hoverTile = null;
    map.dataset.mode = mode;
    $('#map-mode-label').textContent = { events: 'Event layer', paint: 'Tile layer', view: 'Map preview' }[mode];
    $('#tool-events')?.setAttribute('aria-pressed', String(mode === 'events'));
    $('#tool-view')?.setAttribute('aria-pressed', String(mode === 'view'));
    $('#character-palette').hidden = !ready || mode !== 'events';
    Workbench?.reflectMode(mode);
    syncGrid();
    setCoordinate(mode === 'events' ? cursor : null);
    drawMap();
    status({
      events: 'Drag a character onto the map, or double-click a tile to edit.',
      paint: 'Select a palette tile and paint on the map.',
      view: 'Map preview. Select Events to return to editing.',
    }[mode]);
  }

  function syncGrid() {
    const toolbar = $('#tool-grid');
    const menuItem = $('#menu-grid');
    const enabled = mode === 'events' || mode === 'paint';
    const shown = enabled && grid;
    toolbar.setAttribute('aria-pressed', String(shown));
    menuItem.setAttribute('aria-pressed', String(shown));
    toolbar.disabled = menuItem.disabled = !enabled;
    toolbar.title = mode === 'paint' ? 'Toggle tile grid' : 'Toggle floor guides';
    menuItem.textContent = (shown ? 'Hide ' : 'Show ') + (mode === 'paint' ? 'Tile Grid' : 'Floor Guides');
  }

  function toggleGrid() {
    if (mode === 'view') return;
    grid = !grid;
    syncGrid();
    drawMap();
  }

  function tick(dt = 0) {
    if (!playtestWindow.open || !ready) return;
    if (!Number.isFinite(dt) || dt < 0) throw new RangeError('Advance by a non-negative time in seconds');
    Game.update(dt);
    playtestWindow.classList.toggle('is-battle', Boolean(Game.state().battle));
    Game.draw(gameCtx, battleCtx);
  }

  function step(time) {
    if (!playtestWindow.open) return;
    const dt = lastTime ? Math.min(.05, (time - lastTime) / 1000) : 0;
    lastTime = time;
    tick(dt);
    animationFrame = window.requestAnimationFrame(step);
  }

  function playtest() {
    if (!ready || playtestWindow.open || eventDialog.open) return;
    finishEventDrag();
    window.cancelAnimationFrame(animationFrame);
    Game.load(snapshot());
    if (!captureMode) Game.unlockAudio?.()?.catch(() => {});
    playtestWindow.showModal();
    $('#playtest-canvas').focus();
    tick(0);
    lastTime = 0;
    if (!captureMode) animationFrame = window.requestAnimationFrame(step);
    status('Playtest running. Esc or F12 returns to the editor.');
  }

  function releaseKeys() {
    if (!ready) return;
    for (const key of heldKeys.values()) Game.release(key);
    heldKeys.clear();
    redrawKeyCaps();
  }

  function redrawKeyCaps() {
    const directions = new Set(Array.from(heldKeys.values(), key => playKey[key.toLowerCase()]));
    for (const cap of keyCaps) cap.classList.toggle('is-pressed', directions.has(cap.dataset.playKey));
  }

  function stopPlaytest() {
    if (!playtestWindow.open) return;
    window.cancelAnimationFrame(animationFrame);
    lastTime = 0;
    releaseKeys();
    Game.stopAudio?.();
    playtestWindow.close();
    playtestWindow.classList.remove('is-battle');
    $('#playtest-button').focus();
    status('Returned to the Castle Town editor.');
  }

  function exportMap() {
    const url = URL.createObjectURL(new Blob([JSON.stringify(snapshot(), null, 2) + '\n'],
      { type: 'application/json' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'castle-town.json';
    link.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    status('Exported Castle Town as a JSON map.');
  }

  const actions = {
    save: () => persist('Castle Town saved in this browser.'),
    export: exportMap,
    undo: () => restoreHistory(undo, redo, 'Undid the last map change.'),
    redo: () => restoreHistory(redo, undo, 'Redid the last map change.'),
    delete: deleteSelected,
    'mode-events': () => setMode('events'),
    'mode-view': () => setMode('view'),
    grid: toggleGrid,
    play: playtest,
    help: () => $('#help-dialog').showModal(),
  };

  function closeMenus(except = null) {
    for (const menu of $$('.menu')) if (menu !== except) menu.open = false;
  }

  document.addEventListener('click', (event) => {
    const action = event.target.closest('[data-action]');
    if (action && !action.disabled) {
      closeMenus();
      actions[action.dataset.action]?.();
      return;
    }
    if (!event.target.closest('.menu')) closeMenus();
    const closer = event.target.closest('[data-close]');
    if (!closer) return;
    const dialog = document.getElementById(closer.dataset.close);
    if (dialog === playtestWindow) stopPlaytest();
    else if (dialog.open) dialog.close();
  });

  for (const summary of $$('.menu summary')) {
    summary.addEventListener('click', () => closeMenus(summary.parentElement));
  }
  for (const button of $$('.palette-sprite')) {
    button.addEventListener('click', () => {
      if (!ready || mode !== 'events' || skipDragClick) return;
      paletteChoice = paletteChoice === button.dataset.sprite ? null : button.dataset.sprite;
      refresh();
      status(paletteChoice ? 'Choose an empty walkable tile for ' + names[paletteChoice] + '.' : 'Character placement cleared.');
    });
    button.addEventListener('pointerdown', (event) => beginEventDrag(event, button.dataset.sprite));
    button.addEventListener('pointermove', updateEventDrag);
    button.addEventListener('pointerup', (event) => finishEventDrag(event, true));
    button.addEventListener('pointercancel', (event) => finishEventDrag(event));
    button.addEventListener('lostpointercapture', (event) => finishEventDrag(event));
  }

  map.addEventListener('pointerdown', beginEventDrag);
  map.addEventListener('pointerup', event => finishEventDrag(event, true));
  map.addEventListener('pointercancel', event => finishEventDrag(event));
  map.addEventListener('lostpointercapture', event => finishEventDrag(event));
  map.addEventListener('pointermove', (event) => {
    if (!ready || mode !== 'events') return;
    if (updateEventDrag(event)) return;
    const next = tileFromClient(event.clientX, event.clientY);
    if (sameTile(hoverTile, next)) return;
    hoverTile = next;
    setCoordinate(hoverTile);
    drawMap();
  });
  map.addEventListener('pointerleave', () => {
    hoverTile = null;
    setCoordinate(cursor);
    drawMap();
  });
  map.addEventListener('click', (event) => {
    if (!ready || mode !== 'events' || skipDragClick) return;
    const tile = tileFromClient(event.clientX, event.clientY);
    if (!tile) return;
    cursor = tile;
    const existing = eventAt(tile.x, tile.y);
    if (existing) selectEvent(existing);
    else if (paletteChoice) placeCharacter(tile, paletteChoice);
    else {
      selection = tile;
      setCoordinate(tile);
      refresh();
    }
  });
  map.addEventListener('dblclick', (event) => {
    if (!ready || mode !== 'events' || skipDragClick) return;
    const tile = tileFromClient(event.clientX, event.clientY);
    if (tile) openEvent(tile.x, tile.y);
  });
  map.addEventListener('focus', drawMap);
  map.addEventListener('blur', drawMap);
  map.addEventListener('keydown', (event) => {
    if (!ready || mode !== 'events') return;
    const shifts = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] };
    if (shifts[event.key]) {
      event.preventDefault();
      const [dx, dy] = shifts[event.key];
      cursor = cursor ?? clone(project.start);
      const next = { x: cursor.x + dx, y: cursor.y + dy };
      if (tileIsValid(next.x, next.y)) cursor = next;
      hoverTile = null;
      setCoordinate(cursor);
      drawMap();
    } else if (event.key === 'Enter' && cursor) {
      event.preventDefault();
      if (paletteChoice && !eventAt(cursor.x, cursor.y)) placeCharacter(cursor, paletteChoice);
      else openEvent(cursor.x, cursor.y);
    }
  });

  $('#event-graphic-preview').addEventListener('dblclick', chooseGraphic);
  $('#event-graphic-preview').addEventListener('keydown', (event) => {
    if (event.key !== 'Enter' && event.key !== ' ') return;
    event.preventDefault();
    chooseGraphic();
  });
  for (const button of $$('.graphic-choice')) {
    button.addEventListener('click', () => {
      graphicDraft = button.dataset.graphic;
      reflectGraphicChoice();
    });
  }
  $('#graphic-ok').addEventListener('click', acceptGraphic);
  function chooseCommandRow(target) {
    const row = target.closest('.command-row');
    commandIndex = row?.dataset.commandIndex !== undefined ? Number(row.dataset.commandIndex) : null;
    reflectCommandSelection();
  }
  $('#command-list').addEventListener('click', event => chooseCommandRow(event.target));
  $('#command-list').addEventListener('dblclick', event => {
    chooseCommandRow(event.target);
    openCommand();
  });
  $('#command-list').addEventListener('keydown', (event) => {
    if (event.key === 'Delete') {
      event.preventDefault();
      removeCommand();
    } else if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      chooseCommandRow(event.target);
      openCommand();
    }
  });
  $('#insert-show-text').addEventListener('click', () => {
    commandDialog.close();
    editMessage(null);
  });
  $('#edit-message-button').addEventListener('click', openCommand);
  $('#command-battle-susie').addEventListener('click', addSusieBattle);
  $('#remove-command-button').addEventListener('click', removeCommand);
  $('#message-ok').addEventListener('click', acceptMessage);
  messageInput.addEventListener('input', updateMessageCount);
  messageInput.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
      event.preventDefault();
      acceptMessage();
    }
  });
  $('#event-ok').addEventListener('click', saveEvent);
  $('#event-delete').addEventListener('click', deleteSelected);
  eventDialog.addEventListener('close', () => {
    if (!eventDialog.open) {
      eventDraft = null;
      drawMap();
    }
  });
  $('#exit-playtest').addEventListener('click', stopPlaytest);
  playtestWindow.addEventListener('cancel', (event) => {
    event.preventDefault();
    stopPlaytest();
  });

  window.addEventListener('keydown', (event) => {
    if (playtestWindow.open) {
      const physical = event.code || event.key;
      if (event.key === 'Escape' || event.key === 'F12') {
        event.preventDefault();
        stopPlaytest();
      } else if (!heldKeys.has(physical) && Game.press(event.key)) {
        event.preventDefault();
        heldKeys.set(physical, event.key);
        redrawKeyCaps();
      } else if (heldKeys.has(physical)) {
        event.preventDefault();
      }
      return;
    }
    if (document.querySelector('dialog[open]')) return;
    const modifier = event.ctrlKey || event.metaKey;
    const key = event.key.toLowerCase();
    if (modifier && key === 's') {
      event.preventDefault();
      actions.save();
    } else if (modifier && (key === 'z' || key === 'y')) {
      event.preventDefault();
      if (key === 'y' || event.shiftKey) actions.redo();
      else actions.undo();
    } else if (key === 'delete') {
      event.preventDefault();
      deleteSelected();
    } else if (key === 'escape') {
      finishEventDrag();
      closeMenus();
      if (paletteChoice) {
        paletteChoice = null;
        refresh();
      }
    }
  });
  window.addEventListener('keyup', (event) => {
    const physical = event.code || event.key;
    const key = heldKeys.get(physical);
    if (!heldKeys.delete(physical)) return;
    event.preventDefault();
    const released = playKey[key.toLowerCase()];
    if (!released || !Array.from(heldKeys.values()).some(other => playKey[other.toLowerCase()] === released)) {
      Game.release(key);
    }
    redrawKeyCaps();
  });
  window.addEventListener('blur', releaseKeys);
  window.addEventListener('blur', () => finishEventDrag());

  window.MakerEditor = { snapshot, tileClient, tick, playtest, stopPlaytest, openEvent, setMode, captureMode };
  refresh();

  async function boot() {
    if (!Game) throw new Error('Game module missing');
    await Promise.all([Game.ready, Workbench?.ready]);
    const saved = loadSaved();
    const preset = params.get('demo') === '1' && params.get('starter') !== '1' ? 'demo' : 'starter';
    if (saved) {
      project = saved;
      $('#save-status').textContent = 'Saved locally';
    } else {
      const response = await fetch('./' + preset + '-map.json');
      if (response.ok) {
        const map = normalize(await response.json());
        if (map) {
          project = map;
          const label = preset === 'starter' ? 'Starter map' : 'Demo map';
          $('#save-status').textContent = label;
          status(label + ' loaded. Edit an event or choose Playtest.');
        }
      }
    }
    ready = true;
    $('#map-loading').hidden = true;
    $('#playtest-button').disabled = false;
    for (const item of $$('.palette-sprite')) drawPortrait(item.querySelector('canvas'), item.dataset.sprite);
    for (const button of $$('.graphic-choice')) {
      const ctx = button.querySelector('canvas').getContext('2d');
      directions.forEach((direction, index) => {
        Game.drawActor(ctx, button.dataset.graphic, (index * 32 + 4) / Game.tile, 1, direction);
      });
    }
    Workbench?.mount({ snapshot, commit: changeProject, setMode, drawMap, tileFromClient });
    refresh();
  }

  boot().catch((error) => {
    $('#map-loading').textContent = 'Castle Town could not start.';
    status(error.message);
  });
})();
