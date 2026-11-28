// The rivals, as data: name, colour, car, upgrade level, skill (0..1) and style. Listed in the order they
// stand at the start of a season (first is ranked 1). The champion isn't in the ranking: they wait for
// whoever reaches number one. Drivers are only ever names: they are never shown.
//
// Styles (src/config.js, ai.styles): clean drives the line and rarely shoots; bully rams and shoots at
// whoever is ahead; sneaky drops mines on the best line; grudge goes after whoever wrecked them last.
export const RIVALS = [
  { id: "crane",    name: "Hollis Crane",  color: "#e9e6dc", cls: "hornet", lv: 2, skill: 0.95, style: "clean" },
  { id: "okafor",   name: "Mags Okafor",   color: "#d8452f", cls: "brute",  lv: 0, skill: 0.92, style: "bully" },
  { id: "strand",   name: "Ivo Strand",    color: "#3fb8a8", cls: "hornet", lv: 1, skill: 0.9,  style: "sneaky" },
  { id: "tan",      name: "Rosa Tan",      color: "#f2c230", cls: "mule",   lv: 3, skill: 0.88, style: "grudge" },
  { id: "morrow",   name: "Dex Morrow",    color: "#8a5cd6", cls: "mule",   lv: 2, skill: 0.85, style: "bully" },
  { id: "petrov",   name: "Juno Petrov",   color: "#4f8fe0", cls: "mule",   lv: 1, skill: 0.8,  style: "clean" },
  { id: "mercer",   name: "Cal Mercer",    color: "#c97b3c", cls: "mule",   lv: 0, skill: 0.78, style: "bully" },
  { id: "abara",    name: "Lin Abara",     color: "#6cc24a", cls: "tincan", lv: 3, skill: 0.75, style: "sneaky" },
  { id: "varga",    name: "Ozzy Varga",    color: "#e05a8c", cls: "tincan", lv: 2, skill: 0.72, style: "grudge" },
  { id: "quill",    name: "Tess Quill",    color: "#9fb0c4", cls: "tincan", lv: 2, skill: 0.7,  style: "clean" },
  { id: "danner",   name: "Bo Danner",     color: "#a8402a", cls: "tincan", lv: 1, skill: 0.62, style: "bully" },
  { id: "rourke",   name: "Pip Rourke",    color: "#c9d04a", cls: "tincan", lv: 1, skill: 0.56, style: "sneaky" },
  { id: "halloran", name: "Wren Halloran", color: "#5aa0a8", cls: "tincan", lv: 0, skill: 0.5,  style: "clean" },
  { id: "kowal",    name: "Sid Kowal",     color: "#a77ad0", cls: "tincan", lv: 0, skill: 0.44, style: "grudge" },
  { id: "penny",    name: "Gus Penny",     color: "#8f8f6a", cls: "tincan", lv: 0, skill: 0.38, style: "clean" },
];

// Each new season every rival (and the champion) moves up one car class, keeping their upgrade level.
export const CHAMPION = { id: "calloway", name: "Rook Calloway", color: "#22232a", trim: "#e2b23a", cls: "brute", lv: 3, skill: 0.95, style: "bully", ram: true };

export const PLAYER_ID = "you";
export const PLAYER_COLOR = "#ff7a1a";

const ALL = Object.fromEntries([...RIVALS, CHAMPION].map((r) => [r.id, r]));
export const rivalById = (id) => ALL[id];
