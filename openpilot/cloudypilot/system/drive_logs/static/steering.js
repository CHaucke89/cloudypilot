import { api, clock, h, niceTicks, press, s, segmented } from "./util.js";

const WINDOWS = [1, 5, 10, 20, 60];
const WIDE_PX = 700;
const PLOT_LEFT = 44;
const PLOT_RIGHT = 8;
const MPH = 2.23694;
const KPH = 3.6;
// The browser keeps responses for an hour, so bump this when their columns change
const DATA_VERSION = 2;
const NO_DATA = "No steering data was logged here.";

function panels(data, metric, isWide) {
  const main = isWide ? 250 : 200;
  const small = isWide ? 150 : 110;
  const speedUnit = metric ? "km/h" : "mph";
  return [
    ...(data.angleControl ? [{
      title: "Steering angle", unit: "°", digits: 1, minRange: 4, height: main, isMain: true,
      series: [
        { name: "Requested", key: "requested", color: "requested" },
        { name: "Sent to car", key: "sent", color: "sent" },
        { name: "Actual", key: "actual", color: "actual" },
      ],
    }] : []),
    {
      title: "Lateral acceleration", unit: " m/s²", digits: 2, minRange: 1, height: main, isMain: true,
      series: [
        { name: "Requested", key: "latAccelRequested", color: "requested" },
        { name: "Measured", key: "latAccel", color: "actual" },
      ],
    },
    { title: "Driver torque", unit: "", digits: 0, minRange: 4, height: small, series: [{ key: "driverTorque", color: "single" }] },
    ...(data.angleControl && data.output.some(Boolean)
      ? [{ title: "Assist torque gain", unit: "", digits: 2, range: [0, 1], height: small, series: [{ key: "output", color: "single" }] }] : []),
    { title: "Speed", unit: ` ${speedUnit}`, digits: 0, minRange: 10, floor: 0, scale: metric ? KPH : MPH, height: small, series: [{ key: "speed", color: "single" }] },
  ];
}

function firstAtOrAfter(values, target) {
  let low = 0;
  let high = values.length;
  while (low < high) {
    const middle = (low + high) >> 1;
    if (values[middle] < target) low = middle + 1;
    else high = middle;
  }
  return low;
}

export class SteeringView {
  constructor(driveId, { step, onRange }) {
    this.driveId = driveId;
    this.onRange = onRange;
    this.segments = new Map();
    this.span = 20;
    this.center = 0;
    this.cursor = null;
    this.request = 0;

    this.title = h("h2", { class: "clamp" });
    this.detail = h("p", { class: "muted message" });
    this.full = h("details", { hidden: true }, h("summary", {}, "Full error"), h("pre"));
    this.miss = h("p", { class: "miss", role: "status" });
    this.status = h("p", { class: "muted" });
    this.plots = h("div", { class: "plots", tabindex: 0, role: "group", "aria-label": "Steering charts. Use the left and right arrow keys to read values." });
    this.spans = segmented("Time shown", WINDOWS.map((span) => [span, `${span} s`]), (span) => this.setSpan(span));
    this.element = h("section", { class: "plate steering", hidden: true },
      h("div", { class: "toolbar" },
        h("div", { class: "what" }, this.title, this.detail),
        h("div", { class: "controls" },
          h("div", { class: "pair" }, h("button", { onclick: () => step(-1) }, "Previous"), h("button", { onclick: () => step(1) }, "Next")),
          h("div", { class: "pair" },
            h("button", { "aria-label": "Earlier", onclick: () => this.pan(-0.5) }, "‹"), this.spans,
            h("button", { "aria-label": "Later", onclick: () => this.pan(0.5) }, "›")))),
      this.full, this.miss, this.plots, this.status);

    this.plots.addEventListener("pointermove", (e) => this.pointAt(e));
    this.plots.addEventListener("pointerdown", (e) => this.pointAt(e));
    this.plots.addEventListener("keydown", (e) => this.handleKey(e));
    new ResizeObserver(() => this.render()).observe(this.element);
  }

  setDrive(drive) {
    this.drive = drive;
  }

  show(t, event) {
    this.center = t;
    this.eventTime = event ? t : null;
    this.cursor = t;
    this.title.textContent = event?.title ?? `Steering at ${clock(t)}`;
    this.detail.textContent = event ? [`At ${clock(t)}`, event.detail].filter(Boolean).join(", ") : "";
    this.full.hidden = event?.kind !== "error";
    this.full.open = false;
    this.full.lastChild.textContent = [event?.title, event?.traceback].filter(Boolean).join("\n\n");
    this.element.hidden = false;
    this.load();
  }

  setSpan(span) {
    this.span = span;
    this.load();
  }

  pan(fraction) {
    this.center += fraction * this.span;
    this.cursor = this.center;
    this.load();
  }

  get range() {
    return [this.center - this.span / 2, this.center + this.span / 2];
  }

  async load() {
    const request = ++this.request;
    this.onRange(this.center, this.span);
    press(this.spans, this.span);
    const [from, to] = this.range;
    const wanted = this.drive.segments.map((segment) => segment.n).filter((n) => n * 60 < to + 1 && (n + 1) * 60 > from - 1);
    const missing = wanted.filter((n) => !this.segments.has(n));

    if (missing.length) {
      this.miss.textContent = "Reading the full log for this minute…";
      this.plots.classList.add("loading");
    }
    try {
      for (const n of missing) this.segments.set(n, await api(`api/drives/${this.driveId}/steering/${n}?v=${DATA_VERSION}`));
    } catch (error) {
      if (request === this.request) {
        this.miss.textContent = error.message;
        this.plots.classList.remove("loading");
        this.data = null;
        this.render();
      }
      return;
    }
    if (request !== this.request) return;

    this.plots.classList.remove("loading");
    const parts = wanted.map((n) => this.segments.get(n)).filter((part) => part.t.length);
    this.data = parts.length ? {
      angleControl: parts.some((part) => part.angleControl),
      ...Object.fromEntries(Object.keys(parts[0]).filter((key) => key !== "angleControl").map((key) => [key, parts.flatMap((part) => part[key])])),
    } : null;
    if (!this.data) this.miss.textContent = NO_DATA;
    this.lowRate = wanted.some((n) => !this.drive.segments.find((segment) => segment.n === n).rlog);
    this.render();
  }

  render() {
    const width = this.plots.clientWidth;
    if (!width) return;
    if (!this.data) {
      this.plots.replaceChildren();
      this.status.textContent = "";
      return;
    }
    const [from, to] = this.range;
    const { t } = this.data;
    const first = Math.max(0, firstAtOrAfter(t, from) - 1);
    const last = Math.min(t.length, firstAtOrAfter(t, to) + 1);
    this.panels = panels(this.data, this.drive.metric, width >= WIDE_PX);
    this.summarize(first, last);
    for (const panel of this.panels) {
      panel.values = panel.series.map(() => h("b"));
      panel.svg = s("svg", { height: panel.height, "aria-hidden": "true" });
      panel.element = h("div", { class: `plot${panel.isMain ? " main" : ""}` },
        h("div", { class: "legend" }, h("h3", {}, panel.title), ...panel.series.map(({ name, color }, i) =>
          h("span", {}, name && h("span", { class: "key", style: `border-color: var(--${color})` }), name && `${name} `, panel.values[i]))),
        panel.svg);
    }
    this.plots.replaceChildren(...this.panels.map((panel) => panel.element));
    for (const panel of this.panels) this.draw(panel, first, last);
    this.moveCursor(this.cursor);
  }

  summarize(first, last) {
    this.miss.replaceChildren();
    this.status.replaceChildren();
    if (last - first < 2) {
      this.miss.textContent = NO_DATA;
      return;
    }
    const { unit, digits, series } = this.panels[0];
    const requested = this.data[series[0].key];
    const actual = this.data[series.at(-1).key];
    const { pressed } = this.data;
    const misses = [];
    for (let i = first; i < last; i++) {
      if (requested[i] !== null && actual[i] !== null && !pressed[i]) misses.push(Math.abs(requested[i] - actual[i]));
    }
    const format = (value) => value.toFixed(digits + 1) + unit;
    if (misses.length) {
      const mean = misses.reduce((sum, miss) => sum + miss, 0) / misses.length;
      const most = misses.reduce((a, b) => Math.max(a, b), 0);
      this.miss.append(`Hands off, ${this.panels[0].title.toLowerCase()} was `, h("b", {}, format(mean)), " from requested on average and ", h("b", {}, format(most)), " at most.");
    }
    if (pressed.slice(first, last).some(Boolean)) this.status.append(h("span", { class: "key band shade" }), "Driver turning the wheel. ");
    if (this.lowRate) this.status.append("Only the reduced log is left for part of this, about 10 samples a second.");
  }

  x(t, width) {
    const [from, to] = this.range;
    return PLOT_LEFT + (t - from) / (to - from) * (width - PLOT_LEFT - PLOT_RIGHT);
  }

  draw(panel, first, last) {
    const { t, pressed } = this.data;
    const width = panel.width = panel.svg.clientWidth;
    const xAt = (time) => this.x(time, width);
    const scale = panel.scale ?? 1;
    const top = 8;
    const bottom = panel.height - 22;

    let [low, high] = panel.range ?? [Infinity, -Infinity];
    if (!panel.range) {
      for (const { key } of panel.series) {
        for (let i = first; i < last; i++) {
          const value = this.data[key][i];
          if (value === null) continue;
          low = Math.min(low, value * scale);
          high = Math.max(high, value * scale);
        }
      }
      if (low > high) [low, high] = [0, 0];
      const padding = Math.max((panel.minRange - (high - low)) / 2, (high - low) * 0.08);
      low = Math.max(low - padding, panel.floor ?? -Infinity);
      high += padding;
    }
    const y = (value) => bottom - (value - low) / (high - low) * (bottom - top);

    const { ticks, digits } = niceTicks(low, high, panel.isMain ? 5 : 3);
    const right = width - PLOT_RIGHT;
    const grid = ticks.flatMap((tick) => [
      s("line", { x1: PLOT_LEFT, x2: right, y1: y(tick), y2: y(tick), stroke: Math.abs(tick) < 1e-9 ? "var(--axis)" : "var(--grid)" }),
      s("text", { x: PLOT_LEFT - 6, y: y(tick) + 4, "text-anchor": "end" }, tick.toFixed(digits)),
    ]);

    const shades = [];
    for (let i = first; i < last; i++) {
      if (!pressed[i]) continue;
      const start = i;
      while (i + 1 < last && pressed[i + 1]) i++;
      shades.push(s("rect", { x: xAt(t[start]), y: top, width: Math.max(1, xAt(t[i]) - xAt(t[start])), height: bottom - top, fill: "var(--shade)" }));
    }

    const lines = panel.series.map(({ key, color }) => {
      const values = this.data[key];
      let path = "";
      let pen = "M";
      for (let i = first; i < last; i++) {
        if (values[i] === null || (i > first && t[i] - t[i - 1] > 0.5)) pen = "M";
        if (values[i] === null) continue;
        path += `${pen}${xAt(t[i]).toFixed(1)} ${y(values[i] * scale).toFixed(1)}`;
        pen = "L";
      }
      return s("path", { d: path, fill: "none", stroke: `var(--${color})`, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" });
    });

    const [from, to] = this.range;
    const step = this.span / (width < 400 ? 2 : 5);
    const times = [];
    for (let tick = Math.max(0, Math.ceil(from / step)) * step; tick <= to; tick += step) {
      times.push(s("text", { x: Math.max(PLOT_LEFT + 10, Math.min(right - 14, xAt(tick))), y: panel.height - 4, "text-anchor": "middle" }, clock(tick, step % 1 ? 1 : 0)));
    }

    const clip = `clip-${panel.series[0].key}`;
    const event = this.eventTime !== null && Math.abs(this.eventTime - this.center) <= this.span / 2
      ? [s("line", { x1: xAt(this.eventTime), x2: xAt(this.eventTime), y1: top, y2: bottom, stroke: "var(--muted)", "stroke-width": 1.5, "stroke-dasharray": "6 4" })] : [];
    panel.cursor = s("line", { y1: top, y2: bottom, stroke: "var(--text)" });
    panel.svg.setAttribute("viewBox", `0 0 ${width} ${panel.height}`);
    panel.svg.replaceChildren(
      s("clipPath", { id: clip }, s("rect", { x: PLOT_LEFT, y: 0, width: right - PLOT_LEFT, height: panel.height })),
      ...grid, s("g", { "clip-path": `url(#${clip})` }, ...shades, ...event, ...lines, panel.cursor), ...times);
  }

  moveCursor(time) {
    if (!this.data || !this.panels) return;
    const { t } = this.data;
    const [from, to] = this.range;
    const target = Math.max(from, Math.min(to, time));
    let i = Math.min(t.length - 1, firstAtOrAfter(t, target));
    if (i > 0 && target - t[i - 1] < t[i] - target) i--;
    this.cursor = t[i];
    for (const panel of this.panels) {
      panel.cursor.setAttribute("x1", this.x(t[i], panel.width));
      panel.cursor.setAttribute("x2", this.x(t[i], panel.width));
      panel.series.forEach(({ key }, n) => {
        const value = this.data[key][i];
        panel.values[n].textContent = value === null ? "off" : (value * (panel.scale ?? 1)).toFixed(panel.digits) + panel.unit;
      });
    }
  }

  pointAt(e) {
    const panel = this.data && this.panels?.find(({ element }) => element.contains(e.target));
    if (!panel) return;
    const x = e.clientX - panel.svg.getBoundingClientRect().left;
    const [from, to] = this.range;
    this.moveCursor(from + (x - PLOT_LEFT) / (panel.width - PLOT_LEFT - PLOT_RIGHT) * (to - from));
  }

  handleKey(e) {
    const direction = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
    if (!direction || !this.data) return;
    e.preventDefault();
    const { t } = this.data;
    const next = t[firstAtOrAfter(t, this.cursor) + direction] ?? this.cursor;
    this.moveCursor(this.cursor + direction * Math.max(this.span / 100, Math.abs(next - this.cursor)));
  }
}
