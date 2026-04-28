const API_BASE = window.WEBTRADINGAGENTS_API_BASE || 'http://127.0.0.1:8000';

const state = {
  reports: [],
  selectedReport: null,
  selectedChart: null,
  jobs: [],
  selectedJob: null,
  accuracy: null,
  compareRunIds: [],
  compareReports: [],
  compareCharts: [],
  loading: false,
  pollTimerId: null,
  lastLoadedReportId: null,
};

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed: ${response.status}`);
  }
  return response.json();
}

function signalBadge(signal) {
  const value = signal || 'UNKNOWN';
  return `<span class="badge ${value}">${value}</span>`;
}

function renderReports() {
  const body = document.querySelector('#reports-body');
  const filteredReports = getFilteredReports();
  if (!state.reports.length) {
    body.innerHTML = `<tr><td colspan="5" class="muted">No reports imported yet.</td></tr>`;
    return;
  }
  if (!filteredReports.length) {
    body.innerHTML = `<tr><td colspan="5" class="muted">No reports match the current filters.</td></tr>`;
    return;
  }
  body.innerHTML = filteredReports.map((report) => `
    <tr>
      <td><button class="link-button" data-run-id="${report.id}">${report.ticker}</button></td>
      <td>${signalBadge(report.final_signal)}</td>
      <td>${report.analysis_date || '-'}</td>
      <td>${new Date(report.generated_at).toLocaleString()}</td>
      <td>
        <div>${report.deep_think_llm || '-'}</div>
        <button class="link-button" data-compare-id="${report.id}">Compare</button>
      </td>
    </tr>
  `).join('');

  body.querySelectorAll('[data-run-id]').forEach((button) => {
    button.addEventListener('click', () => loadReportDetail(button.dataset.runId));
  });
  body.querySelectorAll('[data-compare-id]').forEach((button) => {
    button.addEventListener('click', () => addCompareRun(button.dataset.compareId));
  });
}

function renderDetail() {
  const hero = document.querySelector('#detail-hero');
  const actions = document.querySelector('#detail-actions');
  const sections = document.querySelector('#detail-sections');
  const chart = document.querySelector('#detail-chart');

  if (!state.selectedReport) {
    hero.innerHTML = `<p class="muted">Select a report to inspect its signal, sections, and chart context.</p>`;
    actions.innerHTML = '';
    sections.innerHTML = '';
    chart.innerHTML = `<div class="chart-empty">Chart data will appear here.</div>`;
    return;
  }

  const report = state.selectedReport;
  hero.innerHTML = `
    <div class="detail-topline">
      <div>
        <h3>${report.ticker}</h3>
        <p class="muted">Analysis date: ${report.analysis_date || '-'} | Generated: ${new Date(report.generated_at).toLocaleString()}</p>
      </div>
      <div>${signalBadge(report.signal?.final_signal || 'UNKNOWN')}</div>
    </div>
    <div class="detail-summary-grid">
      <div><strong>Provider</strong><span>${report.metadata.llm_provider || '-'}</span></div>
      <div><strong>Deep model</strong><span>${report.metadata.deep_think_llm || '-'}</span></div>
      <div><strong>Quick model</strong><span>${report.metadata.quick_think_llm || '-'}</span></div>
      <div><strong>Thesis</strong><span>${report.signal?.thesis_summary || '-'}</span></div>
    </div>
  `;

  actions.innerHTML = `
    <button class="secondary" type="button" id="copy-report-link">Copy Report Link</button>
    <button class="secondary" type="button" id="export-report-snapshot">Export Snapshot</button>
    <button class="secondary" type="button" id="print-report-view">Print View</button>
  `;

  sections.innerHTML = report.sections.map((section) => `
    <details class="section-card">
      <summary>${section.title}</summary>
      <pre>${escapeHtml(section.content_markdown)}</pre>
    </details>
  `).join('');

  if (!state.selectedChart || !state.selectedChart.bars.length) {
    chart.innerHTML = `<div class="chart-empty">No chart data available.</div>`;
    return;
  }
  const markers = state.selectedChart.markers.map((marker) => `<span class="mini-marker ${marker.text}">${marker.text}</span>`).join(' ');
  const first = state.selectedChart.bars[0];
  const last = state.selectedChart.bars[state.selectedChart.bars.length - 1];
  chart.innerHTML = `
    <div class="chart-box">
      <div class="chart-meta">
        <span>${state.selectedChart.ticker}</span>
        <span>${markers}</span>
      </div>
      <div class="svg-chart-wrap">${renderSvgCandlestickChart(state.selectedChart, { showMarkerIndex: false, chartId: 'detail-chart-svg' })}</div>
      <div class="chart-caption muted">Bars: ${state.selectedChart.bars.length} | Range: ${first.time} -> ${last.time}</div>
    </div>
  `;
  bindChartInteractions('detail-chart-svg', state.selectedChart, { showMarkerIndex: false });
  document.querySelector('#copy-report-link')?.addEventListener('click', copyReportLink);
  document.querySelector('#export-report-snapshot')?.addEventListener('click', exportReportSnapshot);
  document.querySelector('#print-report-view')?.addEventListener('click', () => window.print());
}

function renderJobs() {
  const body = document.querySelector('#jobs-body');
  const filteredJobs = getFilteredJobs();
  if (!state.jobs.length) {
    body.innerHTML = `<tr><td colspan="6" class="muted">No jobs yet.</td></tr>`;
    renderJobDetail();
    return;
  }
  if (!filteredJobs.length) {
    body.innerHTML = `<tr><td colspan="6" class="muted">No jobs match the current filters.</td></tr>`;
    renderJobDetail();
    return;
  }
  body.innerHTML = filteredJobs.map((job) => `
    <tr>
      <td><button class="link-button" data-job-id="${job.id}">${job.id}</button></td>
      <td>${job.job_type}</td>
      <td>${renderJobStatusBadge(job)}</td>
      <td>${job.claimed_by || '-'}<br><span class="muted">${formatDateTime(job.heartbeat_at)}</span></td>
      <td>${job.recovery_count ?? 0}</td>
      <td>
        <div>${job.log_excerpt || job.error_message || '-'}</div>
        ${job.status === 'failed' ? `<button class="link-button" data-retry-job-id="${job.id}">Retry</button>` : ''}
      </td>
    </tr>
  `).join('');

  body.querySelectorAll('[data-retry-job-id]').forEach((button) => {
    button.addEventListener('click', () => retryJob(button.dataset.retryJobId));
  });
  body.querySelectorAll('[data-job-id]').forEach((button) => {
    button.addEventListener('click', () => loadJobDetail(button.dataset.jobId));
  });
  renderJobDetail();
}

function renderJobDetail() {
  const container = document.querySelector('#job-detail');
  if (!state.selectedJob) {
    container.innerHTML = `<div class="muted">Select a job row to inspect worker ownership, timestamps, and full message detail.</div>`;
    return;
  }

  const job = state.selectedJob;
  const detailMessage = job.error_message || job.log_excerpt || 'No log excerpt available.';
  const payloadText = job.payload_json || '{}';
  container.innerHTML = `
    <div class="detail-topline">
      <div>
        <h3>Job #${job.id}</h3>
        <p class="muted">${job.job_type}</p>
      </div>
      <div>${renderJobStatusBadge(job)}</div>
    </div>
    <div class="job-detail-actions">
      ${job.run_id ? `<button class="secondary" type="button" id="job-open-report">Open Linked Report #${job.run_id}</button>` : ''}
      <button class="secondary" type="button" id="job-refresh-detail">Refresh Job Detail</button>
    </div>
    <div class="job-detail-grid">
      <div><strong>Run ID</strong><br>${job.run_id ?? '-'}</div>
      <div><strong>Worker</strong><br>${job.claimed_by || '-'}</div>
      <div><strong>Recovery Count</strong><br>${job.recovery_count ?? 0}</div>
      <div><strong>Claimed At</strong><br>${formatDateTime(job.claimed_at)}</div>
      <div><strong>Heartbeat</strong><br>${formatDateTime(job.heartbeat_at)}</div>
      <div><strong>Started</strong><br>${formatDateTime(job.started_at)}</div>
      <div><strong>Completed</strong><br>${formatDateTime(job.completed_at)}</div>
    </div>
    <div class="job-log">${escapeHtml(detailMessage)}</div>
    <div class="job-log">${escapeHtml(payloadText)}</div>
  `;

  const openReportButton = document.querySelector('#job-open-report');
  if (openReportButton) {
    openReportButton.addEventListener('click', () => loadReportDetail(job.run_id));
  }
  document.querySelector('#job-refresh-detail')?.addEventListener('click', () => loadJobDetail(job.id));
}

function renderAccuracy() {
  const summaryEl = document.querySelector('#accuracy-summary');
  const body = document.querySelector('#accuracy-body');
  if (!state.accuracy) {
    summaryEl.innerHTML = `<div class="empty-card">Accuracy metrics will appear here after refresh.</div>`;
    body.innerHTML = `<tr><td colspan="4" class="muted">No accuracy data yet.</td></tr>`;
    return;
  }

  const summary = state.accuracy.summary;
  summaryEl.innerHTML = `
    <div class="metric-card"><span class="muted">Signals</span><strong>${summary.total_signals}</strong></div>
    <div class="metric-card"><span class="muted">Directional Accuracy</span><strong>${formatPercent(summary.directional_accuracy)}</strong></div>
    <div class="metric-card"><span class="muted">Avg Return %</span><strong>${formatNumber(summary.avg_return_pct)}</strong></div>
  `;

  if (!state.accuracy.by_ticker.length) {
    body.innerHTML = `<tr><td colspan="4" class="muted">No ticker breakdown available.</td></tr>`;
    return;
  }
  body.innerHTML = state.accuracy.by_ticker.map((bucket) => `
    <tr>
      <td>${bucket.label}</td>
      <td>${bucket.total_signals}</td>
      <td>${formatPercent(bucket.directional_accuracy)}</td>
      <td>${formatNumber(bucket.avg_return_pct)}</td>
    </tr>
  `).join('');
}

function renderCompare() {
  const selection = document.querySelector('#compare-selection');
  const list = document.querySelector('#compare-list');
  const chart = document.querySelector('#compare-chart');
  selection.textContent = state.compareRunIds.length
    ? `Selected run IDs: ${state.compareRunIds.join(', ')}`
    : 'No reports selected for comparison yet.';

  if (!state.compareReports.length) {
    chart.innerHTML = `<div class="empty-card">Select one or two reports to render a shared comparison chart.</div>`;
    list.innerHTML = `<div class="empty-card">Use the Compare button in Reports or Add Current Detail to build a side-by-side comparison.</div>`;
    return;
  }

  renderCompareChart(chart);

  list.innerHTML = state.compareReports.map((report) => {
    const signal = report.signal?.final_signal || 'UNKNOWN';
    const outcomes = (report.outcomes || [])
      .map((item) => `${item.horizon_days}d: ${formatNumber(item.return_pct)}%`)
      .join(' | ') || 'No outcomes';
    return `
      <div class="compare-card">
        <h4>${report.ticker} ${signalBadge(signal)}</h4>
        <p class="muted">Generated: ${new Date(report.generated_at).toLocaleString()}</p>
        <p style="margin-top: 8px;">${report.signal?.thesis_summary || 'No thesis summary available.'}</p>
        <p class="muted" style="margin-top: 8px;">${outcomes}</p>
      </div>
    `;
  }).join('');
}

function renderCompareChart(container) {
  if (!state.compareCharts.length) {
    container.innerHTML = `<div class="empty-card">No compare chart payloads loaded yet.</div>`;
    return;
  }

  const baseChart = state.compareCharts[0];
  const bars = baseChart.bars || [];
  if (!bars.length) {
    container.innerHTML = `<div class="empty-card">No shared chart bars available for selected reports.</div>`;
    return;
  }

  const legends = state.compareReports.map((report, index) => {
    const signal = report.signal?.final_signal || 'UNKNOWN';
    const color = signalColor(signal, index);
    return `<span class="legend-chip"><span class="legend-dot" style="background:${color}"></span>${report.ticker} ${signal}</span>`;
  }).join('');

  container.innerHTML = `
    <div class="compare-legend">${legends}</div>
    <div class="compare-chart-grid">${renderSvgCandlestickChart({ ticker: baseChart.ticker, bars, markers: mergeCompareMarkers() }, { showMarkerIndex: true, chartId: 'compare-chart-svg' })}</div>
    <div class="compare-actions" style="margin-top: 10px;">
      <button class="secondary" type="button" id="copy-compare-link">Copy Compare Link</button>
      <button class="secondary" type="button" id="export-compare-snapshot">Export Compare Snapshot</button>
    </div>
    <div class="muted" style="margin-top: 10px; font-size: 12px;">Shared range: ${bars[0].time} -> ${bars[bars.length - 1].time}</div>
  `;
  bindChartInteractions('compare-chart-svg', { ticker: baseChart.ticker, bars, markers: mergeCompareMarkers() }, { showMarkerIndex: true });
  document.querySelector('#copy-compare-link')?.addEventListener('click', copyCompareLink);
  document.querySelector('#export-compare-snapshot')?.addEventListener('click', exportCompareSnapshot);
}

function mergeCompareMarkers() {
  return state.compareCharts.flatMap((chartPayload, chartIndex) => {
    return (chartPayload.markers || []).map((marker) => ({
      ...marker,
      color: signalColor(marker.text, chartIndex),
      indexLabel: String(chartIndex + 1),
    }));
  });
}

async function loadReports() {
  const params = new URLSearchParams();
  const ticker = document.querySelector('#reports-ticker-filter')?.value.trim();
  const signal = document.querySelector('#reports-signal-filter')?.value.trim();
  const dateFrom = document.querySelector('#reports-date-from')?.value;
  const dateTo = document.querySelector('#reports-date-to')?.value;
  const provider = document.querySelector('#reports-provider-filter')?.value.trim();

  if (ticker) {
    params.set('ticker', ticker);
  }
  if (signal) {
    params.set('signal', signal.toUpperCase());
  }
  if (dateFrom) {
    params.set('date_from', dateFrom);
  }
  if (dateTo) {
    params.set('date_to', dateTo);
  }
  if (provider) {
    params.set('provider', provider);
  }

  const query = params.toString();
  const data = await api(query ? `/reports?${query}` : '/reports');
  state.reports = data.items;
  renderReports();
}

async function loadJobs() {
  state.jobs = await api('/jobs');
  if (state.selectedJob) {
    const refreshed = state.jobs.find((job) => job.id === state.selectedJob.id);
    if (refreshed) {
      state.selectedJob = refreshed;
    }
  }
  renderJobs();
}

async function loadJobDetail(jobId) {
  state.selectedJob = await api(`/jobs/${jobId}`);
  renderJobDetail();
}

async function loadReportDetail(runId) {
  const [detail, chart] = await Promise.all([
    api(`/reports/${runId}`),
    api(`/reports/${runId}/chart`),
  ]);
  state.selectedReport = detail;
  state.selectedChart = chart;
  state.lastLoadedReportId = Number(runId);
  syncUrlState();
  renderDetail();
}

async function loadAccuracy() {
  const horizon = Number(document.querySelector('#accuracy-horizon').value || 5);
  const ticker = document.querySelector('#accuracy-ticker').value.trim();
  const provider = document.querySelector('#accuracy-provider').value.trim();
  const model = document.querySelector('#accuracy-model').value.trim();
  const dateFrom = document.querySelector('#accuracy-date-from').value;
  const dateTo = document.querySelector('#accuracy-date-to').value;
  const params = new URLSearchParams({ horizon_days: String(horizon) });
  if (ticker) {
    params.set('ticker', ticker);
  }
  if (provider) {
    params.set('provider', provider);
  }
  if (model) {
    params.set('model', model);
  }
  if (dateFrom) {
    params.set('date_from', dateFrom);
  }
  if (dateTo) {
    params.set('date_to', dateTo);
  }
  state.accuracy = await api(`/analytics/accuracy?${params.toString()}`);
  renderAccuracy();
}

async function addCompareRun(runId) {
  const normalized = Number(runId);
  if (!state.compareRunIds.includes(normalized)) {
    state.compareRunIds = [...state.compareRunIds, normalized].slice(-2);
  }
  state.compareReports = await Promise.all(state.compareRunIds.map((id) => api(`/reports/${id}`)));
  state.compareCharts = await Promise.all(state.compareRunIds.map((id) => api(`/reports/${id}/chart`)));
  syncUrlState();
  renderCompare();
}

async function refreshTrackedJobs() {
  if (!state.jobs.length) {
    stopJobPolling();
    return;
  }

  const refreshedJobs = await Promise.all(
    state.jobs.map(async (job) => {
      if (!isJobActive(job)) {
        return job;
      }
      try {
        return await api(`/jobs/${job.id}`);
      } catch (error) {
        console.error(error);
        return job;
      }
    }),
  );

  const previousActiveCount = state.jobs.filter(isJobActive).length;
  const currentActiveCount = refreshedJobs.filter(isJobActive).length;
  const completedJobs = refreshedJobs.filter((job) => !isJobActive(job) && job.completed_at);

  state.jobs = refreshedJobs;
  if (state.selectedJob) {
    const refreshedSelected = refreshedJobs.find((job) => job.id === state.selectedJob.id);
    if (refreshedSelected) {
      state.selectedJob = refreshedSelected;
    }
  }
  renderJobs();

  if (completedJobs.length && previousActiveCount !== currentActiveCount) {
    await loadReports();
    if (state.lastLoadedReportId) {
      const stillExists = state.reports.some((report) => report.id === state.lastLoadedReportId);
      if (stillExists) {
        await loadReportDetail(state.lastLoadedReportId);
      }
    }
    if (state.compareRunIds.length) {
      state.compareRunIds = state.compareRunIds.filter((id) => state.reports.some((report) => report.id === id));
      if (state.compareRunIds.length) {
        state.compareReports = await Promise.all(state.compareRunIds.map((id) => api(`/reports/${id}`)));
        state.compareCharts = await Promise.all(state.compareRunIds.map((id) => api(`/reports/${id}/chart`)));
      } else {
        state.compareReports = [];
        state.compareCharts = [];
      }
      renderCompare();
    }
  }

  if (!currentActiveCount) {
    stopJobPolling();
  }
}

async function retryJob(jobId) {
  const retried = await api(`/jobs/${jobId}/retry`, { method: 'POST' });
  state.jobs = state.jobs.map((job) => (job.id === retried.id ? retried : job));
  if (state.selectedJob && state.selectedJob.id === retried.id) {
    state.selectedJob = retried;
  }
  renderJobs();
  startJobPolling();
}

function startJobPolling() {
  if (state.pollTimerId) {
    return;
  }
  state.pollTimerId = window.setInterval(() => {
    refreshTrackedJobs().catch((error) => {
      console.error(error);
      document.querySelector('#status').textContent = `Polling error: ${error.message}`;
    });
  }, 3000);
}

function stopJobPolling() {
  if (!state.pollTimerId) {
    return;
  }
  window.clearInterval(state.pollTimerId);
  state.pollTimerId = null;
}

async function addCurrentDetailToCompare() {
  if (!state.selectedReport) {
    document.querySelector('#status').textContent = 'Open a report detail first.';
    return;
  }
  await addCompareRun(state.selectedReport.id);
}

function clearCompare() {
  state.compareRunIds = [];
  state.compareReports = [];
  state.compareCharts = [];
  syncUrlState();
  renderCompare();
}

async function importExistingReports() {
  const reportsRoot = document.querySelector('#reports-root').value.trim();
  const job = await api('/imports/reports', {
    method: 'POST',
    body: JSON.stringify({ reports_root: reportsRoot }),
  });
  state.jobs.unshift(job);
  renderJobs();
  startJobPolling();
  await loadReports();
}

async function createRun(event) {
  event.preventDefault();
  const payload = {
    ticker: document.querySelector('#run-ticker').value.trim(),
    analysis_date: document.querySelector('#run-date').value,
    llm_provider: document.querySelector('#run-provider').value.trim(),
    deep_think_llm: document.querySelector('#run-deep').value.trim(),
    quick_think_llm: document.querySelector('#run-quick').value.trim(),
    output_language: document.querySelector('#run-language').value.trim(),
    analysts: document.querySelector('#run-analysts').value.split(',').map((item) => item.trim()).filter(Boolean),
  };
  const job = await api('/runs', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
  state.jobs.unshift(job);
  renderJobs();
  startJobPolling();
  await loadReports();
}

function syncUrlState() {
  const params = new URLSearchParams(window.location.search);
  if (state.lastLoadedReportId) {
    params.set('report', String(state.lastLoadedReportId));
  } else {
    params.delete('report');
  }
  if (state.compareRunIds.length) {
    params.set('compare', state.compareRunIds.join(','));
  } else {
    params.delete('compare');
  }
  const nextUrl = `${window.location.pathname}?${params.toString()}`.replace(/\?$/, '');
  window.history.replaceState({}, '', nextUrl);
}

async function restoreUrlState() {
  const params = new URLSearchParams(window.location.search);
  const reportId = params.get('report');
  const compare = params.get('compare');

  if (reportId) {
    try {
      await loadReportDetail(Number(reportId));
    } catch (error) {
      console.error(error);
    }
  }

  if (compare) {
    const ids = compare
      .split(',')
      .map((value) => Number(value.trim()))
      .filter((value) => Number.isFinite(value));
    for (const id of ids.slice(0, 2)) {
      try {
        await addCompareRun(id);
      } catch (error) {
        console.error(error);
      }
    }
  }
}

async function copyText(value, successMessage) {
  try {
    await navigator.clipboard.writeText(value);
    document.querySelector('#status').textContent = successMessage;
  } catch (error) {
    console.error(error);
    document.querySelector('#status').textContent = 'Clipboard copy failed.';
  }
}

function buildReportSnapshotHtml() {
  if (!state.selectedReport) {
    return '';
  }
  const report = state.selectedReport;
  const sectionHtml = report.sections.map((section) => `
    <section>
      <h2>${escapeHtml(section.title)}</h2>
      <pre>${escapeHtml(section.content_markdown)}</pre>
    </section>
  `).join('');
  return `<!doctype html><html><head><meta charset="utf-8"><title>Report ${report.ticker}</title><style>body{font-family:system-ui,sans-serif;padding:32px;line-height:1.5}pre{white-space:pre-wrap;background:#f5f7fa;padding:16px;border-radius:12px}h1,h2{font-family:Georgia,serif}</style></head><body><h1>${escapeHtml(report.ticker)} ${escapeHtml(report.signal?.final_signal || 'UNKNOWN')}</h1><p>Generated: ${escapeHtml(new Date(report.generated_at).toLocaleString())}</p><p>Provider: ${escapeHtml(report.metadata.llm_provider || '-')}</p>${sectionHtml}</body></html>`;
}

function buildCompareSnapshotHtml() {
  if (!state.compareReports.length) {
    return '';
  }
  const blocks = state.compareReports.map((report) => `
    <section>
      <h2>${escapeHtml(report.ticker)} ${escapeHtml(report.signal?.final_signal || 'UNKNOWN')}</h2>
      <p>Generated: ${escapeHtml(new Date(report.generated_at).toLocaleString())}</p>
      <p>${escapeHtml(report.signal?.thesis_summary || 'No thesis summary available.')}</p>
    </section>
  `).join('');
  return `<!doctype html><html><head><meta charset="utf-8"><title>Compare Snapshot</title><style>body{font-family:system-ui,sans-serif;padding:32px;line-height:1.5}h1,h2{font-family:Georgia,serif}section{border:1px solid #d8e1ea;border-radius:12px;padding:16px;margin-bottom:16px}</style></head><body><h1>Compare Snapshot</h1>${blocks}</body></html>`;
}

function exportHtmlSnapshot(filename, html) {
  if (!html) {
    document.querySelector('#status').textContent = 'Nothing to export yet.';
    return;
  }
  const blob = new Blob([html], { type: 'text/html;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

function copyReportLink() {
  copyText(window.location.href, 'Report link copied.');
}

function copyCompareLink() {
  copyText(window.location.href, 'Compare link copied.');
}

function exportReportSnapshot() {
  const ticker = state.selectedReport?.ticker || 'report';
  exportHtmlSnapshot(`${ticker}-report-snapshot.html`, buildReportSnapshotHtml());
}

function exportCompareSnapshot() {
  exportHtmlSnapshot('compare-snapshot.html', buildCompareSnapshotHtml());
}

function escapeHtml(value) {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;');
}

function wireUi() {
  document.querySelector('#import-button').addEventListener('click', importExistingReports);
  document.querySelector('#run-form').addEventListener('submit', createRun);
  document.querySelector('#accuracy-refresh').addEventListener('click', loadAccuracy);
  document.querySelector('#accuracy-ticker').addEventListener('input', debounceLoadAccuracy);
  document.querySelector('#accuracy-provider').addEventListener('input', debounceLoadAccuracy);
  document.querySelector('#accuracy-model').addEventListener('input', debounceLoadAccuracy);
  document.querySelector('#accuracy-date-from').addEventListener('change', loadAccuracy);
  document.querySelector('#accuracy-date-to').addEventListener('change', loadAccuracy);
  document.querySelector('#compare-current').addEventListener('click', addCurrentDetailToCompare);
  document.querySelector('#compare-clear').addEventListener('click', clearCompare);
  document.querySelector('#reports-refresh').addEventListener('click', loadReports);
  document.querySelector('#reports-ticker-filter').addEventListener('input', debounceLoadReports);
  document.querySelector('#reports-signal-filter').addEventListener('input', debounceLoadReports);
  document.querySelector('#reports-provider-filter').addEventListener('input', debounceLoadReports);
  document.querySelector('#reports-model-filter').addEventListener('input', renderReports);
  document.querySelector('#reports-date-from').addEventListener('change', loadReports);
  document.querySelector('#reports-date-to').addEventListener('change', loadReports);
  document.querySelector('#jobs-status-filter').addEventListener('input', renderJobs);
  document.querySelector('#jobs-search-filter').addEventListener('input', renderJobs);
}

async function bootstrap() {
  wireUi();
  await loadJobs();
  await loadReports();
  await restoreUrlState();
  renderDetail();
  renderAccuracy();
  renderCompare();
  if (state.jobs.some(isJobActive)) {
    startJobPolling();
  }
}

function formatPercent(value) {
  if (value === null || value === undefined) {
    return '-';
  }
  return `${(value * 100).toFixed(1)}%`;
}

function formatNumber(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return '-';
  }
  return Number(value).toFixed(2);
}

function formatDateTime(value) {
  if (!value) {
    return '-';
  }
  return new Date(value).toLocaleString();
}

function signalColor(signal, index = 0) {
  const palette = {
    BUY: ['#2E8B57', '#3FAF71'],
    SELL: ['#B22222', '#D94A4A'],
    HOLD: ['#A67C52', '#C69A6F'],
    UNKNOWN: ['#748394', '#91A2B4'],
  };
  const tones = palette[signal] || palette.UNKNOWN;
  return tones[index % tones.length];
}

function isJobActive(job) {
  return job && (job.status === 'queued' || job.status === 'running');
}

function renderJobStatusBadge(job) {
  const status = String(job.status || 'unknown').toLowerCase();
  const activeSuffix = isJobActive(job) ? '...' : '';
  const className = ['queued', 'running', 'succeeded', 'failed'].includes(status) ? status : 'queued';
  return `<span class="status-badge status-${className}">${status}${activeSuffix}</span>`;
}

function renderSvgCandlestickChart(chartPayload, options = {}) {
  const bars = chartPayload?.bars || [];
  const markers = chartPayload?.markers || [];
  if (!bars.length) {
    return '<div class="chart-empty">No chart bars available.</div>';
  }

  const width = 760;
  const height = 240;
  const padding = { top: 16, right: 22, bottom: 26, left: 18 };
  const innerWidth = width - padding.left - padding.right;
  const innerHeight = height - padding.top - padding.bottom;
  const lows = bars.map((bar) => Number(bar.low));
  const highs = bars.map((bar) => Number(bar.high));
  const minLow = Math.min(...lows);
  const maxHigh = Math.max(...highs);
  const span = maxHigh - minLow || 1;
  const candleStep = innerWidth / Math.max(bars.length, 1);
  const candleWidth = Math.max(3, Math.min(10, candleStep * 0.64));

  const scaleY = (value) => padding.top + ((maxHigh - Number(value)) / span) * innerHeight;
  const scaleX = (index) => padding.left + candleStep * index + candleStep / 2;
  const barIndex = new Map(bars.map((bar, index) => [bar.time, index]));

  const grid = [0, 0.25, 0.5, 0.75, 1].map((ratio) => {
    const y = padding.top + innerHeight * ratio;
    const value = (maxHigh - span * ratio).toFixed(2);
    return `
      <line class="chart-grid-line" x1="${padding.left}" y1="${y}" x2="${width - padding.right}" y2="${y}"></line>
      <text class="chart-axis-label" x="${width - padding.right + 4}" y="${y + 4}">${value}</text>
    `;
  }).join('');

  const candles = bars.map((bar, index) => {
    const x = scaleX(index);
    const openY = scaleY(bar.open);
    const closeY = scaleY(bar.close);
    const highY = scaleY(bar.high);
    const lowY = scaleY(bar.low);
    const bodyTop = Math.min(openY, closeY);
    const bodyHeight = Math.max(2, Math.abs(openY - closeY));
    const bodyClass = Number(bar.close) >= Number(bar.open) ? 'chart-candle-up' : 'chart-candle-down';
    return `
      <line class="chart-wick" x1="${x}" y1="${highY}" x2="${x}" y2="${lowY}"></line>
      <rect class="${bodyClass}" x="${x - candleWidth / 2}" y="${bodyTop}" width="${candleWidth}" height="${bodyHeight}" rx="1"></rect>
    `;
  }).join('');

  const markerSvg = markers.map((marker) => {
    const index = barIndex.get(marker.time);
    if (index === undefined) {
      return '';
    }
    const bar = bars[index];
    const x = scaleX(index);
    const y = marker.position === 'belowBar' ? scaleY(bar.low) + 12 : scaleY(bar.high) - 12;
    const label = options.showMarkerIndex ? (marker.indexLabel || marker.text) : marker.text;
    return `
      <circle cx="${x}" cy="${y}" r="8" fill="${marker.color || '#ffffff'}" stroke="#ffffff" stroke-width="1.5"></circle>
      <text class="chart-marker-label" x="${x}" y="${y + 3}" text-anchor="middle">${escapeHtml(label)}</text>
    `;
  }).join('');

  const xLabels = [0, Math.floor((bars.length - 1) / 2), bars.length - 1]
    .filter((value, index, arr) => arr.indexOf(value) === index && value >= 0)
    .map((index) => {
      const x = scaleX(index);
      return `<text class="chart-axis-label" x="${x}" y="${height - 6}" text-anchor="middle">${bars[index].time}</text>`;
    })
    .join('');

  const chartId = options.chartId || `chart-${Math.random().toString(36).slice(2)}`;

  return `
    <div class="chart-tooltip" id="${chartId}-tooltip">Hover a candle to inspect OHLC and signal context.</div>
    <svg class="svg-chart" id="${chartId}" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none" aria-label="Candlestick chart for ${escapeHtml(chartPayload.ticker || 'asset')}">
      ${grid}
      ${candles}
      ${markerSvg}
      <line class="chart-crosshair" id="${chartId}-crosshair-x" x1="0" y1="0" x2="0" y2="0" visibility="hidden"></line>
      <line class="chart-crosshair" id="${chartId}-crosshair-y" x1="0" y1="0" x2="0" y2="0" visibility="hidden"></line>
      <rect class="chart-hitbox" id="${chartId}-hitbox" x="${padding.left}" y="${padding.top}" width="${innerWidth}" height="${innerHeight}"></rect>
      ${xLabels}
    </svg>
  `;
}

function bindChartInteractions(chartId, chartPayload, options = {}) {
  const svg = document.getElementById(chartId);
  const hitbox = document.getElementById(`${chartId}-hitbox`);
  const tooltip = document.getElementById(`${chartId}-tooltip`);
  const crosshairX = document.getElementById(`${chartId}-crosshair-x`);
  const crosshairY = document.getElementById(`${chartId}-crosshair-y`);
  const bars = chartPayload?.bars || [];
  const markers = chartPayload?.markers || [];
  if (!svg || !hitbox || !tooltip || !crosshairX || !crosshairY || !bars.length) {
    return;
  }

  const width = 760;
  const height = 240;
  const padding = { top: 16, right: 22, bottom: 26, left: 18 };
  const innerWidth = width - padding.left - padding.right;
  const innerHeight = height - padding.top - padding.bottom;
  const lows = bars.map((bar) => Number(bar.low));
  const highs = bars.map((bar) => Number(bar.high));
  const minLow = Math.min(...lows);
  const maxHigh = Math.max(...highs);
  const span = maxHigh - minLow || 1;
  const candleStep = innerWidth / Math.max(bars.length, 1);
  const markerByTime = new Map(markers.map((marker) => [marker.time, marker]));

  const scaleY = (value) => padding.top + ((maxHigh - Number(value)) / span) * innerHeight;

  const onMove = (event) => {
    const rect = svg.getBoundingClientRect();
    const relativeX = ((event.clientX - rect.left) / rect.width) * width;
    const normalizedX = Math.min(Math.max(relativeX - padding.left, 0), innerWidth - 1);
    const index = Math.min(bars.length - 1, Math.max(0, Math.floor(normalizedX / candleStep)));
    const bar = bars[index];
    const marker = markerByTime.get(bar.time);
    const x = padding.left + candleStep * index + candleStep / 2;
    const y = scaleY(bar.close);

    crosshairX.setAttribute('x1', String(x));
    crosshairX.setAttribute('y1', String(padding.top));
    crosshairX.setAttribute('x2', String(x));
    crosshairX.setAttribute('y2', String(height - padding.bottom));
    crosshairX.setAttribute('visibility', 'visible');

    crosshairY.setAttribute('x1', String(padding.left));
    crosshairY.setAttribute('y1', String(y));
    crosshairY.setAttribute('x2', String(width - padding.right));
    crosshairY.setAttribute('y2', String(y));
    crosshairY.setAttribute('visibility', 'visible');

    tooltip.innerHTML = `
      <strong>${bar.time}</strong>
      O: ${formatNumber(bar.open)} | H: ${formatNumber(bar.high)}<br>
      L: ${formatNumber(bar.low)} | C: ${formatNumber(bar.close)}<br>
      Signal: ${marker ? escapeHtml(options.showMarkerIndex ? (marker.indexLabel || marker.text) : marker.text) : '-'}
    `;
  };

  const onLeave = () => {
    crosshairX.setAttribute('visibility', 'hidden');
    crosshairY.setAttribute('visibility', 'hidden');
    tooltip.innerHTML = 'Hover a candle to inspect OHLC and signal context.';
  };

  hitbox.addEventListener('mousemove', onMove);
  hitbox.addEventListener('mouseleave', onLeave);
}

function getFilteredJobs() {
  const statusFilter = document.querySelector('#jobs-status-filter')?.value.trim().toLowerCase() || '';
  const searchFilter = document.querySelector('#jobs-search-filter')?.value.trim().toLowerCase() || '';

  return state.jobs.filter((job) => {
    const statusMatches = !statusFilter || statusFilter === 'all' || String(job.status || '').toLowerCase().includes(statusFilter);
    const haystack = [
      job.id,
      job.job_type,
      job.status,
      job.claimed_by,
      job.log_excerpt,
      job.error_message,
    ]
      .filter(Boolean)
      .join(' ')
      .toLowerCase();
    const searchMatches = !searchFilter || haystack.includes(searchFilter);
    return statusMatches && searchMatches;
  });
}

function getFilteredReports() {
  const modelFilter = document.querySelector('#reports-model-filter')?.value.trim().toLowerCase() || '';
  if (!modelFilter) {
    return state.reports;
  }

  return state.reports.filter((report) => {
    const haystack = [report.deep_think_llm, report.quick_think_llm]
      .filter(Boolean)
      .join(' ')
      .toLowerCase();
    return haystack.includes(modelFilter);
  });
}

const debounceLoadReports = debounce(() => {
  loadReports().catch((error) => {
    console.error(error);
    document.querySelector('#status').textContent = `Report filter error: ${error.message}`;
  });
}, 250);

const debounceLoadAccuracy = debounce(() => {
  loadAccuracy().catch((error) => {
    console.error(error);
    document.querySelector('#status').textContent = `Accuracy filter error: ${error.message}`;
  });
}, 250);

function debounce(fn, waitMs) {
  let timerId = null;
  return (...args) => {
    if (timerId) {
      window.clearTimeout(timerId);
    }
    timerId = window.setTimeout(() => fn(...args), waitMs);
  };
}

bootstrap().catch((error) => {
  console.error(error);
  document.querySelector('#status').textContent = `Error: ${error.message}`;
});
