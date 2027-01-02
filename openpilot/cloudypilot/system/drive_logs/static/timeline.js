import { clock, h, plural, s } from "./util.js";

const LANES = [["disengagement", "Disengaged"], ["alert", "Alerts"], ["error", "Errors"]];
const MODES = [["full", "Steering and cruise", "engaged"], ["steering", "Steering only", "steering-only"], ["cruise", "Cruise only", "cruise-only"]];
const LABEL_WIDTH = 84;
const BAND = { y: 4, height: 22 };
const LANE_TOP = 36;
const LANE_HEIGHT = 22;
const HEIGHT = LANE_TOP + LANES.length * LANE_HEIGHT + 14;
const HIT_PX = 16;
const TICK_SPACING_PX = 60;
const MIN_WINDOW_PX = 10;

function minuteStep(minutes, maxTicks) {
  return [1, 2, 5, 10, 15, 30, 60, 120].find((step) => minutes / step <= maxTicks) ?? 240;
}

function modeSpans(modes, end) {
  return modes.map(([t, mode], i) => ({ mode, from: t, to: modes[i + 1]?.[0] ?? end }));
}

export function modeBands(modes, end, x, { y, height }) {
  return modeSpans(modes, end).flatMap(({ mode, from, to }) => {
    const color = MODES.find(([name]) => name === mode)?.[2];
    return color ? [s("rect", { x: x(from), y, width: Math.max(1, x(to) - x(from)), height, fill: `var(--${color})` })] : [];
  });
}

export function steeringSeconds(modes, end) {
  return modeSpans(modes, end).filter(({ mode }) => mode === "full" || mode === "steering").reduce((sum, { from, to }) => sum + to - from, 0);
}

export function modeLegend(modes) {
  return MODES.filter(([mode]) => modes.some(([, m]) => m === mode)).map(([, label, color]) =>
    h("span", {}, h("span", { class: "key band", style: `background: var(--${color})` }), label));
}

export class Timeline {
  constructor({ onEvent, onTime }) {
    this.events = [];
    this.selected = null;
    this.svg = s("svg", { class: "timeline", height: HEIGHT, role: "img" });
    this.legend = h("div", { class: "legend" });
    this.element = h("section", { class: "plate", hidden: true }, this.svg, this.legend);
    this.svg.addEventListener("click", (click) => this.handleClick(click, onEvent, onTime));
    new ResizeObserver(() => this.render()).observe(this.element);
  }

  update(drive, events) {
    this.drive = drive;
    this.events = events;
    const segments = drive.segments.map((segment) => segment.n);
    this.start = Math.min(...segments) * 60;
    this.end = (Math.max(...segments) + 1) * 60;
    this.element.hidden = false;
    this.legend.replaceChildren(...modeLegend(drive.modes));
    this.render();
  }

  select(t, span) {
    this.selected = { t, span };
    this.render();
  }

  x(t) {
    return LABEL_WIDTH + (t - this.start) / (this.end - this.start) * (this.width - LABEL_WIDTH - 8);
  }

  handleClick(click, onEvent, onTime) {
    const box = this.svg.getBoundingClientRect();
    const x = click.clientX - box.left;
    if (x < LABEL_WIDTH - HIT_PX) return;
    const kind = LANES[Math.floor((click.clientY - box.top - LANE_TOP) / LANE_HEIGHT)]?.[0];
    const [nearest] = this.events.filter((event) => event.kind === kind)
      .map((event) => ({ event, distance: Math.abs(this.x(event.t) - x) }))
      .sort((a, b) => a.distance - b.distance);
    if (nearest?.distance <= HIT_PX) {
      onEvent(nearest.event);
      return;
    }
    const t = this.start + (x - LABEL_WIDTH) / (this.width - LABEL_WIDTH - 8) * (this.end - this.start);
    onTime(Math.max(this.start, Math.min(this.end, t)));
  }

  render() {
    this.width = this.svg.clientWidth;
    if (!this.width || !this.drive) return;
    this.svg.setAttribute("viewBox", `0 0 ${this.width} ${HEIGHT}`);
    const counts = LANES.map(([kind]) => this.events.filter((event) => event.kind === kind).length);
    this.svg.setAttribute("aria-label",
      `${plural(counts[0], "disengagement")}, ${plural(counts[1], "alert")} and ${plural(counts[2], "error")}. The same events are listed below.`);

    const bands = modeBands(this.drive.modes, this.end, (t) => this.x(t), BAND);

    const laneBottom = LANE_TOP + LANES.length * LANE_HEIGHT;
    const minutes = (this.end - this.start) / 60;
    const step = minuteStep(minutes, (this.width - LABEL_WIDTH) / TICK_SPACING_PX) * 60;
    const ticks = [];
    for (let t = Math.ceil(this.start / step) * step; t <= this.end; t += step) {
      const x = this.x(t);
      const anchor = x > this.width - 24 ? "end" : "middle";
      ticks.push(s("line", { x1: x, x2: x, y1: BAND.y + BAND.height + 4, y2: laneBottom - 4, stroke: "var(--grid)" }),
        s("text", { x, y: HEIGHT - 2, "text-anchor": anchor }, clock(t)));
    }

    const lanes = LANES.flatMap(([kind, label], i) => {
      const y = LANE_TOP + (i + 0.5) * LANE_HEIGHT;
      const marks = this.events.filter((event) => event.kind === kind)
        .map((event) => event.mark(
          { x: this.x(event.t) - 6, y: y - 6, stroke: "var(--surface)", "paint-order": "stroke", "stroke-width": 2, overflow: "visible" },
          s("title", {}, `${clock(event.t)} ${event.title}`)));
      return [s("text", { x: 0, y: y + 4 }, label), ...marks];
    });

    const window = this.selected ? this.window(this.selected, laneBottom) : [];

    this.svg.replaceChildren(
      s("text", { x: 0, y: BAND.y + 12 }, "Engaged"),
      s("rect", { x: LABEL_WIDTH, y: BAND.y, width: this.width - LABEL_WIDTH - 8, height: BAND.height, fill: "var(--grid)" }),
      ...window, ...bands, ...ticks, ...lanes);
  }

  window({ t, span }, bottom) {
    const from = this.x(Math.max(this.start, t - span / 2));
    const to = this.x(Math.min(this.end, t + span / 2));
    const width = Math.max(MIN_WINDOW_PX, to - from);
    return [s("rect", { class: "window", x: (from + to - width) / 2, y: 1, width, height: bottom - 1, rx: 4 })];
  }
}
