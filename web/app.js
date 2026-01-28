const API_BASE = 'http://localhost:8000';

// DOM Elements
const form = document.getElementById('analysis-form');
const domainInput = document.getElementById('domain');
const submitBtn = document.getElementById('submit-btn');
const loadingSection = document.getElementById('loading-section');
const loadingMessage = document.getElementById('loading-message');
const errorSection = document.getElementById('error-section');
const errorMessage = document.getElementById('error-message');
const resultsSection = document.getElementById('results-section');

// Step elements
const steps = {
  extract: document.querySelector('.step[data-step="extract"]'),
  analyze: document.querySelector('.step[data-step="analyze"]'),
  report: document.querySelector('.step[data-step="report"]')
};

// Form submission
form.addEventListener('submit', async (e) => {
  e.preventDefault();

  const domain = domainInput.value.trim();
  if (!domain) return;

  await runAnalysis(domain);
});

async function runAnalysis(domain) {
  setLoading(true);
  hideError();
  hideResults();
  resetSteps();

  try {
    // Step 1: Extract
    setStep('extract', 'active');
    setLoadingMessage('Fetching Amazon data...');

    const extractResponse = await fetch(`${API_BASE}/extract`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ domain })
    });

    if (!extractResponse.ok) {
      const error = await extractResponse.json();
      throw new Error(error.detail || 'Extraction failed');
    }

    const extraction = await extractResponse.json();
    setStep('extract', 'completed');

    // Step 2: Analyze
    setStep('analyze', 'active');
    setLoadingMessage('Running AI analysis...');

    const analyzeResponse = await fetch(`${API_BASE}/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ extraction })
    });

    if (!analyzeResponse.ok) {
      const error = await analyzeResponse.json();
      throw new Error(error.detail || 'Analysis failed');
    }

    const analysis = await analyzeResponse.json();
    setStep('analyze', 'completed');

    // Step 3: Report
    setStep('report', 'active');
    setLoadingMessage('Generating report...');

    // Small delay to show the step
    await new Promise(resolve => setTimeout(resolve, 300));

    setStep('report', 'completed');

    // Render results
    renderResults({ extraction, analysis });
  } catch (err) {
    showError(err.message);
  } finally {
    setLoading(false);
  }
}

function renderResults(data) {
  const { extraction, analysis } = data;

  // Overview
  renderOverview(extraction);

  // Products table (show all, not just 5)
  renderProducts(extraction.top_products);

  // Analysis sections
  document.getElementById('positioning').textContent = analysis.competitive_positioning;
  renderList('opportunities', analysis.opportunities);
  renderList('recommendations', analysis.recommendations);
  document.getElementById('trends').textContent = analysis.category_trends;

  // Comparison table
  renderComparisonTable(analysis.comparison_table);

  resultsSection.classList.remove('hidden');
}

function renderOverview(extraction) {
  const grid = document.getElementById('overview-grid');

  const items = [
    { label: 'Brand', value: extraction.brand_name, highlight: true },
    { label: 'Amazon Presence', value: extraction.amazon_presence ? 'Yes' : 'No', positive: extraction.amazon_presence },
    { label: 'Confidence', value: extraction.confidence },
    { label: 'Category', value: extraction.primary_category || 'N/A' },
    { label: 'Products Found', value: extraction.estimated_product_count || 0 },
    { label: 'Data Source', value: extraction.source }
  ];

  grid.innerHTML = items.map(item => `
    <div class="overview-item ${item.highlight ? 'highlight' : ''}">
      <div class="label">${item.label}</div>
      <div class="value ${item.positive === true ? 'positive' : item.positive === false ? 'negative' : ''}">
        ${item.value}
      </div>
    </div>
  `).join('');
}

function renderProducts(products) {
  const tbody = document.querySelector('#products-table tbody');

  if (!products || products.length === 0) {
    tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; padding: 2rem;">No products found</td></tr>';
    return;
  }

  const linkIcon = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
    <path fill-rule="evenodd" d="M4.25 5.5a.75.75 0 00-.75.75v8.5c0 .414.336.75.75.75h8.5a.75.75 0 00.75-.75v-4a.75.75 0 011.5 0v4A2.25 2.25 0 0112.75 17h-8.5A2.25 2.25 0 012 14.75v-8.5A2.25 2.25 0 014.25 4h5a.75.75 0 010 1.5h-5z" clip-rule="evenodd" />
    <path fill-rule="evenodd" d="M6.194 12.753a.75.75 0 001.06.053L16.5 4.44v2.81a.75.75 0 001.5 0v-4.5a.75.75 0 00-.75-.75h-4.5a.75.75 0 000 1.5h2.553l-9.056 8.194a.75.75 0 00-.053 1.06z" clip-rule="evenodd" />
  </svg>`;

  tbody.innerHTML = products.map((p, i) => `
    <tr>
      <td>${i + 1}</td>
      <td>${truncate(p.title || '-', 60)}</td>
      <td>${formatPrice(p.price)}</td>
      <td>${p.rating ? `${p.rating} / 5` : '-'}</td>
      <td>${p.reviews ? p.reviews.toLocaleString() : '-'}</td>
      <td>${p.link ? `<a href="${p.link}" target="_blank" rel="noopener">${linkIcon} View</a>` : '-'}</td>
    </tr>
  `).join('');
}

function renderList(elementId, items) {
  const ul = document.getElementById(elementId);

  if (!items || items.length === 0) {
    ul.innerHTML = '<li>No data available</li>';
    return;
  }

  ul.innerHTML = items.map(item => `<li>${item}</li>`).join('');
}

function renderComparisonTable(data) {
  const card = document.getElementById('comparison-card');
  const thead = document.querySelector('#comparison-table thead');
  const tbody = document.querySelector('#comparison-table tbody');

  if (!data || data.length === 0) {
    card.style.display = 'none';
    return;
  }

  // Get headers from first row
  const headers = Object.keys(data[0]);
  thead.innerHTML = `<tr>${headers.map(h => `<th>${h.toUpperCase()}</th>`).join('')}</tr>`;

  tbody.innerHTML = data.map(row => `
    <tr>${headers.map(h => `<td>${row[h] || '-'}</td>`).join('')}</tr>
  `).join('');

  card.style.display = 'block';
}

// Step management
function setStep(step, status) {
  const el = steps[step];
  if (!el) return;

  el.classList.remove('active', 'completed');
  if (status) {
    el.classList.add(status);
  }
}

function resetSteps() {
  Object.values(steps).forEach(el => {
    el.classList.remove('active', 'completed');
  });
}

function setLoadingMessage(message) {
  loadingMessage.textContent = message;
}

// Utility functions
function setLoading(loading) {
  submitBtn.disabled = loading;
  submitBtn.textContent = loading ? 'Analyzing...' : 'Analyze Brand';
  loadingSection.classList.toggle('hidden', !loading);
}

function showError(message) {
  errorMessage.textContent = message;
  errorSection.classList.remove('hidden');
}

function hideError() {
  errorSection.classList.add('hidden');
}

function hideResults() {
  resultsSection.classList.add('hidden');
}

function truncate(str, maxLen) {
  if (!str || str.length <= maxLen) return str;
  return str.substring(0, maxLen) + '...';
}

function formatPrice(price) {
  if (!price) return '-';
  if (typeof price === 'string') return price;
  return `$${price.toFixed(2)}`;
}
