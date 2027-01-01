"use strict";
// The falling blood of src/art.blood, drawn over the page. Without this file the page is still whole.

const root = document.documentElement;
const still = matchMedia("(prefers-reduced-motion: reduce)");
const hero = document.querySelector(".hero");
const canvas = hero?.querySelector("canvas");
const pause = document.querySelector(".pause");

const RAMP = [[0, 30, 0, 5], [.3, 96, 0, 12], [.55, 168, 0, 18], [.78, 255, 18, 38], [.92, 255, 84, 94], [1, 255, 190, 192]];
function bloodRed(v) {
  v = Math.min(Math.max(v, 0), 1);
  const i = Math.max(1, RAMP.findIndex(s => v <= s[0]));
  const a = RAMP[i - 1], b = RAMP[i], k = (v - a[0]) / (b[0] - a[0]);
  return `rgb(${[1, 2, 3].map(j => Math.round(a[j] + (b[j] - a[j]) * k))})`;
}
const noise = (a, b) => { const q = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return q - Math.floor(q); };

// The blocks come from the wordmark in the page, and the columns that drip from the program.
// Column 0 is missing: its blood is the one that runs down the page.
const SHAPES = canvas ? [["line", [4, 8, 13, 18, 31, 36, 45, 59, 64, 72, 77, 81, 86]], ["stacked", [9, 15, 23, 31, 36, 45]]].map(([name, drips]) => {
  const svg = hero.querySelector("." + name), cells = [];
  for (const path of svg.querySelectorAll("path:not([class])"))
    for (const [, x, y, w] of path.getAttribute("d").matchAll(/M(\d+) (\d+)h(\d+)/g))
      for (let i = 0; i < +w; i++) cells.push([+x + i, (y - 1) / 2]);
  return { svg, drips, cells, rows: name === "line" ? 5 : 11 };
}) : [];

let box, shape, start = performance.now(), held = 0, paused = false, seen = true;
function measure() {
  if (!canvas) return;
  shape = SHAPES.find(s => s.svg.getBoundingClientRect().width > 0);
  if (!shape) return;
  const h = hero.getBoundingClientRect(), s = shape.svg.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
  box = { w: h.width, h: h.height, x: s.left - h.left, y: s.top - h.top, cell: s.width / shape.svg.viewBox.baseVal.width, dpr, floor: hero.querySelector(".lead").getBoundingClientRect().bottom - h.top };
  canvas.width = Math.round(h.width * dpr);
  canvas.height = Math.round(h.height * dpr);
}

function drip(now) {
  const t = (now - start) / 1000, { cell, dpr } = box, g = canvas.getContext("2d");
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, box.w, box.h);
  g.translate(box.x, box.y);
  // A light passes over the letters.
  for (const [x, y] of shape.cells) {
    const b = (x + y * 2 - (t * 34) % 150 + 10) / 4, light = .22 * Math.exp(-b * b);
    if (light > .01) { g.fillStyle = bloodRed(.84 - y % 6 * .07 + light); g.fillRect(x * cell, y * 2 * cell, cell + .5, cell * 2 + .5); }
  }
  const foot = shape.rows * 2 * cell, floor = box.floor - box.y;
  g.lineCap = "round";
  for (const col of shape.drips) {
    const period = 3.6 + noise(col, 2) * 3.4, u = t - .4 - noise(col, 3) * 3;
    if (u < 0) continue;
    const c = u % period / period, x = (col + .5) * cell, full = (1 + noise(col, 4) * 3) * 2 * cell, rest = cell * .8;
    const k = (c - .5) / .5;
    const long = c < .5 ? rest + (full - rest) * (c * 2) ** 1.6 : rest + (full - rest) * Math.max(0, 1 - k * 6) ** 2;
    const fade = g.createLinearGradient(0, foot, 0, foot + long);
    fade.addColorStop(0, bloodRed(.56)); fade.addColorStop(1, bloodRed(.78));
    g.strokeStyle = fade;
    g.lineWidth = cell * .4;
    g.beginPath(); g.moveTo(x, foot); g.lineTo(x, foot + long); g.stroke();
    if (c > .25) {
      // The drop swells at the end, comes off, and is gone before it lands anywhere.
      const from = foot + (c < .5 ? long : full), r = cell * .36 * Math.min(1, (c - .25) * 4);
      const fall = c < .5 ? 0 : k * k, y = from + fall * (floor - from);
      g.globalAlpha = 1 - fall;
      g.fillStyle = bloodRed(.78 * (1 - fall * .5));
      g.beginPath(); g.ellipse(x, y, r * (1 - Math.max(0, k) * .25), r * (1 + Math.max(0, k) * 1.1), 0, 0, 7); g.fill();
      g.globalAlpha = 1;
    }
  }
}

// The blood that runs from the B down the page, pulled by the scroll.
const vein = document.querySelector(".vein"), blood = vein?.firstElementChild;
let heads = [], run = { top: 0, height: 0 }, at = 0;
function lay() {
  measure();
  const r = vein.getBoundingClientRect();
  run = { top: r.top + scrollY, height: r.height };
  heads = [...document.querySelectorAll("main h2")].map(h => [h, h.getBoundingClientRect().top + scrollY - run.top + h.offsetHeight / 2]);
}
function flow() {
  // Two thirds of the window, and all of it when the page runs out.
  const left = Math.max(0, root.scrollHeight - innerHeight - scrollY);
  const want = Math.min(run.height, Math.max(0, scrollY + innerHeight * (.66 + .34 * Math.max(0, 1 - left / 500)) - run.top));
  at += (want - at) * .09;
  if (Math.abs(want - at) < .5) at = want;
  blood.style.transform = `translateY(${at - run.height}px)`;
  root.classList.toggle("ends", at > run.height - 420);
  for (const [h, y] of heads) h.classList.toggle("bled", at >= y);
}

function frame(now) {
  if (still.matches) return;
  flow();
  if (shape && seen && !paused) drip(now);
  requestAnimationFrame(frame);
}
function begin() {
  root.classList.toggle("flows", !still.matches);
  if (pause) pause.hidden = still.matches;
  if (still.matches) {
    blood.style.transform = "";
    canvas?.getContext("2d").clearRect(0, 0, 1e5, 1e5);
  } else requestAnimationFrame(frame);
}
if (vein) {
  new ResizeObserver(lay).observe(document.body);
  if (hero) new IntersectionObserver(e => { seen = e[0].isIntersecting; }).observe(hero);
  still.addEventListener("change", begin);
  lay();
  begin();
}
pause?.addEventListener("click", () => {
  const now = performance.now();
  paused = !paused;
  if (paused) held = now; else start += now - held;
  pause.textContent = paused ? "Let it drip" : "Pause the drip";
});

const copies = document.querySelectorAll("[data-copy]");
for (const b of copies) b.hidden = false;
for (const b of copies) b.addEventListener("click", async () => {
  const command = b.closest(".command").querySelector("code"), said = document.getElementById("said");
  try {
    await navigator.clipboard.writeText(command.textContent);
    b.textContent = "Copied";
    said.textContent = "Command copied";
  } catch {
    getSelection().selectAllChildren(command);
    b.textContent = "Press ⌘C";
    said.textContent = "The command is selected. Press Command C to copy it.";
  }
  setTimeout(() => { b.textContent = "Copy"; said.textContent = ""; }, 2500);
});
