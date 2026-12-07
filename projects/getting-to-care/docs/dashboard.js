'use strict';

const report = window.GETTING_TO_CARE;
const number = new Intl.NumberFormat('en-AU');
const formatCount = value => value === null ? '—' : number.format(value);
const fullYear = value => value.replace('-', '–');
const compactYear = value => value.slice(2).replace('-', '–');
const byId = id => document.getElementById(id);

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function annualReportUrl(row) {
  const pages = row.pages.match(/\d+/g);
  return `${row.source}#page=${pages.at(-1)}`;
}

function addChart(chart, measure, unit) {
  const max = Math.max(...report.annual.map(row => row[measure] ?? 0));
  for (const row of report.annual) {
    const value = row[measure];
    const button = element('button', value === null ? 'bar missing' : 'bar');
    button.type = 'button';
    button.dataset.year = row.year;
    button.style.setProperty('--bar-height', `${max === 0 ? 0 : value / max * 91}%`);
    button.setAttribute('aria-label', `${fullYear(row.year)}, ${value === null ? `${unit} figure unavailable` : `${formatCount(value)} ${unit}`}`);
    button.title = button.getAttribute('aria-label');
    const track = element('span', 'bar-track');
    track.append(element('span', 'bar-fill'), element('span', 'bar-value', formatCount(value)));
    button.append(track, element('span', 'bar-year', compactYear(row.year)));
    button.addEventListener('click', () => selectYear(row.year));
    chart.append(button);
  }
}

function addAnnualRows() {
  for (const row of report.annual) {
    const tr = element('tr');
    tr.dataset.year = row.year;
    const label = element('th', '', fullYear(row.year));
    label.scope = 'row';
    tr.append(label);
    for (const field of ['trips', 'medicalTrips', 'clients', 'hours']) {
      const cell = element('td', '', formatCount(row[field]));
      if (row[field] === null) cell.title = 'Figure unavailable';
      tr.append(cell);
    }
    const source = element('td');
    const link = element('a', '', `PDF ${row.pages.includes(' and ') ? 'pp.' : 'p.'} ${row.pages}`);
    link.href = annualReportUrl(row);
    link.setAttribute('aria-label', `Annual report ${fullYear(row.year)}, PDF pages ${row.pages}`);
    source.append(link);
    tr.append(source);
    byId('year-rows').append(tr);
  }
}

function selectYear(year) {
  const row = report.annual.find(record => record.year === year);
  if (!row) return;
  byId('year').value = year;
  byId('total-trips').textContent = formatCount(row.trips);
  byId('people').textContent = row.clients === null ? 'Unavailable' : formatCount(row.clients);
  byId('hours').textContent = row.hours === null ? 'Unavailable' : formatCount(row.hours);
  byId('finding-year').textContent = fullYear(row.year);
  byId('year-note').textContent = row.note;
  byId('selected-report').href = annualReportUrl(row);
  for (const button of document.querySelectorAll('.chart button')) {
    button.setAttribute('aria-pressed', String(button.dataset.year === year));
  }
  for (const tr of byId('year-rows').rows) tr.toggleAttribute('data-current', tr.dataset.year === year);
}

const areaCodes = new Set(report.areas.map(area => area.code));
let selectedArea = '';

function drawCoverage() {
  const canvas = byId('coverage-map');
  const { width, height } = canvas.getBoundingClientRect();
  if (!width || !height) return;
  const density = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.round(width * density);
  canvas.height = Math.round(height * density);
  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  ctx.setTransform(density, 0, 0, density, 0, 0);
  ctx.fillStyle = '#e5f0ee';
  ctx.fillRect(0, 0, width, height);

  const bounds = { west: 137.75, east: 141.18, south: -36.86, north: -33.62 };
  const lonRatio = Math.cos(35 * Math.PI / 180);
  const degreeWidth = (bounds.east - bounds.west) * lonRatio;
  const degreeHeight = bounds.north - bounds.south;
  const scale = Math.min((width - 24) / degreeWidth, (height - 20) / degreeHeight);
  const left = (width - scale * degreeWidth) / 2;
  const top = (height - scale * degreeHeight) / 2;
  const toScreen = ([lon, lat]) => [left + (lon - bounds.west) * lonRatio * scale, top + (bounds.north - lat) * scale];

  function shape(boundary, fill, stroke, lineWidth) {
    ctx.beginPath();
    for (const polygon of boundary.geometry.coordinates) {
      for (const ring of polygon) {
        ring.forEach((point, index) => {
          const [x, y] = toScreen(point);
          if (index === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        });
        ctx.closePath();
      }
    }
    ctx.fillStyle = fill;
    ctx.fill('evenodd');
    ctx.strokeStyle = stroke;
    ctx.lineWidth = lineWidth;
    ctx.stroke();
  }

  for (const item of report.boundaries) shape(item, '#f6faf8', '#c3d5cf', 0.7);
  for (const item of report.boundaries) {
    if (areaCodes.has(item.id)) shape(item, '#92c7b3', '#4c896f', 1.1);
  }
  const selected = report.boundaries.find(item => item.id === selectedArea);
  if (selected) shape(selected, '#177a62', '#0a493d', 1.6);

  const adelaide = report.boundaries.find(item => item.id === '40070');
  if (adelaide) {
    const ring = adelaide.geometry.coordinates[0][0];
    const points = ring.map(toScreen);
    const x = points.reduce((sum, point) => sum + point[0], 0) / points.length;
    const y = points.reduce((sum, point) => sum + point[1], 0) / points.length;
    ctx.fillStyle = '#122f29';
    ctx.beginPath();
    ctx.arc(x, y, 3.2, 0, 2 * Math.PI);
    ctx.fill();
    ctx.font = '600 13px system-ui, sans-serif';
    ctx.strokeStyle = '#f7faf9';
    ctx.lineWidth = 3;
    ctx.strokeText('Adelaide', x + 7, y - 6);
    ctx.fillText('Adelaide', x + 7, y - 6);
  }
}

function selectArea(code) {
  selectedArea = code === selectedArea ? '' : code;
  const area = report.areas.find(item => item.code === selectedArea);
  for (const button of byId('area-controls').children) {
    button.setAttribute('aria-pressed', String(button.dataset.area === selectedArea));
  }
  byId('area-status').textContent = area ? `${area.name} is highlighted.` : 'Showing all six listed council areas.';
  drawCoverage();
}

function addBusDetails() {
  const service = report.service;
  for (const area of report.areas) {
    const button = element('button', '', area.name);
    button.type = 'button';
    button.dataset.area = area.code;
    button.setAttribute('aria-pressed', 'false');
    button.addEventListener('click', () => selectArea(area.code));
    byId('area-controls').append(button);
  }
  byId('route').textContent = service.route;
  byId('hours-listed').textContent = service.hours;
  byId('accessibility').textContent = service.accessibility;
  byId('notice').textContent = service.notice;
  byId('provider-phone').textContent = service.phone;
  byId('provider-phone').href = `tel:+61${service.phone.replace(/\D/g, '').slice(1)}`;
  byId('service-link').href = service.source;
  const checked = new Date(`${service.checked}T00:00:00Z`);
  const dateLabel = new Intl.DateTimeFormat('en-AU', { dateStyle: 'long', timeZone: 'UTC' }).format(checked);
  byId('service-checked').textContent = `Provider page checked ${dateLabel}. Confirm current service details before travelling.`;
  selectArea('');
}

let activePage = 'impact';
function showPage() {
  const target = window.location.hash.slice(1);
  if (['impact', 'access', 'sources'].includes(target)) activePage = target;
  for (const page of document.querySelectorAll('[data-page]')) page.hidden = page.id !== activePage;
  for (const link of document.querySelectorAll('nav a')) {
    if (link.hash === `#${activePage}`) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
  if (activePage === 'access') requestAnimationFrame(drawCoverage);
}

for (const row of report.annual.slice().reverse()) {
  const option = element('option', '', fullYear(row.year));
  option.value = row.year;
  byId('year').append(option);
}
byId('year').addEventListener('change', event => selectYear(event.target.value));
addChart(byId('trip-chart'), 'trips', 'community transport trips');
addChart(byId('medical-chart'), 'medicalTrips', 'Medical Bus trips');
addAnnualRows();
addBusDetails();
selectYear(report.annual.at(-1).year);
window.addEventListener('hashchange', showPage);
new ResizeObserver(drawCoverage).observe(byId('coverage-map'));
showPage();
