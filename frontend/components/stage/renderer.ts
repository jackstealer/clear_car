import sprites from './sprites.json';

/**
 * The isometric road. The camera never turns, so every object is one picture plus a map that says
 * how far along the road each of its pixels lies. That is enough to slide the world past the car
 * and to slice whatever crosses the edge, without loading any 3D models.
 *
 * f runs forward along the road (down and left on screen), g across it (down and right), in metres.
 */

type Name = keyof typeof sprites;
export type Car = 'm800' | 'wagonr' | 'thar' | 'scorpio';
export interface Stage { setCar: (car: Car) => void; destroy: () => void }
interface Options {
  /** Draw the road and what stands beside it, or only the car on its grid */
  world: boolean;
  car: Car;
  /** Top left corner of the car's frame, in CSS pixels */
  onLabel: (x: number, y: number) => void;
}

const SIDE = Math.SQRT1_2; // screen x for one metre of f or g
const DROP = SIDE * 0.4; // screen y for one metre of f or g
const RISE = Math.sqrt(1 - 0.4 * 0.4); // screen y for one metre of height
const SPEED = 2.4; // metres a second
const AHEAD = 4; // metres outside the view at which a picture starts to load
const ART_VERSION = 2; // browsers keep the art for a year: raise this when a picture changes

interface Thing { name: Name; f: number; g: number; pace: number }
const thing = (name: Name, f: number, g: number, pace = 1): Thing => ({ name, f, g, pace });
/** Red earth, ahead of the car. Repeats every LOOP metres. */
const VERGE_LOOP = 22;
const verge = [
  thing('kmstone', 3.1, -1.75), thing('boulder_01', 7.6, -4.6), thing('grass_medium_01', 1.6, -3.1), thing('grass_medium_01', 5.2, -1.9),
  thing('island_tree_02', 1.2, -6.4), thing('shrub_01', 9.6, -2.9), thing('grass_medium_01', 11, -4.4), thing('tree_small_02', 13.8, -5.6),
  thing('grass_medium_01', 14.5, -1.8), thing('boulder_01', 18.6, -6.8), thing('shrub_01', 18.2, -2.3), thing('grass_medium_01', 20.4, -3.6),
];
/** The road, behind the car */
const ROAD_LOOP = 30;
const road = [
  thing('tuk1', -3.4, 3.1, 0.45), thing('wagonr', -13, 3.1, 0.45), thing('scorpio', -22.5, 3.1, 0.45),
  thing('cone', -1.5, 1.15), thing('cone', -3.6, 1.15), thing('cone', -5.7, 1.15),
  thing('concrete_road_barrier_02', -2, 5.9), thing('concrete_road_barrier_02', -3.9, 5.9), thing('concrete_road_barrier_02', -5.8, 5.9),
  thing('concrete_road_barrier_02', -12, 5.9), thing('concrete_road_barrier_02', -13.9, 5.9),
  thing('tree_small_02', -9.5, 8.6), thing('kmstone', -17, 6), thing('island_tree_02', -21, 9.6), thing('tree_small_02', -28, 8.4),
];

const VERTEX = `#version 300 es
uniform vec4 uRect; uniform vec2 uView; out vec2 vUv; out vec2 vPx;
void main() {
  vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1);
  vUv = c; vPx = uRect.xy + c * uRect.zw;
  gl_Position = vec4(vPx / uView * vec2(2, -2) + vec2(-1, 1), 0, 1);
}`;
const COMMON = `#version 300 es
precision highp float;
in vec2 vUv; in vec2 vPx; out vec4 o;
uniform vec2 uCentre; uniform float uScale;
const vec3 HOT = vec3(1.0, 0.30, 0.02);
// road position of a pixel, taken as lying on the ground
vec2 ground(vec2 px) {
  vec2 m = (px - uCentre) / uScale / vec2(${SIDE}, ${DROP});
  return vec2(m.y - m.x, m.y + m.x) * 0.5; // f, g
}
float rule(float v, float every, float width) {
  float d = abs(fract(v / every + 0.5) - 0.5) * every, w = fwidth(v);
  return 1.0 - smoothstep(width, width + w, d);
}`;
const GROUND = `${COMMON}
uniform sampler2D uEarth; uniform sampler2D uRoad; uniform float uTravel; uniform float uPulse; uniform float uWorld; uniform vec2 uView;
void main() {
  vec2 p = ground(vPx); float f = p.x, g = p.y;
  vec2 moving = vec2(f + uTravel, g);
  vec3 base = vec3(0.062) + 0.085 * max(rule(f, 1.7, 0.004), rule(g, 1.7, 0.004));
  vec3 earth = pow(texture(uEarth, moving / 4.2).rgb, vec3(0.86)) * vec3(1.45, 1.22, 1.06);
  vec3 tar = texture(uRoad, moving / 4.6).rgb * 0.66;
  float worn = texture(uRoad, moving * 1.7).g;
  float edge = 1.0 - smoothstep(0.055, 0.055 + fwidth(g), abs(g - 0.62));
  float dash = (1.0 - smoothstep(0.06, 0.06 + fwidth(g), abs(g - 4.75))) * step(fract(moving.x / 3.6), 0.5);
  tar = mix(tar, vec3(0.92, 0.62, 0.10), edge * smoothstep(0.25, 0.5, worn) * 0.9);
  tar = mix(tar, vec3(0.86), dash * smoothstep(0.25, 0.5, worn) * 0.85);
  tar = mix(tar, earth, smoothstep(6.5, 6.9, g + worn * 0.5));
  float aa = fwidth(f);
  float ahead = smoothstep(-aa, 0.0, f) * smoothstep(-aa, 0.0, -g), behind = smoothstep(-aa, 0.0, -f) * smoothstep(-aa, 0.0, g);
  vec3 c = mix(mix(base, earth, ahead * uWorld), tar, behind * uWorld);
  // the scan: a ring of dots spreading over the ground
  float r = length(p), front = uPulse * 8.5;
  float ring = smoothstep(front - 3.2, front, r) * step(r, front) * (1.0 - uPulse) * step(0.001, uPulse);
  float cell = 0.17; vec2 q = fract(p / cell) - 0.5;
  float dots = 1.0 - smoothstep(0.0, fwidth(p.x) / cell * 1.4, length(q) - 0.46 * sqrt(ring));
  c = mix(c, HOT, dots * step(0.002, ring) * (0.35 + 0.65 * ring));
  c += HOT * ring * 0.10;
  vec2 v = vPx / uView - 0.5; c *= 1.0 - dot(v, v) * 0.55;
  o = vec4(c, 1);
}`;
const SPRITE = `${COMMON}
uniform sampler2D uColor; uniform sampler2D uMap; uniform vec2 uRange; uniform vec2 uAt; uniform float uSide; uniform float uCut;
void main() {
  vec4 c = texture(uColor, vUv); vec2 map = texture(uMap, vUv).rg * 255.0;
  bool solid = map.r > 0.5;
  // pixels outside the object are its shadow, which lies on the ground
  float f = solid ? uAt.x + mix(uRange.x, uRange.y, (map.r - 1.0) / 254.0) : ground(vPx).x;
  float inside = (f - uCut) * uSide;
  if (uSide == 0.0 || inside > 0.0) {
    if (uSide != 0.0 && solid && inside < 0.045) c = vec4(HOT, 1) * c.a;
    o = c; return;
  }
  // beyond the edge, but the object goes on behind it: show where it is cut
  float back = uAt.x + mix(uRange.x, uRange.y, (map.g - 1.0) / 254.0);
  if (uSide > 0.0 || !solid || map.g < 0.5 || back > uCut) discard;
  vec2 m = (vPx - uCentre) / uScale;
  float g = m.x / ${SIDE}, z = (g * ${DROP} - m.y) / ${RISE};
  float lines = max(rule(g, 0.24, 0.006), rule(z, 0.24, 0.006));
  o = vec4(mix(vec3(0.86, 0.17, 0.01), vec3(0.45, 0.07, 0.0), lines), 1);
}`;
const FLAT = `#version 300 es
precision highp float; out vec4 o; void main() { o = vec4(1.0, 0.36, 0.06, 1); }`;
const LINE = `#version 300 es
uniform vec4 uLine; uniform vec2 uView; uniform float uWidth;
void main() {
  vec2 d = normalize(uLine.zw - uLine.xy), n = vec2(-d.y, d.x) * uWidth * 0.5;
  vec2 p = mix(uLine.xy - d * uWidth * 0.5, uLine.zw + d * uWidth * 0.5, float(gl_VertexID & 1)) + n * (gl_VertexID > 1 ? 1.0 : -1.0);
  gl_Position = vec4(p / uView * vec2(2, -2) + vec2(-1, 1), 0, 1);
}`;

function program(gl: WebGL2RenderingContext, vertex: string, fragment: string) {
  const made = gl.createProgram()!;
  for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]] as const) {
    const shader = gl.createShader(type)!;
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(made, shader);
  }
  gl.linkProgram(made);
  // Asking for the result makes the browser wait, so it is left until all three are under way
  const check = () => {
    if (!gl.getProgramParameter(made, gl.LINK_STATUS)) {
      throw new Error(gl.getAttachedShaders(made)!.map((shader) => gl.getShaderInfoLog(shader)).join('\n') || gl.getProgramInfoLog(made) || 'link failed');
    }
  };
  const places: Record<string, WebGLUniformLocation | null> = {};
  return { check, use: () => gl.useProgram(made), at: (name: string) => (places[name] ??= gl.getUniformLocation(made, name)) };
}

/** Returns null where WebGL 2 is missing; the page then shows its plain dark panel. */
export function startStage(canvas: HTMLCanvasElement, { world, car, onLabel }: Options): Stage | null {
  const gl = canvas.getContext('webgl2', { alpha: false, antialias: true });
  if (!gl) return null;
  const root = document.documentElement;
  const isStill = () => root.dataset.motion !== 'on';

  const ground = program(gl, VERTEX, GROUND);
  const sprite = program(gl, VERTEX, SPRITE);
  const line = program(gl, LINE, FLAT);
  [ground, sprite, line].forEach(({ check }) => check());
  gl.bindVertexArray(gl.createVertexArray());
  gl.enable(gl.BLEND);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);

  let gone = false;
  let frame = 0;
  const wake = () => { if (!frame && !gone) frame = requestAnimationFrame(draw); };

  const load = async (file: string, kind: 'color' | 'map' | 'tile') => {
    const response = await fetch(`/stage/${file}.webp?v=${ART_VERSION}`);
    if (!response.ok) throw new Error(`${file}: ${response.status}`);
    const image = await createImageBitmap(await response.blob(), { premultiplyAlpha: kind === 'color' ? 'premultiply' : 'none', colorSpaceConversion: 'none' });
    if (gone) return null;
    const texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, image);
    const smooth = kind === 'map' ? gl.NEAREST : gl.LINEAR;
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, smooth);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, kind === 'map' ? smooth : gl.LINEAR_MIPMAP_LINEAR);
    const wrap = kind === 'tile' ? gl.REPEAT : gl.CLAMP_TO_EDGE;
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap);
    if (kind !== 'map') gl.generateMipmap(gl.TEXTURE_2D);
    image.close();
    return texture;
  };

  const art = new Map<Name, { color: WebGLTexture; map: WebGLTexture }>();
  const asked = new Map<Name, Promise<void>>();
  const want = (name: Name) => {
    if (!asked.has(name)) asked.set(name, fetchArt(name));
    return asked.get(name)!;
  };
  const fetchArt = async (name: Name) => {
    try {
      const [color, map] = await Promise.all([load(name, 'color'), load(`${name}-map`, 'map')]);
      if (color && map) art.set(name, { color, map });
      wake();
    } catch (error) {
      console.warn(`Stage picture "${name}" did not load`, error);
    }
  };
  let earth: WebGLTexture | null = null;
  let tar: WebGLTexture | null = null;

  let current = car;
  let previous: Car | null = null;
  let swap = 1; // 0 to 1 while a scan plane replaces one car with the next
  let pulse = 0;
  let travel = 0;
  let shown = 0; // the world fades up once its ground is there
  let last = 0;

  want(car).then(async () => {
    if (!world || gone) return;
    try {
      [earth, tar] = await Promise.all([load('earth', 'tile'), load('road', 'tile')]);
    } catch (error) {
      console.warn('Stage ground did not load', error);
    }
    wake();
  });

  let visible = true;
  let box = { w: 1, h: 1, dpr: 1 };
  let label = '';

  function draw(now: number) {
    frame = 0;
    if (gone || !visible || document.hidden) { last = 0; return; }
    const still = isStill();
    // 60 pictures a second are enough: skip every other one on a 120 or 144 Hz screen
    if (!still && last && now - last < 10) { wake(); return; }
    const dt = last ? Math.min((now - last) / 1000, 0.05) : 0;
    last = now;
    if (still) { pulse = 0; swap = 1; shown = earth ? 1 : 0; travel = 0; }
    else {
      travel += dt * SPEED;
      pulse = (pulse + dt / 4.2) % 1.25;
      swap = Math.min(1, swap + dt / 1.1);
      if (earth) shown = Math.min(1, shown + dt / 0.9);
    }

    const { w, h, dpr } = box;
    // 12.6 m of road across a wide stage; on a tall one the car fills more of it
    const scale = (world ? Math.max(w / 12.6, Math.min(h / 9, w / 6)) : Math.min(w / 5, h / 4.4)) * dpr;
    const centre = [w * dpr * 0.5, h * dpr * 0.6];
    const view = [w * dpr, h * dpr];
    if (canvas.width !== view[0] || canvas.height !== view[1]) { [canvas.width, canvas.height] = view; }
    gl!.viewport(0, 0, view[0], view[1]);

    const quad = (p: typeof ground, x: number, y: number, qw: number, qh: number) => {
      gl!.uniform4f(p.at('uRect'), x, y, qw, qh);
      gl!.uniform2f(p.at('uView'), view[0], view[1]);
      gl!.uniform2f(p.at('uCentre'), centre[0], centre[1]);
      gl!.uniform1f(p.at('uScale'), scale);
      gl!.drawArrays(gl!.TRIANGLE_STRIP, 0, 4);
    };
    const bind = (p: typeof ground, unit: number, name: string, texture: WebGLTexture | null) => {
      gl!.activeTexture(gl!.TEXTURE0 + unit);
      gl!.bindTexture(gl!.TEXTURE_2D, texture);
      gl!.uniform1i(p.at(name), unit);
    };

    ground.use();
    bind(ground, 0, 'uEarth', earth);
    bind(ground, 1, 'uRoad', tar);
    // whole tiles only, so the numbers stay small however long the page is open
    gl!.uniform1f(ground.at('uTravel'), travel % 1738.8);
    gl!.uniform1f(ground.at('uPulse'), Math.min(pulse, 1));
    gl!.uniform1f(ground.at('uWorld'), shown);
    quad(ground, 0, 0, view[0], view[1]);

    /** side: 1 shows what lies ahead of the cut, -1 what lies behind it, 0 everything */
    const put = (name: Name, f: number, g: number, side: number, cut = 0, lift = 0) => {
      const s = sprites[name];
      const x = centre[0] + (g - f) * SIDE * scale - s.ox * scale;
      const y = centre[1] + (g + f) * DROP * scale - s.oy * scale - lift * scale;
      const outside = Math.max(x - view[0], y - view[1], -x - s.w * scale, -y - s.h * scale);
      // Each picture loads when it comes near, so a phone never fetches what its narrow view leaves out
      if (outside < AHEAD * scale) want(name);
      const pictures = art.get(name);
      if (!pictures || outside > 0) return;
      sprite.use();
      bind(sprite, 0, 'uColor', pictures.color);
      bind(sprite, 1, 'uMap', pictures.map);
      gl!.uniform2f(sprite.at('uRange'), s.f0, s.f1);
      gl!.uniform2f(sprite.at('uAt'), f, g);
      gl!.uniform1f(sprite.at('uSide'), side);
      gl!.uniform1f(sprite.at('uCut'), cut);
      quad(sprite, x, y, s.w * scale, s.h * scale);
    };

    if (world && shown === 1) {
      const moved = ({ f, pace }: Thing, loop: number, from: number) => ((((f - travel * pace - from) % loop) + loop) % loop) + from;
      [...verge.map((t) => ({ t, f: moved(t, VERGE_LOOP, -4), side: 1 })), ...road.map((t) => ({ t, f: moved(t, ROAD_LOOP, 4 - ROAD_LOOP), side: -1 }))]
        // a narrow view barely reaches what stands more than 5 m from the road
        .filter(({ t }) => w >= 640 || Math.abs(t.g) < 5)
        .sort((a, b) => a.f + a.t.g - b.f - b.t.g)
        .forEach(({ t, f, side }) => put(t.name, f, t.g, side));
    }

    // The car, and the frame drawn around it: three edges behind, nine in front
    const ease = swap * swap * (3 - 2 * swap);
    const now_ = sprites[current];
    const was = sprites[previous ?? current];
    const mix = (key: 'f0' | 'f1' | 'x0' | 'x1' | 'top') => was[key] + (now_[key] - was[key]) * ease;
    const pad = 0.07;
    const f = [mix('f0') - pad, mix('f1') + pad];
    const g = [mix('x0') - pad, mix('x1') + pad];
    const z = [0, mix('top') + pad];
    const at = (i: number, j: number, k: number) => [centre[0] + (g[j] - f[i]) * SIDE * scale, centre[1] + ((g[j] + f[i]) * DROP - z[k] * RISE) * scale];
    const edge = (a: number[], b: number[]) => {
      gl!.uniform4f(line.at('uLine'), a[0], a[1], b[0], b[1]);
      gl!.drawArrays(gl!.TRIANGLE_STRIP, 0, 4);
    };
    const pen = () => {
      line.use();
      gl!.uniform2f(line.at('uView'), view[0], view[1]);
      gl!.uniform1f(line.at('uWidth'), 1.25 * dpr);
    };
    pen();
    edge(at(0, 0, 0), at(1, 0, 0)); edge(at(0, 0, 0), at(0, 1, 0)); edge(at(0, 0, 0), at(0, 0, 1));
    const bounce = still ? 0 : (Math.sin(now / 90) + Math.sin(now / 61)) * 0.0035;
    if (swap < 1 && previous) {
      const plane = f[1] + (f[0] - f[1]) * ease;
      put(previous, 0, 0, -1, plane, bounce);
      put(current, 0, 0, 1, plane, bounce);
    } else put(current, 0, 0, 0, 0, bounce);
    pen();
    for (const [a, b] of [[[1, 0, 0], [1, 1, 0]], [[0, 1, 0], [1, 1, 0]], [[1, 0, 0], [1, 0, 1]], [[0, 1, 0], [0, 1, 1]], [[1, 1, 0], [1, 1, 1]], [[0, 0, 1], [1, 0, 1]], [[0, 0, 1], [0, 1, 1]], [[1, 1, 1], [1, 0, 1]], [[1, 1, 1], [0, 1, 1]]]) {
      edge(at(a[0], a[1], a[2]), at(b[0], b[1], b[2]));
    }
    const corner = at(1, 0, 1).map((v) => Math.round(v / dpr * 2) / 2);
    if (String(corner) !== label) { label = String(corner); onLabel(corner[0], corner[1]); }

    if (!still) wake();
  }

  const resize = new ResizeObserver(() => {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    // even device pixels keep the thin lines steady
    box = { w: Math.round(canvas.clientWidth * dpr) / dpr, h: Math.round(canvas.clientHeight * dpr) / dpr, dpr };
    wake();
  });
  resize.observe(canvas);
  const onScreen = new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; last = 0; wake(); });
  onScreen.observe(canvas);
  const motion = new MutationObserver(() => { last = 0; wake(); });
  motion.observe(root, { attributes: true, attributeFilter: ['data-motion'] });
  document.addEventListener('visibilitychange', wake);

  return {
    setCar(next) {
      if (next === current) return;
      want(next).then(() => {
        if (gone || next === current) return;
        previous = current;
        current = next;
        swap = isStill() ? 1 : 0;
        pulse = 0.001;
        wake();
      });
    },
    destroy() {
      gone = true;
      cancelAnimationFrame(frame);
      resize.disconnect();
      onScreen.disconnect();
      motion.disconnect();
      document.removeEventListener('visibilitychange', wake);
    },
  };
}
