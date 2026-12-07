"use strict";

const state = { medications: [], busyIds: new Set() };
const el = (id) => document.getElementById(id);
let toastTimeout;

function notify(message, isError = false) {
  const toast = el("toast");
  toast.textContent = message;
  toast.classList.toggle("error", isError);
  toast.classList.add("visible");
  clearTimeout(toastTimeout);
  toastTimeout = setTimeout(() => toast.classList.remove("visible"), 4200);
}

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(path, { cache: "no-store", ...options });
  } catch {
    throw new Error("Não foi possível conectar à API. Verifique se o servidor está funcionando.");
  }
  let data = null;
  try { data = await response.json(); } catch { /* resposta sem JSON */ }
  if (!response.ok) {
    const detail = typeof data?.detail === "string" ? data.detail : "Tente novamente mais tarde.";
    throw new Error(`Erro ${response.status}: ${detail}`);
  }
  return data;
}

function updateCounts() {
  const total = state.medications.length;
  const taken = state.medications.filter((med) => med.taken).length;
  el("total-count").textContent = total;
  el("taken-count").textContent = taken;
  el("pending-count").textContent = total - taken;
}

function medicationRow(med) {
  const row = document.createElement("div");
  row.className = "med-row";

  const nameWrap = document.createElement("div");
  nameWrap.className = "med-name-wrap";
  const icon = document.createElement("span");
  icon.className = "med-icon";
  icon.setAttribute("aria-hidden", "true");
  icon.textContent = "✚";
  const names = document.createElement("div");
  const name = document.createElement("span");
  name.className = "med-name";
  name.textContent = med.name;
  const subtitle = document.createElement("span");
  subtitle.className = "med-subtitle";
  subtitle.textContent = `Registro #${med.id}`;
  names.append(name, subtitle);
  nameWrap.append(icon, names);

  const time = document.createElement("span");
  time.className = "med-time";
  time.textContent = med.time;

  const action = document.createElement("div");
  action.className = "med-action";
  const badge = document.createElement("span");
  badge.className = `status-label ${med.taken ? "taken" : "pending"}`;
  badge.textContent = med.taken ? "Tomado" : "Pendente";
  action.append(badge);
  if (!med.taken) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "mark-button";
    button.textContent = state.busyIds.has(med.id) ? "Salvando..." : "✓ Marcar";
    button.disabled = state.busyIds.has(med.id);
    button.setAttribute("aria-label", `Marcar ${med.name} como tomado`);
    button.addEventListener("click", () => markTaken(med.id));
    action.append(button);
  }
  row.append(nameWrap, time, action);
  return row;
}

function renderMedications() {
  updateCounts();
  const target = el("medications-list");
  target.replaceChildren();
  const filter = el("search-input").value.trim().toLocaleLowerCase("pt-BR");
  const visible = [...state.medications]
    .filter((med) => med.name.toLocaleLowerCase("pt-BR").includes(filter))
    .sort((a, b) => a.time.localeCompare(b.time) || a.id - b.id);
  if (visible.length === 0) {
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = filter ? "Nenhum medicamento corresponde à busca." : "Nenhum medicamento cadastrado. Adicione o primeiro no formulário ao lado.";
    target.append(empty);
    return;
  }
  visible.forEach((med) => target.append(medicationRow(med)));
}

async function loadMedications() {
  try {
    const data = await request("/medications");
    if (!Array.isArray(data)) throw new Error("Resposta inesperada da API.");
    state.medications = data;
    renderMedications();
  } catch (error) {
    el("medications-list").replaceChildren();
    const empty = document.createElement("div");
    empty.className = "empty-state";
    empty.textContent = error.message;
    el("medications-list").append(empty);
    notify(error.message, true);
  }
}

async function loadHealth() {
  try {
    const data = await request("/health");
    if (data?.status !== "ok") throw new Error("API indisponível.");
    el("sidebar-dot").classList.add("online");
    el("api-indicator").querySelector(".status-dot").classList.add("online");
    el("sidebar-status").textContent = "API online";
    el("api-indicator").lastChild.textContent = " API online";
    el("sidebar-version").textContent = data.version || "—";
  } catch {
    el("sidebar-dot").classList.add("offline");
    el("api-indicator").querySelector(".status-dot").classList.add("offline");
    el("sidebar-status").textContent = "API offline";
    el("api-indicator").lastChild.textContent = " API offline";
  }
}

async function loadWeather() {
  try {
    const data = await request("/weather");
    if (typeof data?.temperature_celsius !== "number") throw new Error("Temperatura indisponível.");
    el("weather-temperature").textContent = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 1 }).format(data.temperature_celsius);
    el("weather-description").textContent = "Temperatura externa informada pelo serviço meteorológico.";
  } catch {
    el("weather-temperature").textContent = "—";
    el("weather-description").textContent = "Serviço meteorológico temporariamente indisponível.";
  }
}

async function markTaken(id) {
  if (state.busyIds.has(id)) return;
  state.busyIds.add(id);
  renderMedications();
  try {
    await request(`/medications/${id}/taken`, { method: "PATCH" });
    await loadMedications();
    notify("Medicamento marcado como tomado.");
  } catch (error) {
    notify(error.message, true);
  } finally {
    state.busyIds.delete(id);
    renderMedications();
  }
}

async function createMedication(event) {
  event.preventDefault();
  const form = el("medication-form");
  if (!form.reportValidity()) return;
  const button = el("submit-button");
  const name = el("medication-name").value.trim();
  const time = el("medication-time").value;
  if (!name || !time) { notify("Preencha o nome e o horário.", true); return; }
  button.disabled = true;
  button.textContent = "Cadastrando...";
  try {
    await request("/medications", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, time }),
    });
    form.reset();
    await loadMedications();
    notify("Medicamento cadastrado com sucesso!");
  } catch (error) {
    notify(error.message, true);
  } finally {
    button.disabled = false;
    button.textContent = "+ Cadastrar medicamento";
  }
}

function init() {
  el("current-date").textContent = new Intl.DateTimeFormat("pt-BR", { day: "numeric", month: "long", year: "numeric" }).format(new Date());
  el("search-input").addEventListener("input", renderMedications);
  el("refresh-button").addEventListener("click", loadMedications);
  el("medication-form").addEventListener("submit", createMedication);
  Promise.allSettled([loadHealth(), loadMedications(), loadWeather()]);
}

document.addEventListener("DOMContentLoaded", init);
