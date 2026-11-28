// How each kind of place looks: sky, ground, road, walls, kerbs, light, and which props stand around.
// (How much grip it gives is in src/tracks/build.js, SURFACE: that's a rule, not a look.)
export const THEMES = {
  scrapyard: {
    sky: "#a9b9bf", fog: [140, 330], ground: ["#6e5c46", "#5d4d3a"], road: "#4a4846", roadSpeck: "#5e5b57", line: "#d8d1bd",
    wall: ["#262626", "#3b3b3b"], wallTop: "#c2c2c2", kerb: ["#c23b2e", "#ece6d8"],
    hemi: ["#dfe8ee", "#5a4a38", 1.6], sun: ["#fff1d8", 2.2],
    props: { heap: 68, tyres: 52, barrel: 44, crate: 24 }, far: { heap: 60, crane: 5 },
  },
  docks: {
    sky: "#b3cad8", fog: [150, 360], ground: ["#7f858a", "#73797e"], road: "#3e4347", roadSpeck: "#50565b", line: "#e6e2d2",
    wall: ["#b9b8ae", "#d8b23f"], wallTop: "#d6d5cc", kerb: ["#d8b23f", "#2b2b2b"],
    hemi: ["#e2edf4", "#5d6670", 1.6], sun: ["#ffffff", 2.1],
    props: { container: 80, bollard: 52, crate: 36, barrel: 24 }, far: { stack: 51, crane: 6 },
  },
  desert: {
    sky: "#efd3a6", fog: [160, 380], ground: ["#d8b07a", "#c99f69"], road: "#8a7158", roadSpeck: "#9c8266", line: "#f3ead5",
    wall: ["#a9673b", "#c98a55"], wallTop: "#e0b88c", kerb: ["#d9622b", "#f3ead5"],
    hemi: ["#fff4e0", "#9a7550", 1.7], sun: ["#fff0d0", 2.4],
    props: { cactus: 72, rock: 60, tyres: 20, barrel: 20 }, far: { mesa: 21, cactus: 45 },
  },
  city: {
    sky: "#0d1322", fog: [90, 260], ground: ["#20242c", "#1a1e25"], road: "#24272d", roadSpeck: "#2f333a", line: "#e9d47a",
    wall: ["#3a404c", "#2c313b"], wallTop: "#ff3fa4", kerb: ["#d63b4c", "#d9dbe2"],
    hemi: ["#5a6c9a", "#14161c", 1.1], sun: ["#9fb4ff", 0.9],
    props: { lamp: 68, crate: 20, barrel: 20 }, far: { building: 105 },
  },
  factory: {
    sky: "#9aa2a8", fog: [130, 320], ground: ["#5d6267", "#53585d"], road: "#393b3e", roadSpeck: "#47494c", line: "#e8e3d4",
    wall: ["#d6ad25", "#232323"], wallTop: "#d6ad25", kerb: ["#d6ad25", "#232323"],
    hemi: ["#dde3e8", "#4b4f54", 1.5], sun: ["#fff6e6", 2.0],
    props: { crate: 60, barrel: 60, pipe: 28, tank: 20 }, far: { chimney: 15, tank: 21, shed: 24 },
  },
  ice: {
    sky: "#d4e6f0", fog: [140, 340], ground: ["#eef4f7", "#dde8ee"], road: "#a7c3d1", roadSpeck: "#c8dde7", line: "#ffffff",
    wall: ["#f4f8fb", "#d8e4ec"], wallTop: "#ffffff", kerb: ["#3a78c2", "#ffffff"],
    hemi: ["#f0f8ff", "#8fa9b8", 1.7], sun: ["#ffffff", 2.0],
    props: { pine: 92, snowbank: 60, rock: 24 }, far: { pine: 180 },
  },
};
