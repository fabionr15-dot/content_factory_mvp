import { trackEvent } from './analytics.js';

export async function initProjectFilters(basePath) {
  const container = document.querySelector('[data-projects-grid]');
  if (!container) return;
  let projects = [];
  try {
    const response = await fetch(`${basePath}/data/projects.json`);
    if (!response.ok) throw new Error('Fetch failed');
    projects = await response.json();
  } catch {
    showFetchError();
    return;
  }

  const searchInput = document.querySelector('[data-project-search]');
  const filterForm = document.querySelector('[data-project-filters]');
  const sortSelect = document.querySelector('[data-project-sort]');

  function render(items) {
    container.innerHTML = '';
    if (!items.length) {
      container.innerHTML = '<p class="notice">No projects match these filters.</p>';
      return;
    }
    items.forEach((project) => {
      const card = document.createElement('article');
      card.className = 'card';
      card.innerHTML = `
        <img src="../assets/img/placeholders/${project.hero_image}" alt="${project.title}" />
        <h3>${project.title}</h3>
        <p>${project.summary}</p>
        <a class="btn secondary" href="project_detail.html?id=${project.id}">View project</a>
      `;
      container.appendChild(card);
    });
  }

  function getFilters() {
    const data = new FormData(filterForm);
    const filters = {
      property_type: data.getAll('property_type'),
      location: data.getAll('location'),
      scope: data.getAll('scope'),
      style: data.getAll('style'),
      constraints: data.getAll('constraints'),
    };
    return filters;
  }

  function applyFilters() {
    const query = (searchInput.value || '').toLowerCase();
    const filters = getFilters();
    let filtered = projects.filter((project) =>
      project.title.toLowerCase().includes(query)
    );

    Object.keys(filters).forEach((key) => {
      if (filters[key].length) {
        filtered = filtered.filter((project) =>
          filters[key].some((value) => project[key].includes(value))
        );
      }
    });

    if (sortSelect.value === 'most_similar') {
      filtered = filtered.sort((a, b) => a.title.localeCompare(b.title));
    }

    render(filtered);
    trackEvent('project_filter_change', { query, filters, sort: sortSelect.value });
  }

  searchInput.addEventListener('input', applyFilters);
  filterForm.addEventListener('change', applyFilters);
  sortSelect.addEventListener('change', applyFilters);

  render(projects);
}

export async function initJournalFilters(basePath) {
  const container = document.querySelector('[data-articles-grid]');
  if (!container) return;
  let articles = [];
  try {
    const response = await fetch(`${basePath}/data/articles.json`);
    if (!response.ok) throw new Error('Fetch failed');
    articles = await response.json();
  } catch {
    showFetchError();
    return;
  }

  const searchInput = document.querySelector('[data-article-search]');
  const topicButtons = document.querySelectorAll('[data-topic]');

  let activeTopic = 'all';

  function render(items) {
    container.innerHTML = '';
    items.forEach((article) => {
      const card = document.createElement('article');
      card.className = 'card';
      card.innerHTML = `
        <img src="../assets/img/placeholders/${article.hero_image}" alt="${article.title}" />
        <h3>${article.title}</h3>
        <p>${article.excerpt}</p>
        <a class="btn secondary" href="article.html?id=${article.id}">Read</a>
      `;
      container.appendChild(card);
    });
  }

  function applyFilters() {
    const query = (searchInput.value || '').toLowerCase();
    let filtered = articles.filter((article) =>
      article.title.toLowerCase().includes(query)
    );
    if (activeTopic !== 'all') {
      filtered = filtered.filter((article) => article.topic === activeTopic);
    }
    render(filtered);
  }

  topicButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
      activeTopic = btn.getAttribute('data-topic');
      topicButtons.forEach((b) => b.classList.remove('badge'));
      btn.classList.add('badge');
      applyFilters();
    });
  });

  searchInput.addEventListener('input', applyFilters);
  render(articles);
}

function showFetchError() {
  if (document.querySelector('[data-fetch-error]')) return;
  const banner = document.createElement('div');
  banner.className = 'notice';
  banner.setAttribute('data-fetch-error', 'true');
  banner.textContent =
    'This prototype must be served over http. Please run serve.py and open the localhost URL.';
  document.body.prepend(banner);
}
