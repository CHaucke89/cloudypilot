import { h, niceTicks, plural, s } from "./util.js";

const SPEEDS = [
  { key: "slow", mph: "Under 25", kph: "Under 40" },
  { key: "medium", mph: "25 to 50", kph: "40 to 80" },
  { key: "fast", mph: "Over 50 mph", kph: "Over 80 km/h" },
];
const ROADS = [
  { key: "all", label: "All roads", cells: ["straight", "curve"] },
  { key: "straight", label: "Straight", cells: ["straight"] },
  { key: "curve", label: "Curves", cells: ["curve"] },
];
const METRICS = [
  { title: "Steering angle error", unit: "°", digits: 2, minRange: 0.5, value: (cell) => cell.angleError / cell.angleSamples },
  { title: "Lateral acceleration error", unit: " m/s²", digits: 3, minRange: 0.1, value: (cell) => cell.accelError / cell.accelSamples },
  { title: "Wheel overrides per hour", unit: "", digits: 1, minRange: 2, value: (cell) => cell.overrides / cell.seconds * 3600 },
];
const LEARNED = [
  { title: "Steer ratio", unit: "", digits: 2, minRange: 1, series: [
    { name: "Learned", key: "steerRatio", color: "single" }, { name: "Custom, used instead", key: "customSteerRatio", color: "sent" }] },
  { title: "Angle offset", unit: "°", digits: 2, minRange: 1, series: [{ key: "angleOffset", color: "single" }] },
  { title: "Tire stiffness, 1 is the car's default", unit: "", digits: 3, minRange: 0.1, series: [{ key: "stiffness", color: "single" }] },
  { title: "Steering delay", unit: " s", digits: 3, minRange: 0.1, series: [{ key: "delay", color: "single" }] },
];
const MIN_VERSION_S = 60;
const MIN_DRIVE_S = 180;
const NEWEST = 6;
const TRACK = { height: 20, pad: 8 };
const HIT_PX = 24;
const PLOT = { left: 44, right: 12, top: 8, height: 130 };

const day = (epoch) => new Date(epoch * 1000).toLocaleDateString([], { month: "short", day: "numeric" });
const dayAndTime = (epoch) => new Date(epoch * 1000).toLocaleString([], { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });
const versionKey = (version) => [version.car, version.commit, version.modified, ...version.settings].join("|");

function duration(seconds) {
  const minutes = Math.round(seconds / 60);
  return minutes < 60 ? `${minutes} min` : `${Math.floor(minutes / 60)} h ${minutes % 60} min`;
}

function versionName(version) {
  const commit = version.commit.slice(0, 7) + (version.modified ? " with local changes" : "");
  return [day(version.commitDate ?? version.drives.at(-1).start), commit, ...version.settings].join(", ");
}

function commitUrl({ remote, commit }) {
  const repo = remote.match(/github\.com[/:]([\w.-]+\/[\w.-]+?)(\.git)?$/)?.[1];
  return repo && `https://github.com/${repo}/commit/${commit}`;
}

function sum(cells) {
  const total = { seconds: 0, overrides: 0, angleError: 0, angleSamples: 0, accelError: 0, accelSamples: 0 };
  for (const cell of cells) for (const key of Object.keys(total)) total[key] += cell[key];
  return total;
}

function valueText(metric, cell) {
  const value = metric.value(cell);
  return Number.isFinite(value) ? value.toFixed(metric.digits) : "none";
}

function choices(options, isCurrent, onChoose) {
  return options.map(([key, label]) => h("button", { "aria-pressed": String(isCurrent(key)), onclick: () => onChoose(key) }, label));
}

class LearnedCharts {
  constructor() {
    this.element = h("div", { class: "plots", tabindex: 0, role: "group", "aria-label": "Learned values. Use the left and right arrow keys to go through drives." });
    this.element.addEventListener("pointermove", (e) => this.pointAt(e));
    this.element.addEventListener("pointerdown", (e) => this.pointAt(e));
    this.element.addEventListener("keydown", (e) => {
      const direction = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
      if (!direction) return;
      e.preventDefault();
      this.moveCursor(this.cursor + direction);
    });
    this.when = h("p", { class: "muted" });
    this.points = [];
  }

  update(points) {
    if (points.length !== this.points.length) this.cursor = points.length - 1;
    this.points = points;
    this.render();
  }

  x(i) {
    const first = this.points[0].start;
    const span = this.points.at(-1).start - first;
    const width = this.width - PLOT.left - PLOT.right;
    return PLOT.left + (span ? (this.points[i].start - first) / span * width : width / 2);
  }

  render() {
    this.width = this.element.clientWidth;
    if (!this.width) return;
    this.panels = LEARNED.map((panel) => ({ ...panel, series: panel.series.filter(({ key }) => this.points.some((p) => p[key] != null)) }))
      .filter((panel) => panel.series.length);
    this.element.replaceChildren(...this.panels.map((panel, i) => this.renderPanel(panel, i === this.panels.length - 1)));
    if (this.panels.length) this.moveCursor(this.cursor);
  }

  renderPanel(panel, isLast) {
    const height = PLOT.height + (isLast ? 18 : 0);
    const bottom = PLOT.height - 8;
    const right = this.width - PLOT.right;
    const values = panel.series.flatMap(({ key }) => this.points.map((p) => p[key]).filter((value) => value != null));
    let low = Math.min(...values);
    let high = Math.max(...values);
    const padding = Math.max((panel.minRange - (high - low)) / 2, (high - low) * 0.1);
    low -= padding;
    high += padding;
    const y = (value) => bottom - (value - low) / (high - low) * (bottom - PLOT.top);

    const { ticks, digits } = niceTicks(low, high, 4);
    const grid = ticks.flatMap((tick) => [
      s("line", { x1: PLOT.left, x2: right, y1: y(tick), y2: y(tick), stroke: "var(--grid)" }),
      s("text", { x: PLOT.left - 6, y: y(tick) + 4, "text-anchor": "end" }, tick.toFixed(digits)),
    ]);

    panel.markers = [];
    const lines = panel.series.map(({ key, color }) => {
      let path = "";
      let pen = "M";
      this.points.forEach((point, i) => {
        if (point[key] == null) {
          pen = "M";
          return;
        }
        path += `${pen}${this.x(i).toFixed(1)} ${y(point[key]).toFixed(1)}`;
        // A drive on its own still shows as a round dot
        if (pen === "M") path += "h0";
        pen = "L";
      });
      const marker = s("circle", { r: 5, fill: `var(--${color})`, stroke: "var(--surface)", "stroke-width": 2 });
      panel.markers.push({ key, marker, y });
      return s("path", { d: path, fill: "none", stroke: `var(--${color})`, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" });
    });

    const dates = isLast ? [
      s("text", { x: PLOT.left, y: height - 2 }, day(this.points[0].start)),
      this.points.length > 1 && s("text", { x: right, y: height - 2, "text-anchor": "end" }, day(this.points.at(-1).start)),
    ].filter(Boolean) : [];

    panel.cursorLine = s("line", { y1: PLOT.top, y2: bottom, stroke: "var(--axis)" });
    panel.values = panel.series.map(() => h("b"));
    return h("div", {},
      h("div", { class: "legend" }, h("span", {}, panel.title), ...panel.series.map(({ name, color }, i) =>
        h("span", {}, panel.series.length > 1 && h("span", { class: "key", style: `border-color: var(--${color})` }), panel.values[i], panel.series.length > 1 && ` ${name}`))),
      s("svg", { height, viewBox: `0 0 ${this.width} ${height}`, "aria-hidden": "true" },
        ...grid, panel.cursorLine, ...lines, ...panel.markers.map(({ marker }) => marker), ...dates));
  }

  moveCursor(i) {
    this.cursor = Math.max(0, Math.min(this.points.length - 1, i));
    const point = this.points[this.cursor];
    this.when.textContent = `At the end of the drive on ${dayAndTime(point.start)}. Point at a chart to see other drives.`;
    const x = this.x(this.cursor);
    for (const panel of this.panels) {
      panel.cursorLine.setAttribute("x1", x);
      panel.cursorLine.setAttribute("x2", x);
      panel.markers.forEach(({ key, marker, y }, n) => {
        const value = point[key];
        marker.setAttribute("visibility", value == null ? "hidden" : "visible");
        if (value != null) {
          marker.setAttribute("cx", x);
          marker.setAttribute("cy", y(value));
        }
        panel.values[n].textContent = value == null ? "none" : value.toFixed(panel.digits) + panel.unit;
      });
    }
  }

  pointAt(e) {
    if (!this.points.length) return;
    const x = e.clientX - this.element.getBoundingClientRect().left;
    let nearest = 0;
    for (let i = 1; i < this.points.length; i++) if (Math.abs(this.x(i) - x) < Math.abs(this.x(nearest) - x)) nearest = i;
    this.moveCursor(nearest);
  }
}

export class TuningView {
  constructor() {
    this.speed = null;
    this.road = "all";
    this.car = null;
    this.showAll = false;
    this.open = new Set();

    this.filters = h("div");
    this.charts = h("section", { class: "card" });
    this.versionList = h("div");
    this.learned = new LearnedCharts();
    this.learnedCard = h("section", { class: "card" }, h("h2", {}, "Learned values"),
      h("p", { class: "muted" }, "What openpilot worked out about the car by itself, one point per drive."), this.learned.element, this.learned.when);
    this.element = h("div", { hidden: true }, this.filters, this.charts, this.versionList, this.learnedCard);
    // Opening a version changes the height, and rendering again would clear the drive that's picked
    new ResizeObserver(() => this.data && this.charts.clientWidth !== this.width && this.renderCharts()).observe(this.element);
  }

  update(data) {
    this.data = data;
    this.cars = [...new Set([...data.versions.map((v) => v.car), ...data.learned.map((d) => d.car).reverse()])];
    if (!this.cars.includes(this.car)) this.car = this.cars[0];
    this.element.hidden = !this.cars.length;
    if (this.cars.length) this.render();
  }

  set(changes) {
    Object.assign(this, changes);
    this.render();
  }

  render() {
    const versions = this.data.versions.filter((version) => version.car === this.car);
    const drives = versions.flatMap((version) => version.drives);
    this.speed ??= SPEEDS.map(({ key }) => ({ key, ...sum(this.cellsAt(drives, key, "all")) })).sort((a, b) => b.seconds - a.seconds)[0].key;

    this.versions = versions.map((version) => ({
      ...version, name: versionName(version), key: versionKey(version), total: sum(this.cellsAt(version.drives)),
      drives: version.drives.map((drive) => ({ ...drive, total: sum(this.cellsAt([drive])) })),
    }));
    const hidden = this.versions.length - NEWEST;
    this.shown = this.showAll ? this.versions : this.versions.slice(0, NEWEST);

    this.filters.replaceChildren(
      this.cars.length > 1 ? h("div", { class: "controls", role: "group", "aria-label": "Car" },
        ...choices(this.cars.map((car) => [car, car.replaceAll("_", " ")]), (car) => car === this.car, (car) => this.set({ car, speed: null }))) : "",
      h("div", { class: "controls", role: "group", "aria-label": "Speed" },
        ...choices(SPEEDS.map(({ key, mph, kph }) => [key, this.data.metric ? kph : mph]), (key) => key === this.speed, (speed) => this.set({ speed }))),
      h("div", { class: "controls", role: "group", "aria-label": "Road" },
        ...choices(ROADS.map(({ key, label }) => [key, label]), (key) => key === this.road, (road) => this.set({ road }))));

    this.versionList.replaceChildren(
      hidden > 0 ? h("button", { onclick: () => this.set({ showAll: !this.showAll }) },
        this.showAll ? "Show only the newest versions" : `Show ${plural(hidden, "older version")}`) : "",
      this.shown.length ? h("ul", { class: "rows" }, ...this.shown.map((version) => this.versionRow(version))) : "");
    this.renderCharts();
  }

  cellsAt(drives, speed = this.speed, road = this.road) {
    const names = ROADS.find(({ key }) => key === road).cells.map((name) => `${speed}-${name}`);
    return drives.flatMap(({ cells }) => names.map((name) => cells[name]).filter(Boolean));
  }

  versionRow(version) {
    const url = commitUrl(version);
    const details = h("details", { open: this.open.has(version.key) },
      h("summary", {}, version.name, h("br"),
        h("span", { class: "muted" }, `${plural(version.drives.length, "drive")}, ${duration(version.total.seconds)} of steering with these filters`)),
      h("p", { class: "muted" }, `Branch ${version.branch || "unknown"}. `, url && h("a", { href: url, target: "_blank", rel: "noopener" }, "See the commit")),
      h("div", { class: "scroll" }, h("table", {},
        h("thead", {}, h("tr", {}, ...["Drive", "Time", "Angle °", "Lateral m/s²", "Overrides"].map((name) => h("th", { scope: "col" }, name)))),
        h("tbody", {}, ...version.drives.map((drive) => h("tr", {},
          h("th", { scope: "row" }, drive.stored ? h("a", { href: `#${drive.id}` }, dayAndTime(drive.start)) : dayAndTime(drive.start)),
          h("td", {}, duration(drive.total.seconds)),
          h("td", {}, valueText(METRICS[0], drive.total)),
          h("td", {}, valueText(METRICS[1], drive.total)),
          h("td", {}, drive.total.overrides)))))));
    details.addEventListener("toggle", () => details.open ? this.open.add(version.key) : this.open.delete(version.key));
    return h("li", { class: "version" }, details);
  }

  renderCharts() {
    this.width = this.charts.clientWidth;
    const learned = this.data.learned.filter((drive) => drive.car === this.car);
    this.learnedCard.hidden = !learned.length;
    if (learned.length) this.learned.update(learned);

    const metrics = METRICS.filter((metric) => this.shown.some(({ total }) => Number.isFinite(metric.value(total))));
    this.charts.replaceChildren(
      h("h2", {}, "Compare versions"),
      h("p", { class: "muted" }, metrics.length
        ? "Lower is better. Errors are how far the car was from what openpilot asked for, with hands off the wheel."
        : "No steering was logged with these filters."),
      metrics.length ? h("div", { class: "legend muted" },
        h("span", {}, s("svg", { class: "swatch", width: 6, height: 14, "aria-hidden": "true" }, s("rect", { width: 4, height: 14, rx: 2, fill: "var(--single)" })), "Version average"),
        h("span", {}, s("svg", { class: "swatch", width: 10, height: 10, "aria-hidden": "true" }, s("circle", { cx: 5, cy: 5, r: 4, fill: "var(--muted)", opacity: 0.5 })), "One drive")) : "",
      ...metrics.map((metric) => this.renderMetric(metric)));
  }

  renderMetric(metric) {
    const width = this.width - 32;
    const rows = this.shown.map((version) => ({
      version,
      average: version.total.seconds >= MIN_VERSION_S ? metric.value(version.total) : NaN,
      drives: version.drives.filter((drive) => drive.total.seconds >= MIN_DRIVE_S && Number.isFinite(metric.value(drive.total))),
    }));
    const values = rows.flatMap(({ average, drives }) => [average, ...drives.map((drive) => metric.value(drive.total))]).filter(Number.isFinite);
    const { ticks, digits } = niceTicks(0, Math.max(metric.minRange, ...values) * 1.05, 4);
    const high = Math.max(ticks.at(-1), ...values);
    const x = (value) => TRACK.pad + value / high * (width - 2 * TRACK.pad);
    const readout = h("p", { class: "muted readout", role: "status" });
    const grid = (y2) => ticks.map((tick) => s("line", { x1: x(tick), x2: x(tick), y1: 0, y2, stroke: tick ? "var(--grid)" : "var(--axis)" }));

    return h("div", { class: "metric" }, h("h3", {}, metric.title),
      ...rows.map(({ version, average, drives }) => {
        const middle = TRACK.height / 2;
        const dots = drives.map((drive) => s("circle", { cx: x(metric.value(drive.total)), cy: middle, r: 4, fill: "var(--muted)", opacity: 0.5 }));
        const track = s("svg", { height: TRACK.height, viewBox: `0 0 ${width} ${TRACK.height}`, "aria-hidden": "true" }, ...grid(TRACK.height), ...dots,
          Number.isFinite(average) && s("rect", { x: x(average) - 2, y: 1, width: 4, height: TRACK.height - 2, rx: 2, fill: "var(--single)", stroke: "var(--surface)", "stroke-width": 2, "paint-order": "stroke" }));
        const pick = (e) => {
          const at = e.clientX - track.getBoundingClientRect().left;
          const distances = drives.map((drive) => Math.abs(x(metric.value(drive.total)) - at));
          const nearest = distances.indexOf(Math.min(...distances));
          dots.forEach((dot, i) => dot.setAttribute("opacity", i === nearest && distances[i] <= HIT_PX ? 1 : 0.5));
          if (!(distances[nearest] <= HIT_PX)) return;
          const drive = drives[nearest];
          readout.replaceChildren(`${valueText(metric, drive.total)}${metric.unit} on ${dayAndTime(drive.start)}, ${duration(drive.total.seconds)} of steering. `,
            drive.stored ? h("a", { href: `#${drive.id}` }, "Open drive") : "");
        };
        track.addEventListener("pointermove", pick);
        track.addEventListener("pointerdown", pick);
        return h("div", { class: "track" },
          h("span", { class: "name" }, version.name),
          h("b", {}, Number.isFinite(average) ? average.toFixed(metric.digits) + metric.unit : h("span", { class: "muted" }, "Too little driving")),
          track);
      }),
      s("svg", { height: 18, viewBox: `0 0 ${width} 18`, "aria-hidden": "true" },
        ...ticks.map((tick) => s("text", { x: x(tick), y: 13, "text-anchor": !tick ? "start" : x(tick) > width - 24 ? "end" : "middle" }, tick.toFixed(digits)))),
      readout);
  }
}
