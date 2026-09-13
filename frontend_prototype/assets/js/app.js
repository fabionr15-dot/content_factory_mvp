import { setActiveNav, initMobileNav, basePathFromPage } from './router.js';
import { initProjectFilters, initJournalFilters } from './filters.js';
import { initContactForm } from './forms.js';
import { initLightbox } from './modal.js';
import { trackEvent } from './analytics.js';
import { loadLocal, saveLocal } from './storage.js';

async function loadComponent(selector, path) {
  const container = document.querySelector(selector);
  if (!container) return;
  try {
    const response = await fetch(path);
    if (!response.ok) throw new Error('Fetch failed');
    container.innerHTML = await response.text();
  } catch {
    showFetchError();
  }
}

async function init() {
  const base = basePathFromPage();
  window.__basePath = base;
  await loadComponent('[data-header]', `${base}/components/header.html`);
  await loadComponent('[data-footer]', `${base}/components/footer.html`);
  await loadOptional('[data-testimonials]', `${base}/components/testimonial_slider.html`);
  await loadOptional('[data-faq]', `${base}/components/faq_accordion.html`, () => {
    window.FrontendPrototype?.initAccordion();
  });
  await loadOptional('[data-cta]', `${base}/components/cta_band.html`);
  await loadOptional('[data-form]', `${base}/components/form_multistep.html`);

  setActiveNav();
  initMobileNav();
  initProjectFilters(base);
  initJournalFilters(base);
  initContactForm();
  initLightbox();
  initAccordion();
  initProjectDetail(base);
  initArticleDetail(base);
  initShareButtons();
  initSaveButtons();

  document.querySelectorAll('[data-track-whatsapp]').forEach((el) => {
    el.addEventListener('click', () => trackEvent('whatsapp_click'));
  });
  document.querySelectorAll('[data-track-call]').forEach((el) => {
    el.addEventListener('click', () => trackEvent('call_click'));
  });
}

init();

async function loadOptional(selector, path, callback) {
  const container = document.querySelector(selector);
  if (!container) return;
  try {
    const response = await fetch(path);
    if (!response.ok) throw new Error('Fetch failed');
    container.innerHTML = await response.text();
    if (callback) callback();
  } catch {
    showFetchError();
  }
}

function initAccordion() {
  document.querySelectorAll('.accordion-button').forEach((button) => {
    button.addEventListener('click', () => {
      const content = button.nextElementSibling;
      const isOpen = content.classList.toggle('open');
      button.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    });
  });
}

async function initProjectDetail(basePath) {
  const container = document.querySelector('[data-project-detail]');
  if (!container) return;
  const params = new URLSearchParams(window.location.search);
  const id = params.get('id');
  const response = await fetch(`${basePath}/data/projects.json`);
  const projects = await response.json();
  const project = projects.find((item) => item.id === id);
  if (!project) return;
  container.querySelector('[data-project-title]').textContent = project.title;
  container.querySelector('[data-project-summary]').textContent = project.summary;
  container.querySelector('[data-project-location]').textContent = project.location;
  trackEvent('project_detail_view', { id });
}

async function initArticleDetail(basePath) {
  const container = document.querySelector('[data-article-detail]');
  if (!container) return;
  const params = new URLSearchParams(window.location.search);
  const id = params.get('id');
  const response = await fetch(`${basePath}/data/articles.json`);
  const articles = await response.json();
  const article = articles.find((item) => item.id === id);
  if (!article) return;
  container.querySelector('[data-article-title]').textContent = article.title;
  container.querySelector('[data-article-excerpt]').textContent = article.excerpt;
  trackEvent('article_view', { id });
  initTocHighlight();
  initArticleScrollTracking();
}

function initShareButtons() {
  document.querySelectorAll('[data-share-link]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      await navigator.clipboard.writeText(window.location.href);
      trackEvent('project_share');
      alert('Link copied.');
    });
  });
}

function initSaveButtons() {
  document.querySelectorAll('[data-save-project]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const id = btn.getAttribute('data-save-project');
      const saved = loadLocal('saved_projects', []);
      if (!saved.includes(id)) saved.push(id);
      saveLocal('saved_projects', saved);
      trackEvent('project_save', { id });
      alert('Saved to inspiration.');
    });
  });
}

function initTocHighlight() {
  const tocLinks = document.querySelectorAll('[data-toc-link]');
  if (!tocLinks.length) return;
  const sections = Array.from(tocLinks).map((link) => {
    const target = document.querySelector(link.getAttribute('href'));
    return { link, target };
  });
  window.addEventListener('scroll', () => {
    const scrollPos = window.scrollY + 120;
    sections.forEach(({ link, target }) => {
      if (!target) return;
      const active = scrollPos >= target.offsetTop && scrollPos < target.offsetTop + target.offsetHeight;
      link.classList.toggle('active', active);
    });
  });
}

function initArticleScrollTracking() {
  let fired = false;
  window.addEventListener('scroll', () => {
    if (fired) return;
    const scrolled = window.scrollY + window.innerHeight;
    const height = document.documentElement.scrollHeight;
    if (scrolled / height > 0.5) {
      fired = true;
      trackEvent('article_scroll_50');
    }
  });
}

window.FrontendPrototype = {
  initAccordion,
};

function showFetchError() {
  if (document.querySelector('[data-fetch-error]')) return;
  const banner = document.createElement('div');
  banner.className = 'notice';
  banner.setAttribute('data-fetch-error', 'true');
  banner.textContent =
    'This prototype must be served over http. Please run serve.py and open the localhost URL.';
  document.body.prepend(banner);
}
