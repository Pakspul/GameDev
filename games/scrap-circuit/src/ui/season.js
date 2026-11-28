// The season's screens, drawn into the game's own markup: the three races to choose from, the ranking,
// and the result of a race. Plain DOM; game.js decides when each shows.
import { CONFIG } from "../config.js";
import { track } from "../tracks/index.js";
import { outline } from "../render/minimap.js";
import { rivalById, PLAYER_ID } from "../season/rivals.js";
import { rivalNow, standings, prizeOf } from "../season/season.js";

const _t = (k, v) => I18n.t(k, v);
export const COIN = '<svg class="coin" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.5" fill="currentColor"/><path d="M12 6.5v11M9 9.2c0-1.3 1.3-2 3-2s3 .8 3 2c0 2.8-6 1.6-6 4.6 0 1.3 1.3 2.1 3 2.1s3-.8 3-2.1" fill="none" stroke="rgba(0,0,0,.55)" stroke-width="1.8" stroke-linecap="round"/></svg>';
export const fmt = (n) => Math.round(n).toLocaleString(I18n.lang);
export const money = (n) => `<span class="money">${COIN}${fmt(n)}</span>`;
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
export const ordinal = (n) => _t("ord", { n });

function el(tag, cls, html) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (html != null) e.innerHTML = html;
  return e;
}

/** A track's outline on a small canvas. */
export function trackCanvas(id, w = 220, h = 120) {
  const cv = el("canvas", "map");
  const dpr = Math.min(2, devicePixelRatio || 1);
  cv.width = w * dpr; cv.height = h * dpr;
  outline(cv.getContext("2d"), track(id), cv.width, cv.height, 10 * dpr, 5 * dpr, "rgba(240,232,214,0.85)");
  return cv;
}

/** The three races on offer today. */
export function drawOffers(box, { offers, season, onPick }) {
  box.replaceChildren();
  for (const o of offers) {
    const P = prizeOf(o.tier, season.n), tr = track(o.track);
    const card = el("article", `offer tier-${o.tier}`);
    card.append(el("header", null, `<span class="tier">${_t("tier." + o.tier)}</span><span>${_t("laps", { n: o.laps })}</span>`));
    const top = el("div", "top"), pic = el("div", "pic");
    pic.append(trackCanvas(o.track));
    top.append(pic, el("h3", null, esc(_t("track." + o.track)) + `<small>${esc(_t("theme." + tr.theme))}</small>`));
    card.append(top);
    const list = el("ul", "rivals");
    for (const id of o.rivals) {
      const r = rivalNow(id, season.n);
      list.append(el("li", id === "calloway" ? "champ" : null, `<i style="background:${r.color}"></i><span>${esc(r.name)}</span><small>${esc(_t("car." + r.cls))} · ${esc(_t("style." + r.style))}</small>`));
    }
    card.append(list);
    card.append(el("dl", "pay", `<div><dt>${_t("pay.win")}</dt><dd>${money(P.prize[0])}</dd></div><div><dt>${_t("pay.wreck")}</dt><dd>${money(P.wreck)}</dd></div><div><dt>${_t("pay.points")}</dt><dd>${CONFIG.placePoints[0] * P.points}</dd></div>`));
    const go = el("button", "go", _t(o.tier === "champion" ? "race.champ" : "race.go"));
    go.type = "button";
    go.addEventListener("click", () => onPick(o));
    card.append(go);
    box.append(card);
  }
}

/** The ranking: you and the fifteen rivals, best first. */
export function drawRanking(box, season, carOfYou) {
  box.replaceChildren();
  const list = standings(season), B = CONFIG.season.band;
  let rivalsSeen = 0;
  list.forEach((s, k) => {
    const me = s.id === PLAYER_ID;
    const r = me ? null : rivalNow(s.id, season.n);
    if (!me) rivalsSeen++;
    const band = me ? "" : rivalsSeen <= B ? "hard" : rivalsSeen <= B * 2 ? "medium" : "easy";
    const row = el("li", me ? "me" : `band-${band}`);
    row.innerHTML = `<b class="pos">${k + 1}</b><i style="background:${me ? "var(--you)" : r.color}"></i>` +
      `<span class="who">${esc(me ? _t("you") : r.name)}<small>${esc(_t("car." + (me ? carOfYou : r.cls)))}${me ? "" : " · " + esc(_t("style." + r.style))}${!me && season.grudges[s.id] === PLAYER_ID ? " · " + _t("grudgeYou") : ""}</small></span>` +
      `<b class="pts">${s.points}</b>`;
    box.append(row);
  });
}

/** After a race: the places, the money and the points. */
export function drawResults(box, { results, sum, mode, trackId, best, newBest, lapsOf }) {
  box.replaceChildren();
  const me = results.find((r) => r.player);
  const head = el("div", "res-head");
  const title = me.retired ? _t("res.retired") : me.wrecked ? _t("res.wrecked") : me.place === 1 ? _t("res.won") : _t("res.place", { p: ordinal(me.place) });
  head.innerHTML = `<span class="eyebrow">${esc(_t("track." + trackId))} · ${esc(lapsOf)}</span><h2 id="resultsTitle" class="${me.place === 1 && !me.wrecked ? "gold" : ""}">${esc(title)}</h2>`;
  box.append(head);
  const table = el("ol", "res-table");
  for (const r of results) {
    const who = r.player ? _t("you") : rivalById(r.id)?.name || r.name;
    const status = r.retired ? `<em class="bad">${_t("res.retired")}</em>` : r.wrecked ? `<em class="bad">${_t("res.out")}</em>` : r.finished ? fmtTime(r.time) : `<em>${_t("res.running")}</em>`;
    const pts = sum && sum.gained[r.id] != null ? `<b class="pts">+${sum.gained[r.id]}</b>` : "";
    table.append(el("li", r.player ? "me" : "", `<b class="pos">${r.place}</b><i style="background:${r.player ? "var(--you)" : r.color}"></i><span class="who">${esc(who)}${r.wrecks.length ? ` <small class="wrk">${"✖".repeat(r.wrecks.length)}</small>` : ""}</span><span class="st">${status}</span>${pts}`));
  }
  box.append(table);
  const extra = el("div", "res-extra");
  if (mode === "season" && sum) {
    extra.append(el("dl", "earn", [
      [_t("res.prize", { p: ordinal(sum.place) }), sum.wrecked ? `<em>${_t(sum.retired ? "res.noPrizeOut" : "res.noPrize")}</em>` : money(sum.prize)],
      [_t("res.wrecks", { n: sum.wrecks }), money(sum.wreckBonus)],
      [_t("res.pickups", { n: sum.pickups }), money(sum.cash)],
    ].map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join("") + `<div class="total"><dt>${_t("res.total")}</dt><dd>${money(sum.total)}</dd></div>`));
    const moved = sum.rankAfter < sum.rankBefore ? "up" : sum.rankAfter > sum.rankBefore ? "down" : "";
    extra.append(el("p", "rank " + moved, _t("res.rank", { a: sum.rankBefore, b: sum.rankAfter, p: sum.points })));
  }
  if (best) extra.append(el("p", "best" + (newBest ? " new" : ""), (newBest ? _t("res.newBest") : _t("res.best")) + " " + fmtTime(best)));
  box.append(extra);
}

export function fmtTime(t) {
  if (!t) return "–";
  const m = Math.floor(t / 60), s = t - m * 60;
  return `${m}:${s < 10 ? "0" : ""}${s.toFixed(2)}`;
}
