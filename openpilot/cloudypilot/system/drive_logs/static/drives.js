import { Timeline } from "./timeline.js";
import { SteeringView } from "./steering.js";
import { TuningView } from "./tuning.js";
import { api, clock, describe, h, plural } from "./util.js";

const POLL_MS = 1500;
const TUNING_POLL_MS = 5000;
const TUNING_PAGE = "tuning";
const app = document.getElementById("app");
let poll = 0;

function pollLater(load, delay = POLL_MS) {
  poll = setTimeout(load, delay);
}

function startedAt(epoch) {
  return new Date(epoch * 1000).toLocaleString([], { weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });
}

function driveRow(drive) {
  const { counts } = drive;
  const summary = counts
    ? [plural(counts.disengagements, "disengagement"), plural(counts.alerts, "alert"), plural(counts.errors, "error")].join(", ")
    : "Not read yet";
  return h("li", {}, h("a", { class: "row", href: `#${drive.id}` },
    h("span", {}, startedAt(drive.start)),
    h("span", { class: "muted time" }, `${drive.minutes} min`),
    h("span", { class: "muted" }, summary)));
}

async function showDrives() {
  const isCurrent = pageGuard();
  const notice = h("p", { class: "muted notice", role: "status" }, "Loading drives…");
  const list = h("ul", { class: "rows", hidden: true });
  app.replaceChildren(h("a", { class: "nav muted", href: "/" }, "‹ Remote UI"), h("h1", {}, "Drives"),
    h("a", { class: "nav", href: `#${TUNING_PAGE}` }, "Compare steering tuning ›"), notice, list);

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
    list.replaceChildren(...result.drives.map(driveRow));
    list.hidden = !result.drives.length;
    notice.textContent = !result.drives.length ? "No drives are stored on this device yet."
      : !result.parked ? "The car is on. New drives are read once it's parked."
      : result.reading ? "Reading recent drives…" : "";
    if (result.reading) pollLater(load);
  };
  await load();
}

const FILTERS = [["disengagement", "Disengagements"], ["alert", "Alerts"], ["error", "Errors"]];

function eventRow(event, isSelected, onSelect) {
  return h("li", {}, h("button", { class: "row event", "aria-current": String(isSelected), onclick: () => onSelect(event) },
    event.mark(),
    h("span", { class: "time muted" }, clock(event.t)),
    h("span", { class: "message" }, event.title, h("br"), h("span", { class: "muted" }, event.detail))));
}

async function showDrive(id) {
  const isCurrent = pageGuard();
  const title = h("h1", {}, "Drive");
  const subtitle = h("p", { class: "muted" });
  const notice = h("p", { class: "muted notice", role: "status" }, "Loading drive…");
  const list = h("ul", { class: "rows", hidden: true });
  const empty = h("p", { class: "muted" });
  const shown = new Set(FILTERS.map(([kind]) => kind));
  let events = [];
  let selected = null;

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
  });
  const timeline = new Timeline({ onEvent: (event) => select(event), onTime: (t) => select(null, t) });

  const filters = FILTERS.map(([kind, label]) => h("button", {
    "aria-pressed": "true",
    onclick: (e) => {
      if (!shown.delete(kind)) shown.add(kind);
      e.currentTarget.setAttribute("aria-pressed", String(shown.has(kind)));
      renderList();
    },
  }, label));

  const renderList = () => {
    const options = visible();
    list.replaceChildren(...options.map((event) => eventRow(event, event.key === selected?.key, select)));
    list.hidden = !options.length;
    empty.textContent = options.length ? "" : "Nothing to show for this drive.";
  };

  const select = (event, t = event.t) => {
    selected = event;
    renderList();
    timeline.select(t);
    steering.show(t, event);
    steering.element.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  app.replaceChildren(h("a", { class: "nav muted", href: "#" }, "‹ Drives"), title, subtitle, notice,
    timeline.element, steering.element, h("div", { class: "controls" }, ...filters), empty, list);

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
    title.textContent = startedAt(drive.epoch);
    subtitle.textContent = [drive.car?.replaceAll("_", " "), `${minutes} min`].filter(Boolean).join(", ");
    notice.textContent = drive.failed ? "Reading this drive failed. Reload the page to try again."
      : drive.unread.length && !drive.parked ? `The car is on. ${plural(drive.unread.length, "more minute")} will be read once it's parked.`
      : drive.unread.length ? `Reading the log, ${minutes - drive.unread.length} of ${minutes} minutes done…`
      : failed ? `${plural(failed, "minute")} of this drive couldn't be read.` : "";

    events = describe(drive);
    timeline.update(drive, events);
    steering.setDrive(drive);
    renderList();
    if (drive.unread.length && drive.parked && !drive.failed) pollLater(load);
  };
  await load();
}

async function showTuning() {
  const isCurrent = pageGuard();
  const notice = h("p", { class: "muted notice", role: "status" }, "Loading drives…");
  const view = new TuningView();
  app.replaceChildren(h("a", { class: "nav muted", href: "#" }, "‹ Drives"), h("h1", {}, "Steering tuning"), notice, view.element);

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
