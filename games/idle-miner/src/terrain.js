// Idle Miner: the ground on screen, as tiles of one height map (docs/IDLE-MINER.md, "The ground on screen").
//
// The renderer paints heights and colours into one grid (H, COL), point for point on the simulation's grid of
// depths. The ground is cut into square tiles; only the tiles on screen are drawn, and a tile copies from the grid
// only where it changed. A tile far away (small on screen) uses every 2nd, 4th or 8th point of the grid: the
// coarsest whose step is still at most PX pixels on screen, so zoomed in you always see full detail. Skirts hang
// down from every tile's edge so no gap shows where two tiles of different detail meet.
const TILE = 128;          // grid cells along a tile's side (64 m with the 0.5 m grid)
const LEVELS = 4;          // levels of detail: every 1st, 2nd, 4th or 8th grid point
const PX = 4;              // the coarsest level whose step is at most this many CSS pixels on screen is used
const SKIRT = 0.3;         // skirts reach this far below the lowest ground along their edge

/** Grid offsets along a tile's side for a step: 0, s, 2s, … and always the far end. */
function samples(n, s) {
  const out = [];
  for (let k = 0; k < n; k += s) out.push(k);
  out.push(n);
  return out;
}

export class Terrain {
  constructor(scene, material) {
    this.scene = scene;
    this.mat = material;
    this.tiles = [];
    this.index = new Map();      // shared index buffers, by "cols,rows"
    this.frustum = new THREE.Frustum();
    this.m4 = new THREE.Matrix4();
    this.stats = { tiles: 0, shown: 0, levels: [0, 0, 0, 0], built: 0 };
  }

  /** A grid of nx × nz points, `cell` metres apart, from (x0, z0). Heights and colours start empty. */
  setup(x0, z0, nx, nz, cell) {
    this.dispose();
    Object.assign(this, { x0, z0, nx, nz, cell });
    this.H = new Float32Array(nx * nz);
    this.COL = new Uint8Array(nx * nz * 3);
    for (let tj = 0; tj < nz - 1; tj += TILE) for (let ti = 0; ti < nx - 1; ti += TILE) {
      const mesh = new THREE.Mesh(new THREE.BufferGeometry(), this.mat);
      mesh.receiveShadow = true;
      mesh.frustumCulled = false;      // done here per tile, with the tile's real height
      mesh.matrixAutoUpdate = false;
      mesh.visible = false;
      this.scene.add(mesh);
      this.tiles.push({ i0: ti, j0: tj, w: Math.min(TILE, nx - 1 - ti), h: Math.min(TILE, nz - 1 - tj), mesh, level: -1, geos: [], box: new THREE.Box3(), stale: true });
    }
    this.stats.tiles = this.tiles.length;
    this.lowest = 0;
  }

  dispose() {
    for (const t of this.tiles) {
      this.scene.remove(t.mesh);
      for (const g of t.geos) if (g) g.geo.dispose();
    }
    this.tiles = [];
  }

  /** Grid points i0..i1 × j0..j1 (inclusive) changed: the tiles over them copy them again when next drawn. */
  changed(i0, i1, j0, j1) {
    const m = 1 << (LEVELS - 1);       // a coarse vertex's normal and skirt look this far
    for (const t of this.tiles) {
      if (i1 < t.i0 - m || i0 > t.i0 + t.w + m || j1 < t.j0 - m || j0 > t.j0 + t.h + m) continue;
      const box = [i0 - t.i0, i1 - t.i0, j0 - t.j0, j1 - t.j0];
      for (const g of t.geos) {
        if (!g || g.all) continue;
        const d = g.dirty;
        g.dirty = d ? [Math.min(d[0], box[0]), Math.max(d[1], box[1]), Math.min(d[2], box[2]), Math.max(d[3], box[3])] : box;
      }
      t.stale = true;
    }
  }

  /** Everything changed (a whole repaint). */
  changedAll() {
    for (const t of this.tiles) { t.stale = true; for (const g of t.geos) if (g) g.all = true; }
  }

  /** Choose which tiles to draw and at what detail; bring the ones drawn up to date. Once a frame. */
  update(camera, cssHeight) {
    this.m4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    this.frustum.setFromProjectionMatrix(this.m4);
    const k = this.cell * cssHeight / (2 * Math.tan(camera.fov * Math.PI / 360));   // CSS pixels a cell at 1 m
    const st = this.stats;
    st.shown = 0; st.levels.fill(0); st.built = 0;
    let low = 0;
    for (const t of this.tiles) {
      if (t.stale) this.bounds(t);
      low = Math.min(low, t.box.min.y);
      if (!this.frustum.intersectsBox(t.box)) { t.mesh.visible = false; continue; }
      const px = k / Math.max(1, t.box.distanceToPoint(camera.position));
      let want = 0;
      while (want < LEVELS - 1 && (2 << want) * px <= PX) want++;
      // Coarser only with a margin, so a tile at the threshold doesn't flip back and forth.
      if (t.level >= 0 && want > t.level && (1 << want) * px > PX * 0.8) want = t.level;
      const g = this.geo(t, want);
      if (t.level !== want) {
        const old = t.level;
        t.mesh.geometry = g.geo;
        t.level = want;
        // Keep this level and the one before (zooming back is cheap); the rest go.
        t.geos.forEach((o, L) => { if (o && L !== want && L !== old) { o.geo.dispose(); t.geos[L] = null; } });
      }
      t.mesh.visible = true;
      st.shown++; st.levels[want]++;
    }
    this.lowest = low;
  }

  /** A tile's box, from the heights under it. */
  bounds(t) {
    const H = this.H, nx = this.nx;
    let lo = Infinity, hi = -Infinity;
    for (let j = t.j0; j <= t.j0 + t.h; j++) {
      const row = j * nx;
      for (let i = t.i0; i <= t.i0 + t.w; i++) { const y = H[row + i]; if (y < lo) lo = y; if (y > hi) hi = y; }
    }
    const c = this.cell;
    t.box.min.set(this.x0 + t.i0 * c, lo - SKIRT - 0.5, this.z0 + t.j0 * c);
    t.box.max.set(this.x0 + (t.i0 + t.w) * c, hi + 0.5, this.z0 + (t.j0 + t.h) * c);
    t.stale = false;
  }

  /** The tile's geometry at a level, up to date. */
  geo(t, L) {
    let g = t.geos[L];
    if (!g) {
      const s = 1 << L, xs = samples(t.w, s), zs = samples(t.h, s), cols = xs.length, rows = zs.length, c = this.cell;
      const ring = [];                 // the edge, clockwise seen from above: the skirt hangs from it
      for (let i = 0; i < cols - 1; i++) ring.push(i);
      for (let j = 0; j < rows - 1; j++) ring.push(j * cols + cols - 1);
      for (let i = cols - 1; i > 0; i--) ring.push((rows - 1) * cols + i);
      for (let j = rows - 1; j > 0; j--) ring.push(j * cols);
      const n = cols * rows + ring.length;
      const pos = new Float32Array(n * 3), uv = new Float32Array(n * 2);
      const put = (v, i, j) => {
        const x = this.x0 + (t.i0 + xs[i]) * c, z = this.z0 + (t.j0 + zs[j]) * c;
        pos[v * 3] = x; pos[v * 3 + 2] = z; uv[v * 2] = x / 4; uv[v * 2 + 1] = z / 4;
      };
      for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) put(j * cols + i, i, j);
      ring.forEach((v, r) => put(cols * rows + r, v % cols, Math.floor(v / cols)));
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      geo.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(n * 3), 3));
      geo.setAttribute("color", new THREE.BufferAttribute(new Uint8Array(n * 3), 3, true));
      geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
      geo.setIndex(this.indexFor(cols, rows, ring));
      g = t.geos[L] = { geo, s, xs, zs, cols, rows, ring, all: true, dirty: null };
    }
    if (g.all || g.dirty) { this.fill(t, g); this.stats.built++; }
    return g;
  }

  /** Triangles for a grid of cols × rows with a skirt round it (shared by every tile of that size). */
  indexFor(cols, rows, ring) {
    const key = cols + "," + rows;
    let idx = this.index.get(key);
    if (idx) return idx;
    const n = ring.length, base = cols * rows, a = new Uint16Array((cols - 1) * (rows - 1) * 6 + n * 12);
    let p = 0;
    for (let j = 0; j < rows - 1; j++) for (let i = 0; i < cols - 1; i++) {
      const v = j * cols + i, r = v + 1, d = v + cols, dr = d + 1;
      a[p++] = v; a[p++] = d; a[p++] = r; a[p++] = r; a[p++] = d; a[p++] = dr;
    }
    // The skirt, both faces (it is seen from either side through a crack).
    for (let r = 0; r < n; r++) {
      const v0 = ring[r], v1 = ring[(r + 1) % n], s0 = base + r, s1 = base + (r + 1) % n;
      a[p++] = v0; a[p++] = v1; a[p++] = s0; a[p++] = v1; a[p++] = s1; a[p++] = s0;
      a[p++] = v0; a[p++] = s0; a[p++] = v1; a[p++] = v1; a[p++] = s0; a[p++] = s1;
    }
    idx = new THREE.BufferAttribute(a, 1);
    this.index.set(key, idx);
    return idx;
  }

  /** Copy heights, normals and colours from the grid into a tile's geometry, where they changed. */
  fill(t, g) {
    const { s, xs, zs, cols, rows, ring } = g, H = this.H, COL = this.COL, nx = this.nx, nz = this.nz, c = this.cell;
    const geo = g.geo, pos = geo.attributes.position.array, nor = geo.attributes.normal.array, col = geo.attributes.color.array;
    // Which rows and columns: those within a step of what changed (their normals look a step away).
    let c0 = 0, c1 = cols - 1, r0 = 0, r1 = rows - 1;
    if (!g.all) {
      const d = g.dirty;
      while (c0 < cols - 1 && xs[c0] < d[0] - s) c0++;
      while (c1 > 0 && xs[c1] > d[1] + s) c1--;
      while (r0 < rows - 1 && zs[r0] < d[2] - s) r0++;
      while (r1 > 0 && zs[r1] > d[3] + s) r1--;
    }
    const h = (i, j) => H[(j < 0 ? 0 : j >= nz ? nz - 1 : j) * nx + (i < 0 ? 0 : i >= nx ? nx - 1 : i)];
    const half = s >> 1, by = Math.max(1, s >> 2);
    for (let r = r0; r <= r1; r++) for (let q = c0; q <= c1; q++) {
      const v = r * cols + q, gi = t.i0 + xs[q], gj = t.j0 + zs[r], y = H[gj * nx + gi];
      pos[v * 3 + 1] = y;
      const ax = (h(gi - s, gj) - h(gi + s, gj)) / (2 * s * c), az = (h(gi, gj - s) - h(gi, gj + s)) / (2 * s * c), l = Math.hypot(ax, 1, az);
      nor[v * 3] = ax / l; nor[v * 3 + 1] = 1 / l; nor[v * 3 + 2] = az / l;
      if (s === 1) {
        const k = (gj * nx + gi) * 3;
        col[v * 3] = COL[k]; col[v * 3 + 1] = COL[k + 1]; col[v * 3 + 2] = COL[k + 2];
      } else {
        // Coarse: the average colour round the point, so thin roads and grass grain blend instead of flickering.
        let R = 0, G = 0, B = 0, m = 0;
        for (let dj = -half; dj <= half; dj += by) for (let di = -half; di <= half; di += by) {
          const i = gi + di, j = gj + dj;
          if (i < 0 || j < 0 || i >= nx || j >= nz) continue;
          const k = (j * nx + i) * 3;
          R += COL[k]; G += COL[k + 1]; B += COL[k + 2]; m++;
        }
        col[v * 3] = R / m; col[v * 3 + 1] = G / m; col[v * 3 + 2] = B / m;
      }
    }
    // The skirt again if the change reached the tile's edge.
    const edge = g.all || c0 === 0 || r0 === 0 || c1 === cols - 1 || r1 === rows - 1;
    if (edge) {
      const base = cols * rows;
      ring.forEach((v, r) => {
        const q = v % cols, rr = (v - q) / cols, gi = t.i0 + xs[q], gj = t.j0 + zs[rr];
        // Down to the lowest ground along the edge within a step either way (where a finer neighbour may dip).
        const along = rr === 0 || rr === rows - 1;
        let lo = H[gj * nx + gi];
        for (let e = -s; e <= s; e++) lo = Math.min(lo, along ? h(gi + e, gj) : h(gi, gj + e));
        const sv = base + r;
        pos[sv * 3 + 1] = lo - SKIRT;
        for (let k = 0; k < 3; k++) { nor[sv * 3 + k] = nor[v * 3 + k]; col[sv * 3 + k] = col[v * 3 + k]; }
      });
    }
    // Send only the rows that changed to the GPU (or all of it, skirt included).
    const attrs = [geo.attributes.position, geo.attributes.normal, geo.attributes.color];
    for (const a of attrs) {
      if (edge) { a.updateRange.offset = 0; a.updateRange.count = -1; }
      else { a.updateRange.offset = r0 * cols * 3; a.updateRange.count = (r1 - r0 + 1) * cols * 3; }
      a.needsUpdate = true;
    }
    g.all = false; g.dirty = null;
  }

  /** Height as drawn (at full detail) at (x, z); null outside the grid. */
  heightAt(x, z) {
    const fx = (x - this.x0) / this.cell, fz = (z - this.z0) / this.cell;
    if (fx < 0 || fz < 0 || fx > this.nx - 1 || fz > this.nz - 1) return null;
    const i = Math.min(this.nx - 2, Math.floor(fx)), j = Math.min(this.nz - 2, Math.floor(fz)), u = fx - i, v = fz - j, H = this.H, nx = this.nx;
    const a = H[j * nx + i], b = H[j * nx + i + 1], c = H[(j + 1) * nx + i], d = H[(j + 1) * nx + i + 1];
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
  }

  /** Where a ray first meets the ground: [x, z], or null if it misses the grid. Marches along the ray in half
   *  cells, then halves the last step. */
  raycast(ray) {
    if (!this.H) return null;
    const o = ray.origin, d = ray.direction;
    if (d.y > -1e-4) return null;
    const top = 0.6, bottom = Math.min(this.lowest, 0) - 1;
    let t = o.y > top ? (top - o.y) / d.y : 0;
    const end = (bottom - o.y) / d.y, step = Math.min(this.cell * 0.5 / Math.max(1e-6, Math.hypot(d.x, d.z)), 0.5 / -d.y);
    const below = (t) => { const x = o.x + d.x * t, z = o.z + d.z * t, h = this.heightAt(x, z); return o.y + d.y * t <= (h === null ? 0 : h); };
    let prev = t;
    for (; t <= end + step; t += step) {
      if (!below(t)) { prev = t; continue; }
      let a = prev, b = t;
      for (let k = 0; k < 12; k++) { const m = (a + b) / 2; if (below(m)) b = m; else a = m; }
      const x = o.x + d.x * b, z = o.z + d.z * b;
      return this.heightAt(x, z) === null ? null : [x, z];
    }
    return null;
  }
}
