/** @type {Record<number, { label: string, icon: string }>} */
const WMO = {
  0: { label: "Clear", icon: "sun" },
  1: { label: "Mostly clear", icon: "sun" },
  2: { label: "Partly cloudy", icon: "partly" },
  3: { label: "Cloudy", icon: "cloud" },
  45: { label: "Fog", icon: "fog" },
  48: { label: "Fog", icon: "fog" },
  51: { label: "Drizzle", icon: "drizzle" },
  53: { label: "Drizzle", icon: "drizzle" },
  55: { label: "Drizzle", icon: "drizzle" },
  56: { label: "Freezing drizzle", icon: "drizzle" },
  57: { label: "Freezing drizzle", icon: "drizzle" },
  61: { label: "Rain", icon: "rain" },
  63: { label: "Rain", icon: "rain" },
  65: { label: "Heavy rain", icon: "rain" },
  66: { label: "Freezing rain", icon: "rain" },
  67: { label: "Freezing rain", icon: "rain" },
  71: { label: "Snow", icon: "snow" },
  73: { label: "Snow", icon: "snow" },
  75: { label: "Heavy snow", icon: "snow" },
  77: { label: "Snow grains", icon: "snow" },
  80: { label: "Showers", icon: "showers" },
  81: { label: "Showers", icon: "showers" },
  82: { label: "Heavy showers", icon: "showers" },
  85: { label: "Snow showers", icon: "snow" },
  86: { label: "Snow showers", icon: "snow" },
  95: { label: "Thunderstorm", icon: "storm" },
  96: { label: "Thunderstorm", icon: "storm" },
  99: { label: "Thunderstorm", icon: "storm" },
};

const config = {
  timezone: "America/Los_Angeles",
  temperatureUnit: "fahrenheit",
  maxEvents: 8,
  showPhotos: true,
  showGroceries: false,
  eventsRefreshSeconds: 300,
  weatherRefreshSeconds: 900,
  photoRotationSeconds: 45,
  groceryRefreshSeconds: 300,
};

let photoIndex = 0;
let photoList = [];
const timeFmt = { hour: "numeric", minute: "2-digit", hour12: true };
const eventTimeFmt = {
  weekday: "short",
  hour: "numeric",
  minute: "2-digit",
  hour12: true,
};
const dateFmt = {
  weekday: "long",
  month: "long",
  day: "numeric",
};

function $(id) {
  return document.getElementById(id);
}

function fmt(d, opts) {
  return new Intl.DateTimeFormat("en-US", {
    timeZone: config.timezone,
    ...opts,
  }).format(d);
}

function unitSymbol() {
  return config.temperatureUnit === "celsius" ? "°C" : "°F";
}

function weatherMeta(code, isDay) {
  const base = WMO[code] || { label: "Weather", icon: "cloud" };
  let icon = base.icon;
  if ((code === 0 || code === 1) && isDay === 0) icon = "moon";
  return { label: base.label, icon };
}

// Apple Weather–style icons (SF Symbols–inspired shapes & colors; SVG for Pi/Linux).
function weatherIconSvg(kind) {
  const head =
    '<svg class="wx-svg wx-apple" viewBox="0 0 56 56" aria-hidden="true" role="img">';
  const cloud =
    '<path fill="#E8E4F0" d="M38 42H18c-6.1 0-11-4.4-11-9.8 0-5 3.8-9.1 8.7-9.8-.6-9.2 7.4-16.4 16.4-16.4 6.5 0 12.2 3.8 14.8 9.3 7.5.8 13.1 7.2 13.1 14.5 0 7.8-6.3 12.2-14 12.2z"/>';
  const icons = {
    sun:
      head +
      '<circle cx="28" cy="28" r="11" fill="#F0D080"/>' +
      '<g stroke="#E8C868" stroke-width="3.2" stroke-linecap="round">' +
      '<path d="M28 7v6M28 43v6M7 28h6M43 28h6M13.8 13.8l4.2 4.2M38 38l4.2 4.2M13.8 42.2l4.2-4.2M38 18l4.2-4.2"/>' +
      "</g></svg>",
    moon:
      head +
      '<path fill="#E8E0F8" d="M33.5 9.2a17 17 0 1 0 13.3 28.2 14 14 0 0 1-13.3-28.2z"/>' +
      "</svg>",
    partly:
      head +
      '<circle cx="40" cy="18" r="9" fill="#F0D080"/>' +
      '<path fill="#E8E4F0" d="M41 44H17c-7.2 0-13-5-13-11.2C4 26.8 9.4 22 16 21.2c1.2-10 10-17.8 20.6-15.5 4.6 1 8.6 3.8 11 7.4 5.6 1.2 9.8 6.2 9.8 12.2 0 6.8-5.6 11.7-13.4 11.7z"/>' +
      "</svg>",
    cloud: head + cloud + "</svg>",
    fog:
      head +
      cloud +
      '<g fill="#D0C8E0"><path d="M12 40h32v4H12zm0-8h32v4H12zm4 12h24v4H16z"/></g></svg>',
    drizzle:
      head +
      cloud +
      '<g fill="#B8D8F0"><path d="M16 46a2.2 2.2 0 1 1-4.4 0 2.2 2.2 0 0 1 4.4 0zm14 0a2.2 2.2 0 1 1-4.4 0 2.2 2.2 0 0 1 4.4 0zm14 0a2.2 2.2 0 1 1-4.4 0 2.2 2.2 0 0 1 4.4 0z"/></g></svg>',
    rain:
      head +
      cloud +
      '<g fill="#A8C8E8"><path d="M15 46v8h3.5v-8H15zm13.25 0v10h3.5V46h-3.5zm13.25 0v8h3.5v-8H41.5z"/></g></svg>',
    showers:
      head +
      cloud +
      '<g fill="#A8C8E8"><path d="M14 44v9h3v-9h-3zm14.5 0v11h3V44h-3zm14.5 0v9h3v-9h-3z"/></g></svg>',
    snow:
      head +
      cloud +
      '<g fill="#B8D0E8"><path d="M16 46l2 2.5-2 2.5v-5zm12 0l2.5 3.5-2.5 3.5v-7zm12 0l2 2.5-2 2.5v-5z"/></g></svg>',
    storm:
      head +
      '<path fill="#D8D0E8" d="M38 40H18c-6.1 0-11-4.4-11-9.8 0-5 3.8-9.1 8.7-9.8C16.3 11.2 23.3 4 32.3 4c6.5 0 12.2 3.8 14.8 9.3 7.5.8 13.1 7.2 13.1 14.5 0 7.8-6.3 12.2-14 12.2z"/>' +
      '<path fill="#F0D8A8" d="M34 24h-6.8l5.2-9-11.4 13h7l-4.5 10 11.5-14z"/></svg>',
  };
  return icons[kind] || icons.cloud;
}

function tickClock() {
  const now = new Date();
  $("time").textContent = fmt(now, timeFmt);
  $("date").textContent = fmt(now, dateFmt);
}

let lastWeatherHtml = "";

function setWeather(html) {
  if (html === lastWeatherHtml) return;
  lastWeatherHtml = html;
  $("weather").innerHTML = html;
}

async function loadConfig() {
  const res = await fetch("/api/config", { cache: "no-store" });
  const data = await res.json();
  Object.assign(config, data);
  config.showGroceries = Boolean(data.showGroceries);
}

async function loadWeather() {
  const { latitude: lat, longitude: lon, locationName: place = "Home" } = config;
  if (lat == null || lon == null) {
    setWeather('<span class="weather-place">Set lat/lon in config.json</span>');
    return;
  }
  const url = new URL("https://api.open-meteo.com/v1/forecast");
  url.searchParams.set("latitude", String(lat));
  url.searchParams.set("longitude", String(lon));
  url.searchParams.set("current", "temperature_2m,weather_code,is_day");
  url.searchParams.set("daily", "temperature_2m_max,temperature_2m_min");
  url.searchParams.set("timezone", config.timezone || "auto");
  url.searchParams.set("forecast_days", "1");
  url.searchParams.set(
    "temperature_unit",
    config.temperatureUnit === "celsius" ? "celsius" : "fahrenheit"
  );

  const data = await fetch(url).then((r) => r.json());
  const cur = data.current;
  const hi = data.daily?.temperature_2m_max?.[0];
  const lo = data.daily?.temperature_2m_min?.[0];
  const u = unitSymbol();
  const { label, icon } = weatherMeta(cur.weather_code, cur.is_day);
  const temp = Math.round(cur.temperature_2m);

  setWeather(
    `<span class="weather-place">${place}</span>` +
      `<div class="weather-main">` +
      `<span class="weather-icon">${weatherIconSvg(icon)}</span>` +
      `<div class="weather-temps">` +
      `<div class="temp">${temp}<span class="unit">${u}</span></div>` +
      `<span class="weather-label">${label}</span>` +
      `</div></div>` +
      `<span class="weather-hilo">High ${Math.round(hi)}${u} · Low ${Math.round(lo)}${u}</span>`
  );
}

function escapeHtml(s) {
  return String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function renderEvents(events) {
  const list = $("events");
  const limit = config.maxEvents || 8;
  const slice = events.slice(0, limit);
  const html = slice
    .map((ev) => {
      const start = new Date(ev.start);
      const when = ev.allDay
        ? fmt(start, { weekday: "short", month: "short", day: "numeric" })
        : fmt(start, eventTimeFmt);
      const cls = ev.error ? "error" : ev.hint ? "hint" : "";
      const cal = ev.calendar
        ? `<div class="meta">${escapeHtml(ev.calendar)}</div>`
        : "";
      const loc = ev.location
        ? `<div class="meta">${escapeHtml(ev.location)}</div>`
        : "";
      return `<li class="${cls}"><span class="when">${when}</span><div><div class="title">${escapeHtml(ev.title)}</div>${cal}${loc}</div></li>`;
    })
    .join("");
  if (list.innerHTML !== html) list.innerHTML = html || list.innerHTML;
}

async function loadEvents(forceRefresh = false) {
  const refresh = forceRefresh ? "&refresh=1" : "";
  const res = await fetch(`/api/events?days=120${refresh}`, {
    cache: "no-store",
  });
  const data = await res.json();
  renderEvents(data.events || []);
}

function showPhoto() {
  const img = $("photo");
  const empty = $("photo-empty");
  if (!photoList.length) {
    img.removeAttribute("src");
    img.classList.remove("visible");
    empty.hidden = false;
    return;
  }
  empty.hidden = true;
  const next = photoList[photoIndex % photoList.length];
  if (img.getAttribute("src") !== next) img.src = next;
  img.classList.add("visible");
  photoIndex += 1;
}

function updateGridLayout() {
  const grid = $("grid");
  const photosOn =
    config.showPhotos && !$("photos-panel").classList.contains("hidden");
  const groceriesOn =
    config.showGroceries && !$("groceries-panel").classList.contains("hidden");
  grid.classList.toggle("layout-split", photosOn || groceriesOn);
  grid.classList.toggle("has-groceries", groceriesOn);
  grid.classList.toggle("has-photos-panel", photosOn);
}

function renderGroceries(data) {
  const list = $("groceries");
  const empty = $("groceries-empty");
  const errEl = $("groceries-error");
  const items = data.items || [];

  errEl.hidden = true;
  errEl.textContent = "";
  if (data.error) {
    errEl.textContent = data.error;
    errEl.hidden = false;
    list.innerHTML = "";
    empty.hidden = true;
    return;
  }

  if (!items.length) {
    list.innerHTML = "";
    empty.hidden = false;
    return;
  }

  empty.hidden = true;
  list.innerHTML = items
    .map((item) => {
      const checked = item.checked ? " checked" : "";
      const cls = item.checked ? " checked" : "";
      return (
        `<li class="grocery-item${cls}">` +
        `<input type="checkbox" disabled${checked} aria-hidden="true" />` +
        `<span>${escapeHtml(item.name)}</span></li>`
      );
    })
    .join("");
}

async function loadGroceries(forceRefresh = false) {
  const panel = $("groceries-panel");
  const params = new URLSearchParams();
  if (forceRefresh) {
    params.set("refresh", "1");
  }
  params.set("_", String(Date.now()));
  const res = await fetch(`/api/groceries?${params}`, { cache: "no-store" });
  const data = await res.json();

  if (!data.configured) {
    panel.classList.add("hidden");
    updateGridLayout();
    return;
  }

  panel.classList.remove("hidden");
  renderGroceries(data);
  updateGridLayout();
}

async function loadPhotos() {
  if (!config.showPhotos) {
    $("photos-panel").classList.add("hidden");
    updateGridLayout();
    return;
  }
  const res = await fetch("/api/photos", { cache: "no-store" });
  const data = await res.json();
  photoList = (data.photos || []).slice(0, 12);
  $("photos-panel").classList.remove("hidden");
  updateGridLayout();
  showPhoto();
}

let photoRotateTimer = null;

function startPhotoRotation() {
  if (photoRotateTimer) clearInterval(photoRotateTimer);
  photoRotateTimer = null;
  if (config.showPhotos && photoList.length > 1) {
    photoRotateTimer = setInterval(
      showPhoto,
      (config.photoRotationSeconds || 45) * 1000
    );
  }
}

async function refreshAll() {
  const btn = $("refresh-btn");
  if (!btn || btn.disabled) return;
  btn.disabled = true;
  btn.classList.add("loading");
  try {
    tickClock();
    await loadConfig();
    lastWeatherHtml = "";
    await loadGroceries(true);
    const results = await Promise.allSettled([
      loadEvents(true),
      loadWeather(),
      loadPhotos(),
    ]);
    for (const result of results) {
      if (result.status === "rejected") {
        console.error("Refresh step failed:", result.reason);
      }
    }
    startPhotoRotation();
  } catch (err) {
    console.error("Refresh failed:", err);
  } finally {
    btn.disabled = false;
    btn.classList.remove("loading");
  }
}

async function main() {
  await loadConfig();
  tickClock();
  await loadEvents();
  await Promise.all([loadWeather(), loadGroceries(), loadPhotos()]);

  const refreshBtn = $("refresh-btn");
  if (refreshBtn) refreshBtn.addEventListener("click", () => refreshAll());

  setInterval(tickClock, 30_000);

  setInterval(loadEvents, (config.eventsRefreshSeconds || 300) * 1000);
  setInterval(loadWeather, (config.weatherRefreshSeconds || 900) * 1000);
  setInterval(
    () => loadGroceries(),
    (config.groceryRefreshSeconds || 300) * 1000
  );

  startPhotoRotation();
}

main().catch((err) => {
  document.body.textContent = `Planner error: ${err}`;
});