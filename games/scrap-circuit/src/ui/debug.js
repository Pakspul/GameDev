// The handling panel (Show handling panel in the menu, or ?debug): a slider for every number in
// CONFIG.handling, changed live while you drive, so the feel can be tuned on a real phone. The numbers
// are not saved: copy the ones you like into src/config.js.
import { CONFIG } from "../config.js";

const RANGE = {
  steerRate: [1, 15, 0.5], turnRate: [1, 4, 0.05], turnSpeed: [2, 16, 0.5], gripTurn: [0.6, 2, 0.05], yawFollow: [2, 25, 0.5],
  brake: [8, 50, 1], reverse: [2, 15, 0.5], rolling: [0, 6, 0.25], drag: [0, 0.3, 0.01], scrub: [0, 2, 0.05],
  handbrakeGrip: [0.1, 1, 0.05], handbrakeTurn: [1, 2, 0.05], skidAt: [1, 8, 0.2],
};

export function handlingPanel(box) {
  box.replaceChildren();
  const H = CONFIG.handling, start = { ...H };
  for (const [k, [lo, hi, st]] of Object.entries(RANGE)) {
    if (!(k in H)) continue;
    const row = document.createElement("label");
    row.innerHTML = `<span>${k}</span><input type="range" min="${lo}" max="${hi}" step="${st}" value="${H[k]}"><b>${H[k]}</b>`;
    const input = row.querySelector("input"), out = row.querySelector("b");
    input.addEventListener("input", () => { H[k] = +input.value; out.textContent = input.value; out.classList.toggle("changed", H[k] !== start[k]); });
    box.append(row);
  }
  const copy = document.createElement("button");
  copy.type = "button"; copy.textContent = "Copy as config";
  copy.addEventListener("click", () => {
    const text = "handling: " + JSON.stringify(H).replace(/"(\w+)":/g, "$1: ").replace(/,/g, ", ");
    if (navigator.clipboard) navigator.clipboard.writeText(text).catch(() => {});
    copy.textContent = "Copied";
  });
  box.append(copy);
}
