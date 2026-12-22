import { clock, h, plural, s } from "./util.js";

const LANES = [["disengagement", "Disengaged"], ["alert", "Alerts"], ["error", "Errors"]];
const MODES = [["full", "Steering and cruise", "engaged"], ["steering", "Steering only", "steering-only"], ["cruise", "Cruise only", "cruise-only"]];
const LABEL_WIDTH = 84;
const BAND = { y: 4, height: 16 };
const LANE_TOP = 40;
const LANE_HEIGHT = 26;
const HEIGHT = LANE_TOP + LANES.length * LANE_HEIGHT + 14;
const HIT_PX = 16;
const TICK_SPACING_PX = 60;

function minuteStep(minutes, maxTicks) {
  return [1, 2, 5, 10, 15, 30, 60, 120].find((step) => minutes / step <= maxTicks) ?? 240;
}

export class Timeline {
  constructor({ onEvent, onTime }) {
    this.events = [];
    this.selectedTime = null;
    this.svg = s("svg", { class: "timeline", height: HEIGHT, role: "img" });
    this.legend = h("div", { class: "legend" });
    this.element = h("section", { class: "card", hidden: true }, h("h2", {}, "Timeline"), this.legend, this.svg);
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
    const used = MODES.filter(([mode]) => drive.modes.some(([, m]) => m === mode));
    this.legend.replaceChildren(...used.map(([, label, color]) =>
      h("span", {}, h("span", { class: "key band", style: `background: var(--${color})` }), label)));
    this.render();
  }

  select(t) {
    this.selectedTime = t;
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

    const { modes } = this.drive;
    const bands = modes.flatMap(([t, mode], i) => {
      const color = MODES.find(([name]) => name === mode)?.[2];
      if (!color) return [];
      const from = this.x(t);
      const to = this.x(modes[i + 1]?.[0] ?? this.end);
      return [s("rect", { x: from, y: BAND.y, width: Math.max(1, to - from), height: BAND.height, fill: `var(--${color})` })];
    });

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
        .map((event) => event.mark({ x: this.x(event.t) - 6, y: y - 6, stroke: "var(--surface)", "paint-order": "stroke", "stroke-width": 2, overflow: "visible" }));
      return [s("text", { x: 0, y: y + 4 }, label), ...marks];
    });

    const cursor = this.selectedTime === null ? []
      : [s("line", { x1: this.x(this.selectedTime), x2: this.x(this.selectedTime), y1: 0, y2: laneBottom, stroke: "var(--text)", "stroke-width": 1.5 })];

    this.svg.replaceChildren(
      s("text", { x: 0, y: BAND.y + 12 }, "Engaged"),
      s("rect", { x: LABEL_WIDTH, y: BAND.y, width: this.width - LABEL_WIDTH - 8, height: BAND.height, fill: "var(--grid)" }),
      ...bands, ...ticks, ...lanes, ...cursor);
  }
}
