import { duration, h, niceTicks, plural, press, s, segmented } from "./util.js";

const SPEEDS = [
  { key: "slow", mph: "Under 25 mph", kph: "Under 40 km/h" },
  { key: "medium", mph: "25 to 50 mph", kph: "40 to 80 km/h" },
  { key: "fast", mph: "Over 50 mph", kph: "Over 80 km/h" },
];
const ROADS = [
  { key: "all", label: "All roads", cells: ["straight", "curve"] },
  { key: "straight", label: "Straight", cells: ["straight"] },
  { key: "curve", label: "Curves", cells: ["curve"] },
];
const METRICS = [
  { title: "Steering angle error", short: "Angle", unit: "°", digits: 2, minRange: 0.5, total: "angleError", per: "angleSamples",
    about: "How far the wheel was from the requested angle, hands off." },
  { title: "Lateral acceleration error", short: "Lateral", unit: " m/s²", digits: 3, minRange: 0.05, total: "accelError", per: "accelSamples",
    about: "How far the car's turning was from the request, hands off." },
  { title: "Wheel overrides", short: "Overrides", unit: " per hour", digits: 1, minRange: 2, total: "overrides", per: "seconds", scale: 3600,
    about: "How often you turned the wheel yourself while it was steering." },
];
const LEARNED = [
  { title: "Steer ratio", unit: "", digits: 2, minRange: 1, series: [
    { name: "Learned", key: "steerRatio", color: "single" }, { name: "Custom, used instead", key: "customSteerRatio", color: "sent" }] },
  { title: "Angle offset", unit: "°", digits: 2, minRange: 1, series: [{ key: "angleOffset", color: "single" }] },
  { title: "Tire stiffness", note: "1 is the car's default", unit: "", digits: 3, minRange: 0.1, series: [{ key: "stiffness", color: "single" }] },
  { title: "Steering delay", unit: " s", digits: 3, minRange: 0.1, series: [{ key: "delay", color: "single" }] },
];
const MIN_VERSION_S = 60;
const MIN_DRIVE_S = 180;
// Drives on the same version differ by about this much
const SAME_BELOW = 0.03;
const NEWEST_ROWS = 6;
const NEWEST_COLUMNS = 16;
const PAIR = { height: 28, pad: 8 };
const TREND = { left: 40, right: 8, top: 10, plot: 170, height: 196 };
const LEARNED_PLOT = { left: 40, right: 12, top: 8, plot: 122, height: 144 };
const HIT_PX = 12;
const MIN_TICK_PX = 20;

const day = (epoch) => new Date(epoch * 1000).toLocaleDateString([], { month: "short", day: "numeric" });
const dayAndTime = (epoch) => new Date(epoch * 1000).toLocaleString([], { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });
const versionKey = (version) => [version.car, version.commit, version.modified, ...version.settings].join("|");

function commitUrl({ remote, commit }) {
  const repo = remote.match(/github\.com[/:]([\w.-]+\/[\w.-]+?)(\.git)?$/)?.[1];
  return repo && `https://github.com/${repo}/commit/${commit}`;
}

function sum(cells) {
  const total = { seconds: 0, overrides: 0, angleError: 0, angleSamples: 0, accelError: 0, accelSamples: 0 };
  for (const cell of cells) for (const key of Object.keys(total)) total[key] += cell[key];
  return total;
}

const valueOf = (metric, cell) => cell[metric.total] / cell[metric.per] * (metric.scale ?? 1);

function valueText(metric, cell) {
  const value = valueOf(metric, cell);
  return Number.isFinite(value) ? value.toFixed(metric.digits) : "none";
}

function cellsAt(drives, speed, road) {
  const names = ROADS.find(({ key }) => key === road).cells.map((name) => `${speed}-${name}`);
  return drives.flatMap(({ cells }) => names.map((name) => cells[name]).filter(Boolean));
}

// Each condition counts the same for both versions, so more highway driving on one of them doesn't make it look better
function matchedChange(metric, conditions) {
  let now = 0;
  let before = 0;
  let matched = 0;
  for (const { current, baseline } of conditions) {
    const values = [current, baseline].map((cell) => valueOf(metric, cell));
    if (Math.min(current.seconds, baseline.seconds) < MIN_VERSION_S || !values.every(Number.isFinite)) continue;
    const weight = current[metric.per] + baseline[metric.per];
    now += values[0] * weight;
    before += values[1] * weight;
    matched++;
  }
  if (!matched) return null;
  if (!now && !before) return 0;
  return before ? now / before - 1 : Infinity;
}

function changeText(change) {
  if (change === null) return ["", "Too little to compare", ""];
  if (change === Infinity) return ["worse", "Up from none", "on"];
  if (Math.abs(change) < SAME_BELOW) return ["", "About the same", "as"];
  return change < 0 ? ["better", `${Math.round(-change * 100)}% lower`, "than"] : ["worse", `${Math.round(change * 100)}% higher`, "than"];
}

function dot(x, y, isCurrent) {
  return isCurrent ? s("circle", { cx: x, cy: y, r: 6, class: "current" }) : s("circle", { cx: x, cy: y, r: 5, class: "baseline" });
}

class LearnedCharts {
  constructor() {
    this.plots = h("div", { class: "panels four", tabindex: 0, role: "group", "aria-label": "Learned values. Use the left and right arrow keys to go through drives." });
    this.when = h("p", { class: "muted" });
    this.element = h("section", { class: "plate" },
      h("header", {}, h("h2", {}, "Learned by the car"), this.when), this.plots);
    this.plots.addEventListener("pointermove", (e) => this.pointAt(e));
    this.plots.addEventListener("pointerdown", (e) => this.pointAt(e));
    this.plots.addEventListener("keydown", (e) => {
      const direction = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
      if (!direction) return;
      e.preventDefault();
      this.moveCursor(this.cursor + direction);
    });
    this.points = [];
  }

  update(points) {
    if (points.length !== this.points.length) this.cursor = points.length - 1;
    this.points = points;
    this.render();
  }

  x(i) {
    const { left, right } = LEARNED_PLOT;
    const first = this.points[0].start;
    const span = this.points.at(-1).start - first;
    const width = this.width - left - right;
    return left + (span ? (this.points[i].start - first) / span * width : width / 2);
  }

  render() {
    this.element.hidden = !this.points.length;
    if (!this.points.length) return;
    this.panels = LEARNED.map((panel) => ({ ...panel, series: panel.series.filter(({ key }) => this.points.some((p) => p[key] != null)) }))
      .filter((panel) => panel.series.length);
    for (const panel of this.panels) {
      const isNamed = panel.series.length > 1;
      panel.values = panel.series.map(() => h("b"));
      panel.svg = s("svg", { height: LEARNED_PLOT.height, "aria-hidden": "true" });
      panel.element = h("div", { class: "panel" }, h("h3", {}, panel.title),
        h("div", { class: "legend" }, ...panel.series.map(({ name, color }, i) =>
          h("span", {}, isNamed && h("span", { class: "key", style: `border-color: var(--${color})` }), isNamed && `${name} `, panel.values[i])),
          panel.note && h("span", { class: "muted" }, panel.note)),
        panel.svg);
    }
    this.plots.replaceChildren(...this.panels.map(({ element }) => element));
    this.width = this.panels[0]?.svg.clientWidth;
    if (!this.width) return;
    for (const panel of this.panels) this.draw(panel);
    this.moveCursor(this.cursor);
  }

  draw(panel) {
    const { left, top, plot, height } = LEARNED_PLOT;
    const right = this.width - LEARNED_PLOT.right;
    const values = panel.series.flatMap(({ key }) => this.points.map((p) => p[key]).filter((value) => value != null));
    let low = Math.min(...values);
    let high = Math.max(...values);
    const padding = Math.max((panel.minRange - (high - low)) / 2, (high - low) * 0.1);
    low -= padding;
    high += padding;
    const y = (value) => plot - (value - low) / (high - low) * (plot - top);

    const { ticks, digits } = niceTicks(low, high, 4);
    const grid = ticks.flatMap((tick) => [
      s("line", { x1: left, x2: right, y1: y(tick), y2: y(tick), stroke: "var(--grid)" }),
      s("text", { x: left - 6, y: y(tick) + 4, "text-anchor": "end" }, tick.toFixed(digits)),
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

    const dates = [
      s("text", { x: left, y: height - 4 }, day(this.points[0].start)),
      this.points.length > 1 && s("text", { x: right, y: height - 4, "text-anchor": "end" }, day(this.points.at(-1).start)),
    ].filter(Boolean);
    panel.cursorLine = s("line", { y1: top, y2: plot, stroke: "var(--axis)" });
    panel.svg.setAttribute("viewBox", `0 0 ${this.width} ${height}`);
    panel.svg.replaceChildren(...grid, panel.cursorLine, ...lines, ...panel.markers.map(({ marker }) => marker), ...dates);
  }

  moveCursor(i) {
    this.cursor = Math.max(0, Math.min(this.points.length - 1, i));
    const point = this.points[this.cursor];
    this.when.textContent = `At the end of the drive on ${dayAndTime(point.start)}.`;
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
    const panel = this.panels?.find(({ element }) => element.contains(e.target));
    if (!panel || !this.width) return;
    const x = e.clientX - panel.svg.getBoundingClientRect().left;
    let nearest = 0;
    for (let i = 1; i < this.points.length; i++) if (Math.abs(this.x(i) - x) < Math.abs(this.x(nearest) - x)) nearest = i;
    this.moveCursor(nearest);
  }
}

export class TuningView {
  constructor() {
    this.car = null;
    this.speed = null;
    this.road = "all";
    this.current = null;
    this.baseline = null;
    this.showAll = false;
    this.open = new Set();

    this.cars = h("div", { class: "controls" });
    this.versus = h("section", { class: "versus" });
    this.versus.addEventListener("focusout", (e) => this.isVersusStale && !this.versus.contains(e.relatedTarget) && this.renderVersus());
    this.pairs = h("section", { class: "plate" });
    this.filters = h("div", { class: "controls" });
    this.trends = h("div", { class: "panels three" });
    this.table = h("div", { class: "scroll" });
    this.history = h("section", { class: "plate" }, h("header", {}, h("h2", {}, "Every version"), this.filters), this.trends, this.table);
    this.learned = new LearnedCharts();
    this.element = h("div", { class: "tuning", hidden: true }, this.cars, this.versus, this.pairs, this.history, this.learned.element);
    // Opening a version changes the height, and rendering again would clear the drive that's picked
    new ResizeObserver(() => this.data && this.element.clientWidth !== this.width && this.renderCharts()).observe(this.element);
  }

  update(data) {
    if (!this.data) this.addFilters(data.metric);
    this.data = data;
    const cars = [...new Set([...data.versions.map((v) => v.car), ...data.learned.map((d) => d.car).reverse()])];
    if (!cars.includes(this.car)) this.car = cars[0];
    this.element.hidden = !cars.length;
    this.cars.hidden = cars.length < 2;
    const choice = segmented("Car", cars.map((car) => [car, car.replaceAll("_", " ")]), (car) => {
      press(choice, car);
      this.set({ car, speed: null, current: null, baseline: null });
    });
    press(choice, this.car);
    this.cars.replaceChildren(choice);
    // Replacing an open version picker would close it
    if (cars.length) this.render(this.versus.contains(document.activeElement));
  }

  addFilters(metric) {
    this.speeds = segmented("Speed", SPEEDS.map(({ key, mph, kph }) => [key, metric ? kph : mph]), (speed) => this.set({ speed }));
    this.roads = segmented("Road", ROADS.map(({ key, label }) => [key, label]), (road) => this.set({ road }));
    this.filters.append(this.speeds, this.roads);
  }

  set(changes) {
    Object.assign(this, changes);
    this.render();
  }

  render(keepVersus = false) {
    const firstDrive = (version) => Math.min(...version.drives.map(({ start }) => start));
    this.versions = this.data.versions.filter((version) => version.car === this.car)
      .sort((a, b) => firstDrive(a) - firstDrive(b))
      .map((version, i) => ({ ...version, number: i + 1, key: versionKey(version), date: day(version.commitDate ?? firstDrive(version)) }));
    const drives = this.versions.flatMap((version) => version.drives);
    this.speed ??= SPEEDS.map(({ key }) => ({ key, ...sum(cellsAt(drives, key, "all")) })).sort((a, b) => b.seconds - a.seconds)[0].key;
    press(this.speeds, this.speed);
    press(this.roads, this.road);

    for (const version of this.versions) {
      version.total = sum(cellsAt(version.drives, this.speed, this.road));
      version.drives = version.drives.map((drive) => ({ ...drive, total: sum(cellsAt([drive], this.speed, this.road)) }));
    }

    const find = (key) => this.versions.find((version) => version.key === key);
    this.now = find(this.current) ?? this.versions.at(-1);
    this.before = find(this.baseline) ?? this.versions.filter((version) => version !== this.now && version.number < this.now.number).at(-1)
      ?? this.versions.find((version) => version !== this.now);
    for (const element of [this.versus, this.pairs, this.history]) element.hidden = !this.versions.length;
    if (this.versions.length) {
      this.isVersusStale = keepVersus;
      if (!keepVersus) this.renderVersus();
      this.renderTable();
    }
    this.renderCharts();
  }

  pick(key, role) {
    const other = role === "current" ? "baseline" : "current";
    const shown = { current: this.now.key, baseline: this.before?.key };
    // Picking the version on the other side swaps them
    if (shown[other] === key) shown[other] = shown[role];
    this.set({ ...shown, [role]: key });
  }

  renderCharts() {
    this.width = this.element.clientWidth;
    if (!this.width) return;
    if (this.versions.length) {
      this.renderPairs();
      this.renderTrends();
    }
    this.learned.update(this.data.learned.filter((drive) => drive.car === this.car));
  }

  renderVersus() {
    this.isVersusStale = false;
    const focused = this.versus.contains(document.activeElement) && document.activeElement.name;
    const side = (version, other, role) => {
      const url = commitUrl(version);
      const commit = version.commit.slice(0, 7) + (version.modified ? " with local changes" : "");
      const select = h("select", { name: role, "aria-label": role === "current" ? "Version" : "Compare with", onchange: (e) => this.pick(e.target.value, role) },
        ...this.versions.toReversed().map(({ key, number, date, settings }) =>
          h("option", { value: key, selected: key === version.key }, [`Version ${number}`, date, ...settings].join(", "))));
      return h("div", { class: "side" },
        h("div", { class: "pick" }, s("svg", { width: 18, height: 18, "aria-hidden": "true" }, dot(9, 9, role === "current")),
          h("span", {}, `Version ${version.number}, ${version.date}`),
          ...(this.versions.length > 1 ? [h("span", { class: "chevron", "aria-hidden": "true" }), select] : [])),
        h("ul", { class: "settings" }, ...(version.settings.length ? version.settings : ["Default settings"]).map((setting) =>
          h("li", { class: other && !other.settings.includes(setting) ? "" : "muted" }, setting))),
        h("p", { class: "muted" }, `${plural(version.drives.length, "drive")}, ${version.branch || "unknown branch"}, `,
          url ? h("a", { href: url, target: "_blank", rel: "noopener" }, commit) : commit));
    };
    this.versus.replaceChildren(side(this.now, this.before, "current"),
      ...(this.before ? [h("span", { class: "against" }, "against"), side(this.before, this.now, "baseline")]
        : [h("p", { class: "muted against" }, "Drive with another version or setting to compare it with this one.")]));
    if (focused) this.versus.querySelector(`select[name="${focused}"]`)?.focus();
  }

  renderPairs() {
    const conditions = SPEEDS.map(({ key, mph, kph }) => ({
      title: this.data.metric ? kph : mph,
      rows: ROADS.slice(1).map(({ key: road, label }) => ({
        label, current: sum(cellsAt(this.now.drives, key, road)), baseline: sum(cellsAt(this.before?.drives ?? [], key, road)),
      })),
    }));
    const rows = conditions.flatMap((condition) => condition.rows);

    const panels = METRICS.map((metric) => {
      const value = (cell) => cell.seconds >= MIN_VERSION_S ? valueOf(metric, cell) : NaN;
      const values = rows.flatMap(({ current, baseline }) => [value(current), value(baseline)]).filter(Number.isFinite);
      if (!values.length) return null;
      const high = Math.max(metric.minRange, ...values) * 1.02;
      const [tone, text, joiner] = this.before ? changeText(matchedChange(metric, rows)) : ["", "", ""];
      const tracks = [];
      const shown = (number) => Number.isFinite(number) ? number.toFixed(metric.digits) : "–";
      const body = conditions.flatMap(({ title, rows: roads }) => [
        h("div", { class: "speed" }, title),
        ...roads.map(({ label, current, baseline }) => {
          const now = value(current);
          const before = value(baseline);
          const track = s("svg", { height: PAIR.height, "aria-hidden": "true" });
          tracks.push({ track, now, before });
          return h("div", { class: "pair-row" }, h("span", {}, h("span", { class: "visually-hidden" }, `${title}, `), label), track,
            h("b", {}, shown(now)), this.before ? h("span", { class: "muted" }, shown(before)) : "");
        }),
      ]);
      const draw = () => {
        const width = tracks[0].track.clientWidth;
        const x = (number) => PAIR.pad + number / high * (width - 2 * PAIR.pad);
        const middle = PAIR.height / 2;
        for (const { track, now, before } of tracks) {
          const both = Number.isFinite(now) && Number.isFinite(before);
          const isSame = both && Math.abs(now - before) < before * SAME_BELOW;
          track.setAttribute("viewBox", `0 0 ${width} ${PAIR.height}`);
          track.replaceChildren(
            s("line", { x1: x(0), x2: width - PAIR.pad, y1: middle, y2: middle, stroke: "var(--grid)" }),
            ...(both ? [s("line", { x1: x(before), x2: x(now), y1: middle, y2: middle, "stroke-width": 4, class: isSame ? "same" : now < before ? "better" : "worse" })] : []),
            ...(Number.isFinite(before) ? [dot(x(before), middle, false)] : []),
            ...(Number.isFinite(now) ? [dot(x(now), middle, true)] : []));
        }
      };
      return { draw, element: h("div", { class: "panel" }, h("h3", {}, metric.title, h("span", { class: "unit" }, ` ${metric.unit.trim()}`)),
        h("p", { class: `change ${tone}` }, text, joiner && h("span", { class: "than" }, ` ${joiner} v${this.before.number}`)), h("p", { class: "muted about" }, metric.about),
        h("div", { class: "pair-row columns" }, h("span"), h("span"),
          h("span", { class: "muted" }, `v${this.now.number}`), this.before ? h("span", { class: "muted" }, `v${this.before.number}`) : ""),
        ...body) };
    }).filter(Boolean);

    const isShort = rows.some(({ current, baseline }) => current.seconds < MIN_VERSION_S || (this.before && baseline.seconds < MIN_VERSION_S));
    this.pairs.hidden = !panels.length;
    this.pairs.replaceChildren(
      h("header", {}, h("h2", {}, "By speed and road"), this.before && h("div", { class: "legend" },
        isShort && h("span", { class: "muted" }, "– means under a minute of driving"),
        h("span", {}, h("span", { class: "key band better" }), "Better"), h("span", {}, h("span", { class: "key band worse" }), "Worse"))),
      h("div", { class: "panels three" }, ...panels.map(({ element }) => element)));
    for (const { draw } of panels) draw();
  }

  renderTrends() {
    const versions = this.versions.slice(-NEWEST_COLUMNS);
    const metrics = METRICS.filter((metric) => versions.some(({ total }) => total.seconds >= MIN_VERSION_S && Number.isFinite(valueOf(metric, total))));
    const panels = metrics.map((metric) => {
      const svg = s("svg", { class: "trend", height: TREND.height, "aria-hidden": "true" });
      const readout = h("p", { class: "readout muted" });
      return { metric, svg, readout, element: h("div", { class: "panel" }, h("h3", {}, metric.title), readout, svg) };
    });
    this.trends.replaceChildren(...(panels.length ? panels.map(({ element }) => element) : [h("p", { class: "muted" }, "There's less than a minute of steering with these filters.")]));
    for (const panel of panels) this.drawTrend(panel, versions);
  }

  drawTrend({ metric, svg, readout }, versions) {
    const { left, right, top, plot, height } = TREND;
    const width = svg.clientWidth;
    const column = (width - left - right) / versions.length;
    const center = (i) => left + (i + 0.5) * column;
    const rows = versions.map((version) => ({
      version,
      average: version.total.seconds >= MIN_VERSION_S ? valueOf(metric, version.total) : NaN,
      drives: version.drives.filter((drive) => drive.total.seconds >= MIN_DRIVE_S && Number.isFinite(valueOf(metric, drive.total))),
    }));
    const values = rows.flatMap(({ average, drives }) => [average, ...drives.map((drive) => valueOf(metric, drive.total))]).filter(Number.isFinite);
    const { ticks, digits } = niceTicks(0, Math.max(metric.minRange, ...values) * 1.05, 4);
    const high = Math.max(ticks.at(-1), ...values);
    const y = (value) => plot - value / high * (plot - top);

    const roleOf = (version) => version === this.now ? "current" : version === this.before ? "baseline" : "other";
    const labelEvery = Math.ceil(MIN_TICK_PX / column);
    const barWidth = Math.min(28, column * 0.7);
    const highlight = s("rect", { y: 0, width: column, height, rx: 6, fill: "var(--hover)", visibility: "hidden" });
    const dots = [];
    const marks = rows.flatMap(({ version, average, drives }, i) => {
      const role = roleOf(version);
      const isLabeled = role !== "other" || (versions.length - 1 - i) % labelEvery === 0;
      return [
        ...drives.map((drive) => {
          const cy = y(valueOf(metric, drive.total));
          const mark = { i, drive, y: cy, node: s("circle", { cx: center(i), cy, r: 3.5, class: "one-drive" }) };
          dots.push(mark);
          return mark.node;
        }),
        Number.isFinite(average) && s("rect", { x: center(i) - barWidth / 2, y: y(average) - 2, width: barWidth, height: 4, rx: 2, class: `average ${role}` }),
        isLabeled && s("text", { x: center(i), y: height - 8, "text-anchor": "middle", class: role }, `v${version.number}`),
      ].filter(Boolean);
    });

    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    svg.replaceChildren(highlight,
      ...ticks.flatMap((tick) => [
        s("line", { x1: left, x2: width - right, y1: y(tick), y2: y(tick), stroke: tick ? "var(--grid)" : "var(--axis)" }),
        s("text", { x: left - 6, y: y(tick) + 4, "text-anchor": "end" }, tick.toFixed(digits)),
      ]), ...marks);

    const describe = (i, near) => {
      const { version, average } = rows[i];
      const shown = near ? valueText(metric, near.drive.total) : Number.isFinite(average) ? average.toFixed(metric.digits) : null;
      readout.replaceChildren(h("b", {}, shown ? shown + metric.unit : "Too little driving"),
        near ? ` on ${dayAndTime(near.drive.start)}` : ` average for version ${version.number}, ${version.date}`);
    };
    const reset = () => {
      highlight.setAttribute("visibility", "hidden");
      for (const { node } of dots) node.classList.remove("near");
      describe(Math.max(0, versions.indexOf(this.now)));
    };
    const at = (e) => Math.max(0, Math.min(rows.length - 1, Math.floor((e.clientX - svg.getBoundingClientRect().left - left) / column)));
    svg.addEventListener("pointermove", (e) => {
      const box = svg.getBoundingClientRect();
      const i = at(e);
      const [near] = dots.filter((mark) => mark.i === i).map((mark) => ({ ...mark, distance: Math.abs(mark.y - (e.clientY - box.top)) }))
        .filter(({ distance }) => distance <= HIT_PX).sort((a, b) => a.distance - b.distance);
      highlight.setAttribute("x", left + i * column);
      highlight.setAttribute("visibility", "visible");
      for (const { node } of dots) node.classList.toggle("near", node === near?.node);
      describe(i, near);
    });
    svg.addEventListener("pointerleave", reset);
    svg.addEventListener("click", (e) => this.pick(rows[at(e)].version.key, "current"));
    reset();
  }

  renderTable() {
    const newest = this.versions.toReversed();
    const hidden = newest.length - NEWEST_ROWS;
    const rows = this.showAll ? newest : newest.slice(0, NEWEST_ROWS);
    const numbers = (total) => [h("td", {}, duration(total.seconds)), ...METRICS.map((metric) => h("td", {}, valueText(metric, total)))];
    const toggle = (version) => {
      if (!this.open.delete(version.key)) this.open.add(version.key);
      this.renderTable();
      this.table.querySelector(`button[data-version="${version.number}"]`)?.focus();
    };
    this.table.replaceChildren(
      h("table", {},
        h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "Version"), h("th", { scope: "col", class: "text" }, "Settings"), h("th", { scope: "col" }, "Steering"),
          ...METRICS.map(({ short, unit }) => h("th", { scope: "col" }, `${short},${unit === "°" ? " °" : unit}`)))),
        ...rows.map((version) => {
          const isOpen = this.open.has(version.key);
          const role = version === this.now ? "current" : version === this.before ? "baseline" : null;
          return h("tbody", {}, h("tr", { class: "version" },
            h("th", { scope: "row" }, h("button", { class: "expand", "aria-expanded": String(isOpen), "data-version": version.number, onclick: () => toggle(version) },
              h("span", { class: "chevron", "aria-hidden": "true" }), `v${version.number}, ${version.date}`,
              role && s("svg", { width: 14, height: 14, "aria-hidden": "true" }, dot(7, 7, role === "current")))),
            h("td", { class: "text" }, version.settings.join(", ") || "Default settings"), ...numbers(version.total)),
          ...(isOpen ? version.drives.map((drive) => h("tr", { class: "drive-row" },
            h("th", { scope: "row", colspan: 2 }, drive.stored ? h("a", { href: `#${drive.id}` }, dayAndTime(drive.start)) : dayAndTime(drive.start)),
            ...numbers(drive.total))) : []));
        })),
      hidden > 0 ? h("button", { onclick: () => this.set({ showAll: !this.showAll }) },
        this.showAll ? "Show only the newest versions" : `Show ${plural(hidden, "older version")}`) : "");
  }
}
