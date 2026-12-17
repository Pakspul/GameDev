// Where each sprite is in atlas.webp, made by blender/gates/art.py (npm run gates:art). Do not edit.
// Pixels per cell: 160. Grey sprites (tinted in the game): block, gateB, gateL, gateR, gateT, ring.
export const PX = 160;
export const FRAME = 0.5;
export const SPRITES = {
  block: [0, 0, 480, 480],
  cornerBL: [854, 482, 99, 99],
  cornerBR: [0, 964, 99, 99],
  cornerTL: [652, 482, 99, 99],
  cornerTR: [753, 482, 99, 99],
  felt: [164, 482, 160, 160],
  frameB: [263, 964, 160, 80],
  frameL: [326, 482, 80, 160],
  frameR: [408, 482, 80, 160],
  frameT: [101, 964, 160, 80],
  gateB: [0, 1065, 480, 80],
  gateL: [0, 482, 80, 480],
  gateR: [82, 482, 80, 480],
  gateT: [425, 964, 480, 80],
  ring: [482, 0, 480, 480],
  stone: [490, 482, 160, 160],
};
