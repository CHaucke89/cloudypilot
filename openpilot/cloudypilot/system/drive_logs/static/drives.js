import { Timeline, modeBands, modeLegend, steeringSeconds } from "./timeline.js";
import { SteeringView } from "./steering.js";
import { TuningView } from "./tuning.js";
import { api, clock, describe, duration, h, marker, plural, s } from "./util.js";

const POLL_MS = 1500;
const TUNING_POLL_MS = 5000;
const TUNING_PAGE = "tuning";
const STRIP = { y: 0, height: 14 };
// Long enough into the first engagement that the charts are full of steering
const FIRST_LOOK_S = 10;
const app = document.getElementById("app");
const sideBySide = matchMedia("(min-width: 1000px)");
let poll = 0;

function pollLater(load, delay = POLL_MS) {
  poll = setTimeout(load, delay);
}

const date = (epoch) => new Date(epoch * 1000).toLocaleDateString([], { weekday: "long", month: "long", day: "numeric" });
const time = (epoch) => new Date(epoch * 1000).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });

function show(title, current, ...children) {
  document.title = `${title} - cloudypilot`;
  const link = (href, label, page) => h("a", { href, "aria-current": page === current ? "page" : null }, label);
  app.replaceChildren(
    h("nav", {}, link("#", "Drives", "drives"), link(`#${TUNING_PAGE}`, "Steering tuning", TUNING_PAGE), h("a", { class: "away", href: "/" }, "Remote UI")),
    ...children);
}

const COUNTS = [
  ["disengagements", "Disengaged", marker("disengagement", "driver")],
  ["alerts", "Alerts", marker("alert", "warning")],
  ["errors", "Errors", marker("error", "serious")],
];

function driveStrip({ modes, span: [start, end] }, longest) {
  const length = end - start;
  const strip = s("svg", { class: "strip", viewBox: `0 0 ${length} ${STRIP.height}`, preserveAspectRatio: "none", "aria-hidden": "true",
    style: `width: max(8px, ${length / longest * 100}%)` });
  strip.append(s("rect", { ...STRIP, width: length, fill: "var(--track)" }), ...modeBands(modes ?? [], end, (t) => t - start, STRIP));
  return strip;
}

function driveRow(drive, longest) {
  const { counts, modes, span: [start, end] } = drive;
  const steering = modes && `${Math.round(steeringSeconds(modes, end) / (end - start) * 100)}%`;
  return h("li", {}, h("a", { class: "drive", href: `#${drive.id}` },
    h("span", { class: "start" }, time(drive.start)),
    h("span", { class: "length" }, duration(drive.minutes * 60)),
    h("span", { class: "road" }, driveStrip(drive, longest)),
    counts ? h("span", { class: "share" }, steering, h("span", { class: "unit" }, " steering")) : h("span", { class: "share muted" }, "Not read yet"),
    ...(counts ? COUNTS.map(([key, label, mark]) => h("span", { class: `count ${counts[key] ? "" : "none"}` },
      counts[key] ? mark() : null, String(counts[key]), h("span", { class: "visually-hidden" }, ` ${label.toLowerCase()}`))) : [])));
}

function driveList(drives) {
  const longest = Math.max(...drives.map(({ span: [start, end] }) => end - start));
  const days = new Map();
  for (const drive of drives) {
    const day = date(drive.start);
    days.set(day, [...(days.get(day) ?? []), drive]);
  }
  return [
    h("div", { class: "drive head", "aria-hidden": "true" }, h("span", {}, "Start"), h("span", { class: "length" }, "Length"),
      h("span", { class: "road legend" }, ...modeLegend(drives.flatMap((drive) => drive.modes ?? []))),
      h("span", { class: "share" }, "Steering"), ...COUNTS.map(([, label]) => h("span", { class: "count" }, label))),
    ...[...days].map(([day, rows]) => h("section", {}, h("h2", {}, day), h("ul", { class: "drives" }, ...rows.map((drive) => driveRow(drive, longest))))),
  ];
}

async function showDrives() {
  const isCurrent = pageGuard();
  const notice = h("p", { class: "muted notice", role: "status" }, "Loading drives…");
  const list = h("div", { class: "plate logbook", hidden: true });
  show("Drives", "drives", h("h1", {}, "Drives"), notice, list);

  const load = async () => {
    let result;
    try {
      result = await api("api/drives");
    } catch (error) {
      if (isCurrent()) {
        notice.textContent = error.message;
        pollLater(load);
      }
      return;
    }
    if (!isCurrent()) return;
    list.hidden = !result.drives.length;
    if (result.drives.length) list.replaceChildren(...driveList(result.drives));
    notice.textContent = !result.drives.length ? "No drives are stored on this device yet."
      : !result.parked ? "The car is on. New drives are read once it's parked."
      : result.reading ? "Reading recent drives…" : "";
    if (result.reading) pollLater(load);
  };
  await load();
}

const FILTERS = [["disengagement", "Disengaged"], ["alert", "Alerts"], ["error", "Errors"]];

function eventRow(event, isSelected, onSelect) {
  return h("li", {}, h("button", { class: "event", "aria-current": String(isSelected), onclick: () => onSelect(event) },
    event.mark(),
    h("span", { class: "time" }, clock(event.t)),
    h("span", { class: "message" }, h("span", { class: "clamp" }, event.title), h("span", { class: "muted" }, event.detail))));
}

async function showDrive(id) {
  const isCurrent = pageGuard();
  const title = h("h1", {}, "Drive");
  const subtitle = h("p", { class: "muted" });
  const notice = h("p", { class: "muted notice", role: "status" }, "Loading drive…");
  const list = h("ul");
  const scroller = h("div", { class: "scroller" }, list);
  const empty = h("p", { class: "muted empty" });
  const shown = new Set(FILTERS.map(([kind]) => kind));
  let events = [];
  let selected = null;
  let opened = false;

  const visible = () => events.filter((event) => shown.has(event.kind));
  const steering = new SteeringView(id, {
    step: (offset) => {
      const options = visible();
      let at = options.findIndex((event) => event.key === selected?.key);
      if (at < 0) {
        const after = options.findIndex((event) => event.t > steering.center);
        at = (after < 0 ? options.length : after) - (offset > 0 ? 1 : 0);
      }
      const next = options[at + offset];
      if (next) select(next);
    },
    onRange: (center, span) => timeline.select(center, span),
  });
  const timeline = new Timeline({ onEvent: (event) => select(event), onTime: (t) => select(null, t) });

  const filters = FILTERS.map(([kind, label]) => {
    const count = h("b");
    const button = h("button", {
      "aria-pressed": "true",
      onclick: () => {
        if (!shown.delete(kind)) shown.add(kind);
        button.setAttribute("aria-pressed", String(shown.has(kind)));
        renderList();
      },
    }, `${label} `, count);
    return { kind, count, button };
  });

  const renderList = () => {
    const options = visible();
    list.replaceChildren(...options.map((event) => eventRow(event, event.key === selected?.key, select)));
    empty.textContent = options.length ? "" : "Nothing to show for this drive.";
    for (const { kind, count } of filters) count.textContent = events.filter((event) => event.kind === kind).length;
  };

  const open = (event, t = event.t) => {
    opened = true;
    selected = event;
    renderList();
    steering.show(t, event);
    const row = list.querySelector('[aria-current="true"]');
    if (row && sideBySide.matches) scroller.scrollTop = row.offsetTop - (scroller.clientHeight - row.offsetHeight) / 2;
  };

  const select = (event, t) => {
    open(event, t);
    if (!sideBySide.matches) steering.element.scrollIntoView({ block: "start" });
  };

  const openFirst = (drive) => {
    const first = events.find(({ kind }) => kind === "disengagement") ?? events.find(({ kind }) => kind === "alert");
    const engaged = drive.modes.find(([, mode]) => mode === "full" || mode === "steering");
    if (first) open(first);
    else if (engaged) open(null, engaged[0] + FIRST_LOOK_S);
  };

  const review = h("div", { class: "review", hidden: true },
    h("section", { class: "plate events" }, h("div", { class: "toggles", role: "group", "aria-label": "Show" }, ...filters.map(({ button }) => button)),
      h("div", { class: "fill" }, scroller), empty),
    steering.element);
  show("Drive", "drives", h("header", { class: "title" }, title, subtitle), notice, timeline.element, review);

  const load = async () => {
    let drive;
    try {
      drive = await api(`api/drives/${id}`);
    } catch (error) {
      if (isCurrent()) {
        notice.textContent = error.message;
        if (error.status !== 404) pollLater(load);
      }
      return;
    }
    if (!isCurrent()) return;

    const minutes = drive.segments.length;
    const failed = drive.segments.filter((segment) => segment.failed).length;
    title.textContent = `${date(drive.epoch)}, ${time(drive.epoch)}`;
    subtitle.textContent = [drive.car?.replaceAll("_", " "), duration(minutes * 60)].filter(Boolean).join(", ");
    notice.textContent = drive.failed ? "Reading this drive failed. Reload the page to try again."
      : drive.unread.length && !drive.parked ? `The car is on. ${plural(drive.unread.length, "more minute")} will be read once it's parked.`
      : drive.unread.length ? `Reading the log, ${minutes - drive.unread.length} of ${minutes} minutes done…`
      : failed ? `${plural(failed, "minute")} of this drive couldn't be read.` : "";

    events = describe(drive);
    review.hidden = false;
    steering.setDrive(drive);
    timeline.update(drive, events);
    renderList();
    if (!opened && !drive.unread.length && drive.parked) openFirst(drive);
    if (drive.unread.length && drive.parked && !drive.failed) pollLater(load);
  };
  await load();
}

async function showTuning() {
  const isCurrent = pageGuard();
  const notice = h("p", { class: "muted notice", role: "status" }, "Loading drives…");
  const view = new TuningView();
  show("Steering tuning", TUNING_PAGE, h("h1", { class: "visually-hidden" }, "Steering tuning"), notice, view.element);

  const load = async () => {
    let result;
    try {
      result = await api("api/tuning");
    } catch (error) {
      if (isCurrent()) {
        notice.textContent = error.message;
        pollLater(load, TUNING_POLL_MS);
      }
      return;
    }
    if (!isCurrent()) return;
    view.update(result);
    notice.textContent = result.unread && !result.parked ? `The car is on. ${plural(result.unread, "more drive")} will be read once it's parked.`
      : result.reading ? `Reading older drives, ${result.unread} to go…`
      : result.unread ? `${plural(result.unread, "drive")} couldn't be read. Reload the page to try again.`
      : result.versions.length || result.learned.length ? "" : "No drives with steering are stored on this device yet.";
    if (result.reading) pollLater(load, TUNING_POLL_MS);
  };
  await load();
}

let page = 0;

function pageGuard() {
  const current = ++page;
  return () => current === page;
}

function route() {
  clearTimeout(poll);
  const id = decodeURIComponent(location.hash.slice(1));
  window.scrollTo(0, 0);
  if (id === TUNING_PAGE) showTuning();
  else if (id) showDrive(id);
  else showDrives();
}

window.addEventListener("hashchange", route);
route();
