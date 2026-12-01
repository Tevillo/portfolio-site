(function () {
  // "Favorites only" toggle: when on, hide everything whose path isn't inside a
  // directory named "favs". It works tile by tile, since a roll's favorites
  // lead its own grid; on /all it also hides the folders left with nothing to
  // show and relabels the tree to match. The choice is persisted so it survives navigation, mirroring
  // the collapse.js storage pattern.
  const STORAGE_KEY = 'portfolio-favs-only';
  const btn = document.querySelector('.favs-toggle');
  if (!btn) return;

  // A path qualifies if any component is exactly "favs" (case-insensitive),
  // which covers the favs folder itself and anything nested beneath it.
  function isFav(path) {
    if (!path) return false;
    return path.split('/').some((seg) => seg.toLowerCase() === 'favs');
  }

  // A tile's path is recovered from its anchor href (`/image/<rel>`), which is
  // the only place the photo's folder is encoded on the flat grid.
  function tilePath(tile) {
    const a = tile.querySelector('a[href]');
    if (!a) return '';
    let p;
    try { p = new URL(a.href, location.origin).pathname; }
    catch (e) { p = a.getAttribute('href') || ''; }
    p = p.replace(/^\/(?:image|thumb|download)\//, '');
    try { return decodeURIComponent(p); } catch (e) { return p; }
  }

  // Folder names that say what stage a scan is at rather than which roll it
  // is, so they never make a useful heading. Same idea as WORK_LABEL_DROP.
  const LABEL_SKIP = ['favs', 'positive', 'positives'];

  // True when `path` is `ancestor` or sits beneath it. The root folder has an
  // empty path and contains everything.
  function within(path, ancestor) {
    return ancestor === '' || path === ancestor || path.startsWith(ancestor + '/');
  }

  // The top level of the tree is always the year (or the root itself).
  function isTopLevel(path) {
    return !path.includes('/');
  }

  // The roll a favs grid belongs to: its path cut at the first stage folder,
  // so `2024/Downtown/positive/favs` belongs to `2024/Downtown`, and a folder
  // kept inside a favs folder (`2024/california/favs/PSD`) to `2024/california`.
  function rollPath(path) {
    const segs = path.split('/');
    const n = segs.findIndex((seg) => LABEL_SKIP.includes(seg.toLowerCase()));
    return n === -1 ? path : segs.slice(0, n).join('/');
  }

  // The folder a favs grid belongs to, named by its last segment that isn't in
  // LABEL_SKIP: `2025/belize-summer/positive/favs` reads as "belize-summer".
  function rollName(path) {
    const segs = path.split('/').filter((seg) => !LABEL_SKIP.includes(seg.toLowerCase()));
    return segs.length ? segs[segs.length - 1] : path;
  }

  const sections = Array.from(document.querySelectorAll('section.gallery[data-path]'));
  const treeNodes = Array.from(document.querySelectorAll('li.tree-node[data-path]'));

  // A roll's `favs/` is folded into the front of the roll's own grid, so
  // favorites are found tile by tile rather than by section path.
  const favTiles = new Map(sections.map((sec) => [
    sec,
    Array.from(sec.querySelectorAll('li.tile')).filter((tile) => isFav(tilePath(tile))),
  ]));
  const favSections = sections.filter((sec) => favTiles.get(sec).length > 0);

  // Each roll that has favorites, mapped to the first section holding them
  // (the one its tree row jumps to while filtering).
  const rollTargets = new Map();
  for (const sec of favSections) {
    const roll = rollPath(sec.dataset.path);
    if (!rollTargets.has(roll)) rollTargets.set(roll, sec);
  }
  const rolls = Array.from(rollTargets.keys());

  function hasFavBelow(path) {
    return favSections.some((sec) => within(sec.dataset.path, path));
  }

  // How many favorites sit under a folder, for the count badges.
  function favCount(path) {
    return favSections
      .filter((sec) => within(sec.dataset.path, path))
      .reduce((n, sec) => n + favTiles.get(sec).length, 0);
  }

  // Swap an element's text for `filtered` while the filter is on, restoring
  // what the server rendered when it goes off.
  function swapText(el, on, filtered) {
    if (!el) return;
    if (el.dataset.fullText === undefined) el.dataset.fullText = el.textContent;
    el.textContent = on ? filtered : el.dataset.fullText;
  }

  function apply(on) {
    // Filtered, the page is grouped by year alone: a year stays as long as a
    // favorite sits somewhere beneath it, and below that only the rolls with
    // favorites remain, each headed by its roll's name rather than its full
    // path and showing its favorites alone.
    sections.forEach((sec) => {
      const path = sec.dataset.path;
      const top = isTopLevel(path);
      const keep = top ? hasFavBelow(path) : favTiles.get(sec).length > 0;
      sec.classList.toggle('favs-hidden', on && !keep);
      if (!top) {
        swapText(sec.querySelector(':scope > h2 .section-label'), on && keep, rollName(path));
        swapText(sec.querySelector(':scope > h2 .section-count'), on && keep, `(${favCount(path)})`);
      }
    });
    // The tree mirrors that as year → roll: a row stays if it is a roll with
    // favorites or a folder on the way down to one. Stage folders below a roll
    // (`positive`) go, and the roll's row stands in for them — it becomes a
    // leaf that jumps to the section holding its favorites.
    treeNodes.forEach((node) => {
      const path = node.dataset.path;
      const keep = rolls.some((roll) => within(roll, path));
      node.classList.toggle('favs-hidden', on && !keep);

      if (node.dataset.fullTarget === undefined) node.dataset.fullTarget = node.dataset.target;
      const target = rollTargets.get(path);
      const leaf = on && !!target && !isTopLevel(path);
      node.classList.toggle('favs-leaf', leaf);
      node.dataset.target = leaf ? target.id : node.dataset.fullTarget;

      swapText(node.querySelector(':scope > .tree-row .tree-count'), on && keep, String(favCount(path)));
    });
    document.querySelectorAll('li.tile').forEach((tile) => {
      tile.classList.toggle('favs-hidden', on && !isFav(tilePath(tile)));
    });
    // The rule between a roll's favorites and the rest has nothing after it
    // once the rest is hidden.
    document.querySelectorAll('li.fav-divider').forEach((rule) => {
      rule.classList.toggle('favs-hidden', on);
    });
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    // collapse.js re-resolves which sections a folded ancestor hides, since a
    // folder hidden by this filter must not keep its favs grid folded away.
    document.dispatchEvent(new CustomEvent('favs:change'));
  }

  let on = false;
  try { on = localStorage.getItem(STORAGE_KEY) === '1'; } catch (e) { /* ignore */ }

  btn.addEventListener('click', () => {
    on = !on;
    try { localStorage.setItem(STORAGE_KEY, on ? '1' : '0'); } catch (e) { /* ignore */ }
    apply(on);
  });

  apply(on);
})();
