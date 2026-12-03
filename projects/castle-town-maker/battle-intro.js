(() => {
  'use strict';

  function ease(value) {
    const t = Math.max(0, Math.min(1, value));
    return t * t * (3 - 2 * t);
  }

  function sample(elapsed, duration, field, arena, player, enemy, heroAnchor, enemyAnchor) {
    const phase = elapsed / duration;
    const travel = ease(phase / .74);
    const scale = field.height / arena.height;
    const inset = (field.width - arena.width * scale) / 2;

    function move(start, end) {
      const fromX = (start.x - inset) / scale;
      const fromY = start.y / scale;
      const x = fromX + (end.x - fromX) * travel;
      const y = fromY + (end.y - fromY) * travel;
      return { arena: { x, y }, field: { x: inset + x * scale, y: y * scale } };
    }

    return { opacity: ease(phase), hero: move(player, heroAnchor), enemy: move(enemy, enemyAnchor) };
  }

  window.MakerBattleIntro = { sample };
})();
