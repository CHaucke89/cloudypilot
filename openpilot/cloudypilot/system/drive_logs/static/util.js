const SVG_NS = "http://www.w3.org/2000/svg";

function build(node, attributes, children) {
  for (const [name, value] of Object.entries(attributes)) {
    if (name.startsWith("on")) node.addEventListener(name.slice(2), value);
    else if (value === true) node.setAttribute(name, "");
    else if (value !== false && value != null) node.setAttribute(name, value);
  }
  node.append(...children.filter((child) => child != null && child !== false));
  return node;
}

export const h = (tag, attributes = {}, ...children) => build(document.createElement(tag), attributes, children);
export const s = (tag, attributes = {}, ...children) => build(document.createElementNS(SVG_NS, tag), attributes, children);

export async function api(path) {
  let response;
  try {
    response = await fetch(path);
  } catch {
    throw new Error("Can't reach the device. Check that you're on the same network.");
  }
  if (response.ok) return response.json();
  const body = await response.json().catch(() => null);
  const message = body?.error ?? (response.status === 404 ? "This drive is no longer on the device." : "The device couldn't answer.");
  throw Object.assign(new Error(message), { status: response.status });
}

export function segmented(label, options, onChoose) {
  return h("div", { class: "segmented", role: "group", "aria-label": label },
    ...options.map(([key, text]) => h("button", { "data-key": key, onclick: () => onChoose(key) }, text)));
}

export function press(group, key) {
  for (const button of group.children) button.setAttribute("aria-pressed", String(button.dataset.key === String(key)));
}

export const plural = (count, noun) => `${count} ${noun}${count === 1 ? "" : "s"}`;

export function clock(t, digits = 0) {
  const seconds = digits ? Number(t.toFixed(digits)) : Math.floor(t);
  return `${Math.floor(seconds / 60)}:${(seconds % 60).toFixed(digits).padStart(digits ? digits + 3 : 2, "0")}`;
}

export function duration(seconds) {
  const minutes = Math.round(seconds / 60);
  return minutes < 60 ? `${minutes} min` : `${Math.floor(minutes / 60)} h ${minutes % 60} min`;
}

export function niceTicks(low, high, count) {
  const raw = (high - low) / count;
  const magnitude = 10 ** Math.floor(Math.log10(raw));
  const step = [1, 2, 5, 10].map((m) => m * magnitude).find((candidate) => candidate >= raw);
  const ticks = [];
  for (let i = Math.ceil(low / step); i * step <= high + 1e-9; i++) ticks.push(i * step);
  return { ticks, digits: Math.max(0, -Math.floor(Math.log10(step) + 1e-9)) };
}

const REASONS = {
  pedalPressed: "Pedal pressed",
  buttonCancel: "Cancel button",
  steerDisengage: "Steering wheel override",
  pcmDisable: "Car's cruise turned off",
  lkasDisable: "Lane keeping button",
  silentLkasDisable: "Steering paused",
  parkBrake: "Parking brake",
  steerUnavailable: "Steering fault",
  steerTempUnavailable: "Steering temporarily unavailable",
};

const sentence = (name) => {
  const words = name.replace(/([A-Z])/g, " $1").toLowerCase();
  return words.charAt(0).toUpperCase() + words.slice(1);
};

const LOST = {
  "full-off": "Steering and cruise off",
  "full-steering": "Cruise off, still steering",
  "full-cruise": "Steering off, cruise still on",
  "steering-off": "Steering off",
  "cruise-off": "Cruise off",
  "steering-cruise": "Steering off, cruise on",
  "cruise-steering": "Cruise off, steering on",
};

const SHAPES = {
  disengagement: () => s("rect", { x: 1, y: 1, width: 10, height: 10, rx: 1 }),
  alert: () => s("path", { d: "M6 0.5 L11.7 11 H0.3 Z" }),
  error: () => s("circle", { cx: 6, cy: 6, r: 5 }),
};

export function marker(kind, color) {
  return (attributes = { class: "mark" }, ...children) =>
    s("svg", { width: 12, height: 12, viewBox: "0 0 12 12", fill: `var(--${color})`, "aria-hidden": "true", ...attributes }, SHAPES[kind](), ...children);
}

export function describe(drive) {
  const events = [
    ...drive.disengagements.map((d) => ({
      kind: "disengagement", t: d.t, mark: marker("disengagement", d.by === "system" ? "critical" : "driver"),
      title: d.reason ? (REASONS[d.reason] ?? sentence(d.reason)) : "Disengaged, no reason logged",
      detail: [LOST[`${d.from}-${d.to}`], d.by === "system" ? "by the system" : d.by === "driver" ? "by the driver" : ""].filter(Boolean).join(", "),
    })),
    ...drive.alerts.map((a) => ({
      kind: "alert", t: a.t, mark: marker("alert", a.level),
      title: a.title || sentence(a.type.split("/")[0]),
      detail: [a.level === "critical" ? "Critical" : "Warning", a.text].filter(Boolean).join(": "),
    })),
    ...drive.errors.map((e) => ({
      kind: "error", t: e.t, mark: marker("error", "serious"), traceback: e.traceback,
      title: e.message,
      detail: [e.daemon, e.source, e.count > 1 ? `${e.count} times this minute` : ""].filter(Boolean).join(", "),
    })),
  ];
  for (const event of events) event.key = `${event.kind}-${event.t}-${event.title}`;
  return events.sort((a, b) => a.t - b.t);
}
