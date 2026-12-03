/* Small deterministic player shared by the original plaza editor and capture. */
(() => {
  "use strict";

  const cols = 12;
  const rows = 9;
  const tile = 24;
  const width = cols * tile;
  const height = rows * tile;
  const playWidth = 384;
  const playHeight = height;
  const playOffset = (playWidth - width) / 2;
  const dialogueInset = 9;
  const dialogueWidth = playWidth - 2 * dialogueInset;
  const dialogueTextInset = 75;
  const dialogueTextWidth = dialogueWidth - dialogueTextInset - 14;
  const stepTime = 1 / 6;
  const letterTime = 1 / 30;
  const battleIntroTime = 24 / 30;
  const battleReadyTime = 10 / 30;
  const battleReadySounds = [["snd_impact", .70], ["snd_weaponpull_fast", .80]];
  const battleWidth = 640;
  const battleHeight = 480;
  const fieldSize = { width: playWidth, height: playHeight };
  const arenaSize = { width: battleWidth, height: battleHeight };
  const heroAnchor = { x: 110, y: 216 };
  const enemyAnchor = { x: 574, y: 170 };
  const battleCels = { "kris-idle": 6, "susie-enemy": 4 };
  const battleActions = ["spr_btfight-1", "spr_btact-0", "spr_btitem-0", "spr_btspare-0", "spr_btdefend-0"];
  const battleHud = [
    "bg_battleback1-0", "spr_headkris-0", "spr_bnamekris-0", "spr_hpname-0",
    "spr_tensionbar-0", "spr_tensionbar-1", "spr_tplogo-0", "spr_hpslash-0",
    "spr_numbersfontsmall-0", "spr_numbersfontsmall-9", ...battleActions
  ];
  const capture = new URLSearchParams(location.search).get("capture") === "1";
  const assets = new URL("assets/", document.baseURI);
  const dirs = { down: [0, 1], left: [-1, 0], right: [1, 0], up: [0, -1] };
  const opposite = { down: "up", up: "down", left: "right", right: "left" };
  const aliases = {
    arrowleft: "left", a: "left", left: "left",
    arrowright: "right", d: "right", right: "right",
    arrowup: "up", w: "up", up: "up",
    arrowdown: "down", s: "down", down: "down",
    z: "action", enter: "action", " ": "action", space: "action", spacebar: "action",
    x: "cancel", escape: "cancel"
  };
  const voices = {
    ralsei: { key: "snd_txtral", spacing: 1, level: 0.37 },
    susie: { key: "snd_txtsus", spacing: 2, level: 0.29 }
  };

  const art = new Map();
  const audioEvents = [];
  const subscribers = new Set();
  const held = new Map();
  let glyphs;
  let events = [];
  let layers = [];
  let player = { x: 6, y: 6, facing: "down" };
  let motion = null;
  let dialogue = null;
  let battle = null;
  let time = 0;
  let audioContext;
  let audioLoading;
  let audioSession = 0;
  let music;
  const audioBuffers = new Map();
  const activeVoices = new Set();

  function fetchImage(key, path) {
    const image = new Image();
    image.src = new URL(path, assets);
    return image.decode().then(() => art.set(key, image));
  }

  const ready = Promise.all([
    fetchImage("plaza", "test-plaza.png"),
    fetchImage("plazaLeft", "plaza-left.png"),
    fetchImage("plazaRight", "plaza-right.png"),
    fetchImage("font", "ui/fnt_main.png"),
    fetchImage("corner", "ui/spr_textbox_topleft-0.png"),
    fetchImage("horizontal", "ui/spr_textbox_top-0.png"),
    fetchImage("vertical", "ui/spr_textbox_left-0.png"),
    ...battleHud.map(key => fetchImage(key, `battle/${key}.png`)),
    ...Object.entries(battleCels).flatMap(([pose, count]) => Array.from({ length: count }, (_, index) => {
      const key = `${pose}-${index}`;
      return fetchImage(key, `battle/${key}.png`);
    })),
    fetch(new URL("ui/fnt_main-glyphs.json", assets)).then(response => {
      if (!response.ok) throw new Error("Could not load the game font metrics");
      return response.json();
    }).then(data => { glyphs = data; }),
    ...Object.keys(dirs).flatMap(direction => {
      const names = ["ralsei", "susie", "kris", "kris", "kris", "kris"];
      return names.map((who, index) => {
        const key = `${who}-${direction}-${Math.max(0, index - 2)}`;
        return fetchImage(key, `cast/${key}.png`);
      });
    }),
    ...Object.keys(voices).map(who => fetchImage(`${who}-face`, `cast/${who}-face.png`))
  ]);

  function walkable(x, y) {
    return Number.isInteger(x) && Number.isInteger(y) && x >= 1 && x <= 10 && y >= 3 && y <= 7;
  }

  function at(x, y) {
    return events.find(event => event.x === x && event.y === y);
  }

  function eventCommands(event) {
    const commands = Array.isArray(event.commands)
      ? event.commands : [{ type: "showText", text: event.dialogue }];
    return commands.flatMap(command => {
      if (command?.type === "battle" && command.enemy === "susie") {
        return [{ type: "battle", enemy: "susie" }];
      }
      if (command?.type !== "showText" || typeof command.text !== "string") return [];
      const text = command.text.trim().slice(0, 320);
      return text ? [{ type: "showText", text }] : [];
    });
  }

  function load(model = {}) {
    if (battle) stopAudio();
    const list = Array.isArray(model.events) ? model.events : [];
    events = [];
    for (const item of list) {
      if (!item) continue;
      const character = String(item.character ?? "").toLowerCase();
      const x = Number(item.x);
      const y = Number(item.y);
      if (!walkable(x, y) || !Object.hasOwn(voices, character) || at(x, y)) continue;
      events.push({
        id: String(item.id ?? events.length), character, x, y,
        facing: Object.hasOwn(dirs, item.facing) ? item.facing : "down",
        commands: eventCommands(item), trigger: item.trigger || "action"
      });
    }
    layers = window.MakerWorkbench?.normalizeLayers(model.layers) ?? [];
    const start = model.start ?? { x: 6, y: 6 };
    let x = Number(start.x);
    let y = Number(start.y);
    if (!walkable(x, y) || at(x, y)) {
      const available = [];
      for (let cy = 3; cy <= 7; cy++) {
        for (let cx = 1; cx <= 10; cx++) {
          if (!at(cx, cy)) available.push([cx, cy]);
        }
      }
      available.sort((a, b) => Math.abs(a[0] - 6) + Math.abs(a[1] - 6)
        - Math.abs(b[0] - 6) - Math.abs(b[1] - 6));
      [x, y] = available[0] ?? [6, 6];
    }
    player = { x, y, facing: "down" };
    time = 0;
    motion = null;
    dialogue = null;
    held.clear();
    audioEvents.length = 0;
    return state();
  }

  function step(direction, when) {
    player.facing = direction;
    const [dx, dy] = dirs[direction];
    const x = player.x + dx;
    const y = player.y + dy;
    if (!walkable(x, y) || at(x, y)) return false;
    motion = { x, y, starts: when, ends: when + stepTime };
    return true;
  }

  function glyphFor(char) {
    return glyphs?.[String(char.codePointAt(0))] ?? glyphs?.["63"];
  }

  function textWidth(text) {
    return [...text].reduce((sum, char) => sum + (glyphFor(char)?.shift ?? 7), 0);
  }

  function lineWrap(text) {
    const lines = [];
    for (const paragraph of text.split(/\r?\n/)) {
      let line = "";
      for (const word of paragraph.trim().split(/\s+/).filter(Boolean)) {
        const next = line ? `${line} ${word}` : word;
        if (textWidth(next) <= dialogueTextWidth) {
          line = next;
          continue;
        }
        if (line) lines.push(line);
        line = "";
        for (const char of word) {
          if (textWidth(line + char) > dialogueTextWidth) {
            lines.push(line);
            line = "";
          }
          line += char;
        }
      }
      lines.push(line);
    }
    return lines;
  }

  function emit(kind, details, when = time) {
    const cue = { kind, time: when, ...details };
    audioEvents.push(cue);
    for (const callback of subscribers) callback(cue);
    if (kind === "voice") playBuffer(cue.key, voices[cue.speaker].level);
  }

  function loadPage(index) {
    dialogue.index = index;
    dialogue.text = dialogue.pages[index].join("\n");
    dialogue.count = 0;
    dialogue.lastVoice = -Infinity;
    dialogue.starts = time;
    writeUntil(time);
  }

  function writeUntil(through) {
    if (!dialogue) return;
    const { event } = dialogue;
    const voice = voices[event.character];
    while (dialogue.count < dialogue.text.length) {
      const index = dialogue.count;
      const when = dialogue.starts + index * letterTime;
      if (when > through + 1e-8) break;
      const char = dialogue.text[index];
      dialogue.count++;
      if (/[A-Za-z0-9]/.test(char) && index - dialogue.lastVoice >= voice.spacing) {
        dialogue.lastVoice = index;
        emit("voice", { key: voice.key, speaker: event.character, eventId: event.id, char }, when);
      }
    }
  }

  function closeDialogue() {
    const { event, commandIndex } = dialogue;
    emit("line-close", { speaker: event.character, eventId: event.id, commandIndex });
    dialogue = null;
  }

  function startCommand(event, facing, commandIndex, previousDialogue = null) {
    const command = event.commands[commandIndex];
    if (command.type === "battle") {
      startBattle(command.enemy, event.id, commandIndex, previousDialogue);
      return;
    }
    const lines = lineWrap(command.text);
    const pages = [];
    for (let index = 0; index < lines.length; index += 3) pages.push(lines.slice(index, index + 3));
    dialogue = { event, pages, facing, commandIndex };
    emit("line-open", { speaker: event.character, eventId: event.id, commandIndex });
    loadPage(0);
  }

  function action() {
    if (battle) return;
    if (dialogue) {
      if (dialogue.count < dialogue.text.length) {
        dialogue.count = dialogue.text.length;
      } else if (dialogue.index + 1 < dialogue.pages.length) {
        loadPage(dialogue.index + 1);
      } else {
        const previousDialogue = dialogue;
        const { event, facing, commandIndex } = previousDialogue;
        closeDialogue();
        if (commandIndex + 1 < event.commands.length) startCommand(event, facing, commandIndex + 1, previousDialogue);
      }
      return;
    }
    if (motion) return;
    const [dx, dy] = dirs[player.facing];
    const event = at(player.x + dx, player.y + dy);
    if (!event || event.trigger !== "action" || !event.commands.length) return;
    startCommand(event, opposite[player.facing], 0);
  }

  function press(key) {
    const input = aliases[String(key).toLowerCase()];
    if (!input) return false;
    if (held.has(input)) return true;
    held.set(input, time + 0.30);
    if (input === "action") action();
    else if (input === "cancel" && dialogue) closeDialogue();
    else if (!battle && !dialogue && !motion && Object.hasOwn(dirs, input)) step(input, time);
    return true;
  }

  function release(key) {
    const input = aliases[String(key).toLowerCase()];
    if (!input) return false;
    held.delete(input);
    return true;
  }

  function heldDirection() {
    const keys = [...held.keys()];
    return keys.findLast(input => Object.hasOwn(dirs, input));
  }

  function update(dtSeconds) {
    if (!Number.isFinite(dtSeconds) || dtSeconds <= 0) return;
    const end = time + dtSeconds;
    if (battle) {
      time = end;
      const readyAt = battle.startedAt + battleReadyTime;
      const encounterAt = battle.startedAt + battleIntroTime;
      if (!battle.readySound && time + 1e-8 >= readyAt) {
        battle.readySound = true;
        const when = audioContext?.currentTime ?? 0;
        for (const [key, level] of battleReadySounds) {
          emit("battle-sfx", { key, level, enemy: battle.enemy, eventId: battle.eventId }, readyAt);
          playBuffer(key, level, false, when);
        }
      }
      if (battle.phase === "intro" && time + 1e-8 >= encounterAt) {
        battle.phase = "encounter";
        emit("battle-music", { key: "rude-buster", enemy: battle.enemy, eventId: battle.eventId }, encounterAt);
        music = playBuffer("rude-buster", .30, true);
      }
      return;
    }
    while (!dialogue) {
      if (motion) {
        if (motion.ends > end + 1e-8) break;
        time = motion.ends;
        player.x = motion.x;
        player.y = motion.y;
        emit("step", { x: player.x, y: player.y, facing: player.facing });
        motion = null;
      }
      const direction = heldDirection();
      if (!direction || held.get(direction) > end) break;
      const next = Math.max(time, held.get(direction));
      held.set(direction, next + 0.17);
      step(direction, next);
    }
    time = end;
    writeUntil(time);
  }

  function drawMap(ctx, { grid = false, layers: tiles, preview = false } = {}) {
    const plaza = art.get("plaza");
    if (!plaza) return;
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(plaza, 0, 0);
    window.MakerWorkbench?.drawLayers(ctx, tiles ?? [], { preview });
    if (grid) {
      const painting = grid === "paint";
      ctx.fillStyle = painting ? "rgba(225, 231, 244, .30)" : "rgba(183, 176, 203, .27)";
      for (let y = 1; y < rows; y++) {
        for (let x = 1; x < cols; x++) {
          if (!painting && (!walkable(x, y) || !walkable(x - 1, y)
            || !walkable(x, y - 1) || !walkable(x - 1, y - 1))) continue;
          const px = x * tile;
          const py = y * tile;
          ctx.fillRect(px - 1, py, 3, 1);
          ctx.fillRect(px, py - 1, 1, 1);
          ctx.fillRect(px, py + 1, 1, 1);
        }
      }
    }
    ctx.restore();
  }

  function drawActor(ctx, who, x, y, facing = "down", index = 0) {
    const cel = art.get(`${String(who).toLowerCase()}-${facing}-${index}`);
    if (!cel) return;
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    const px = Math.round(x * tile + (tile - cel.width) / 2);
    const py = Math.round((y + 1) * tile - cel.height - 3);
    ctx.drawImage(cel, px, py);
    ctx.restore();
  }

  function nativePiece(ctx, piece, x, y, w, h, flipX, flipY) {
    ctx.save();
    ctx.translate(x + (flipX ? w : 0), y + (flipY ? h : 0));
    ctx.scale(flipX ? -1 : 1, flipY ? -1 : 1);
    ctx.drawImage(art.get(piece), 0, 0, w, h);
    ctx.restore();
  }

  function write(ctx, text, x, y) {
    const font = art.get("font");
    for (const char of text) {
      const glyph = glyphFor(char);
      if (glyph && char !== " ") {
        ctx.drawImage(font, glyph.x, glyph.y, glyph.w, glyph.h, x + glyph.offset, y, glyph.w, glyph.h);
      }
      x += glyph?.shift ?? 7;
    }
  }

  function drawDialogue(ctx, dialogue) {
    const x = dialogueInset;
    const y = 144;
    const w = dialogueWidth;
    const h = 67;
    ctx.fillStyle = "#000";
    ctx.fillRect(x, y, w, h);
    nativePiece(ctx, "corner", x, y, 16, 16, false, false);
    nativePiece(ctx, "corner", x + w - 16, y, 16, 16, true, false);
    nativePiece(ctx, "corner", x, y + h - 16, 16, 16, false, true);
    nativePiece(ctx, "corner", x + w - 16, y + h - 16, 16, 16, true, true);
    nativePiece(ctx, "horizontal", x + 16, y, w - 32, 16, false, false);
    nativePiece(ctx, "horizontal", x + 16, y + h - 16, w - 32, 16, false, true);
    nativePiece(ctx, "vertical", x, y + 16, 16, h - 32, false, false);
    nativePiece(ctx, "vertical", x + w - 16, y + 16, 16, h - 32, true, false);
    const face = art.get(`${dialogue.event.character}-face`);
    const scale = Math.min(1, 46 / face.height, 47 / face.width);
    const fw = Math.round(face.width * scale);
    const fh = Math.round(face.height * scale);
    ctx.drawImage(face, x + Math.round((64 - fw) / 2), y + Math.round((h - fh) / 2), fw, fh);
    write(ctx, "*", x + 63, y + 13);
    dialogue.text.slice(0, dialogue.count).split("\n").forEach((line, index) => {
      write(ctx, line, x + dialogueTextInset, y + 13 + index * 15);
    });
  }

  function startBattle(enemy, eventId, commandIndex, previousDialogue) {
    battle = { enemy, eventId, commandIndex, previousDialogue, phase: "intro", startedAt: time };
    if (music) music.stop();
    music = null;
    emit("battle-intro", { enemy, eventId, commandIndex });
  }

  function drawBattleActor(ctx, pose, anchor, tick, hold) {
    const index = Math.floor(tick / hold) % battleCels[pose];
    const cel = art.get(`${pose}-${index}`);
    ctx.drawImage(cel, Math.round(anchor.x) - cel.width, Math.round(anchor.y) - cel.height * 2, cel.width * 2, cel.height * 2);
  }

  function drawBattleBack(ctx, tick) {
    ctx.fillStyle = "#08050c";
    ctx.fillRect(0, 0, battleWidth, battleHeight);
    const pattern = ctx.createPattern(art.get("bg_battleback1-0"), "repeat");
    const forward = Math.floor(tick / 2) % 50;
    const reverse = -(tick % 50);
    ctx.fillStyle = pattern;
    pattern.setTransform(new DOMMatrix().translate(forward, forward));
    ctx.globalAlpha = .38;
    ctx.fillRect(0, 0, battleWidth, 328);
    pattern.setTransform(new DOMMatrix().translate(reverse, reverse - 10));
    ctx.globalAlpha = .67;
    ctx.fillRect(0, 0, battleWidth, 328);
    ctx.globalAlpha = 1;
  }

  function drawKrisCard(ctx) {
    const x = 213;
    const y = 284;
    ctx.fillStyle = "#09060e";
    ctx.fillRect(x, y, 213, 76);
    ctx.fillStyle = "#45e1e7";
    ctx.fillRect(x, y, 213, 3);
    ctx.fillRect(x, y + 74, 213, 2);
    ctx.drawImage(art.get("spr_headkris-0"), x + 13, y + 9);
    ctx.drawImage(art.get("spr_bnamekris-0"), x + 51, y + 13);
    ctx.drawImage(art.get("spr_hpname-0"), x + 109, y + 25);
    ctx.drawImage(art.get("spr_numbersfontsmall-9"), x + 142, y + 10);
    ctx.drawImage(art.get("spr_numbersfontsmall-0"), x + 148, y + 10);
    ctx.drawImage(art.get("spr_hpslash-0"), x + 154, y + 8);
    ctx.drawImage(art.get("spr_numbersfontsmall-9"), x + 171, y + 10);
    ctx.drawImage(art.get("spr_numbersfontsmall-0"), x + 177, y + 10);
    ctx.fillRect(x + 128, y + 25, 75, 7);
    battleActions.forEach((key, index) => ctx.drawImage(art.get(key), x + 20 + index * 35, y + 40));
  }

  function drawBattle(ctx, entry) {
    const elapsed = Math.max(0, time - battle.startedAt - battleIntroTime);
    const tick = Math.floor(elapsed * 30 + 1e-8);
    const backdropTick = Math.floor((time - battle.startedAt) * 30 + 1e-8);
    drawBattleBack(ctx, backdropTick);
    drawBattleActor(ctx, "kris-idle", entry?.hero.arena ?? heroAnchor, tick, 5);
    drawBattleActor(ctx, "susie-enemy", entry?.enemy.arena ?? enemyAnchor, tick, 6);
    if (entry) return;

    ctx.globalAlpha = Math.min(tick / 8, 1);
    const tensionX = 38 - Math.max(0, 11 - tick) ** 2 / 2;
    const gaugeX = Math.round(tensionX);
    ctx.drawImage(art.get("spr_tensionbar-1"), gaugeX, 40);
    ctx.drawImage(art.get("spr_tensionbar-0"), gaugeX, 40);
    ctx.drawImage(art.get("spr_tplogo-0"), gaugeX - 28, 72);
    ctx.save();
    ctx.translate(gaugeX - 33, 128);
    ctx.scale(2, 2);
    write(ctx, "0%", 0, 0);
    ctx.restore();

    const slide = Math.max(0, 12 - tick);
    ctx.save();
    ctx.translate(0, Math.round(slide * slide * .86));
    ctx.fillStyle = "#000";
    ctx.fillRect(0, 328, battleWidth, 152);
    ctx.fillStyle = "#4d3b68";
    ctx.fillRect(0, 325, battleWidth, 3);
    drawKrisCard(ctx);
    ctx.fillStyle = "#4d3b68";
    ctx.fillRect(0, 363, battleWidth, 3);
    ctx.save();
    ctx.translate(45, 393);
    ctx.scale(2, 2);
    const flavor = "* Susie grips her axe.";
    write(ctx, flavor.slice(0, Math.max(0, tick - 6)), 0, 0);
    ctx.restore();
    ctx.restore();
  }

  function feet(anchor) {
    return { x: playOffset + (anchor.x + .5) * tile, y: (anchor.y + 1) * tile - 3 };
  }

  function tilePosition({ x, y }) {
    return { x: (x - playOffset) / tile - .5, y: (y + 3) / tile - 1 };
  }

  function drawField(ctx, entry, opponent) {
    const visibleDialogue = entry ? battle.previousDialogue : dialogue;
    ctx.save();
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(art.get("plazaLeft"), 0, 0);
    ctx.drawImage(art.get("plazaRight"), playOffset + width, 0);
    ctx.save();
    ctx.translate(playOffset, 0);
    drawMap(ctx, { layers });
    const elapsed = motion ? Math.max(0, Math.min(1, (time - motion.starts) / stepTime)) : 0;
    const actors = events.map(event => ({
      ...event, ...(event === opponent ? tilePosition(entry.enemy.field) : {}),
      facing: visibleDialogue?.event === event ? visibleDialogue.facing : event.facing, frame: 0
    }));
    actors.push({
      character: "kris", facing: player.facing, frame: motion ? [1, 2, 3, 0][Math.floor(elapsed * 4) % 4] : 0,
      x: motion ? player.x + (motion.x - player.x) * elapsed : player.x,
      y: motion ? player.y + (motion.y - player.y) * elapsed : player.y,
      ...(entry ? tilePosition(entry.hero.field) : {})
    });
    actors.sort((a, b) => a.y - b.y);
    for (const actor of actors) drawActor(ctx, actor.character, actor.x, actor.y, actor.facing, actor.frame);
    ctx.restore();
    if (visibleDialogue) drawDialogue(ctx, visibleDialogue);
    ctx.restore();
  }

  function draw(ctx, battleCtx) {
    const intro = battle?.phase === "intro";
    const opponent = intro && (events.find(event => event.id === battle.eventId && event.character === battle.enemy)
      ?? events.find(event => event.character === battle.enemy));
    const entry = intro ? window.MakerBattleIntro.sample(time - battle.startedAt, battleIntroTime, fieldSize, arenaSize,
      feet(player), feet(opponent ?? { x: Math.min(10, player.x + 2), y: player.y }), heroAnchor, enemyAnchor) : null;
    const opacity = battle ? entry?.opacity ?? 1 : 0;
    ctx.canvas.style.opacity = 1 - opacity;
    battleCtx.canvas.style.opacity = opacity;
    if (opacity < 1) drawField(ctx, entry, opponent);
    if (opacity > 0) {
      battleCtx.save();
      battleCtx.imageSmoothingEnabled = false;
      drawBattle(battleCtx, entry);
      battleCtx.restore();
    }
  }

  function state() {
    return {
      time,
      player: { ...player, moving: Boolean(motion) },
      battle: battle && {
        enemy: battle.enemy, phase: battle.phase, startedAt: battle.startedAt,
        elapsed: Math.max(0, time - battle.startedAt), eventId: battle.eventId
      },
      dialogue: dialogue && {
        eventId: dialogue.event.id,
        speaker: dialogue.event.character,
        text: dialogue.text,
        visible: dialogue.text.slice(0, dialogue.count),
        page: dialogue.index,
        commandIndex: dialogue.commandIndex,
        complete: dialogue.count === dialogue.text.length
      }
    };
  }

  async function unlockAudio() {
    if (capture || !window.AudioContext) return;
    const session = ++audioSession;
    audioContext ??= new AudioContext();
    await audioContext.resume();
    audioLoading ??= Promise.all([
      ["castletown", "castletown.ogg"],
      ["rude-buster", "rude-buster.mp3"],
      ...battleReadySounds.map(([key]) => [key, `${key}.wav`]),
      ...Object.values(voices).map(({ key }) => [key, `${key}.wav`])
    ].map(async ([key, file]) => {
      const response = await fetch(new URL(`audio/${file}`, assets));
      if (!response.ok) return;
      const buffer = await audioContext.decodeAudioData(await response.arrayBuffer());
      audioBuffers.set(key, buffer);
    }));
    await audioLoading;
    if (session !== audioSession) return;
    if (!music && !battle) music = playBuffer("castletown", .23, true);
    if (!music && battle?.phase === "encounter") music = playBuffer("rude-buster", .30, true);
  }

  function playBuffer(key, level, loop = false, when = 0) {
    const buffer = audioBuffers.get(key);
    if (!buffer || audioContext?.state !== "running") return null;
    const source = audioContext.createBufferSource();
    const gain = audioContext.createGain();
    source.buffer = buffer;
    source.loop = loop;
    gain.gain.value = level;
    source.connect(gain).connect(audioContext.destination);
    if (!loop) {
      activeVoices.add(source);
      source.addEventListener("ended", () => activeVoices.delete(source), { once: true });
    }
    source.start(when);
    return source;
  }

  function stopAudio() {
    audioSession++;
    if (battle) {
      emit("battle-stop", { enemy: battle.enemy, eventId: battle.eventId });
      battle = null;
    }
    for (const voice of activeVoices) voice.stop();
    activeVoices.clear();
    if (music) music.stop();
    music = null;
    if (audioContext?.state === "running") void audioContext.suspend();
  }

  window.MakerGame = {
    cols, rows, tile, width, height, playWidth, playHeight, battleWidth, battleHeight, ready, walkable, drawMap, drawActor, eventCommands, load, update, draw,
    press, release, state, audioEvents, unlockAudio, stopAudio,
    onAudioEvent(callback) {
      subscribers.add(callback);
      return () => subscribers.delete(callback);
    }
  };
})();
