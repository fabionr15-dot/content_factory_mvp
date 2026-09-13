export function setActiveNav() {
  const links = document.querySelectorAll('[data-nav-link]');
  const path = window.location.pathname.split('/').pop();
  links.forEach((link) => {
    const target = link.getAttribute('href');
    if (target && target.endsWith(path)) {
      link.classList.add('active');
    }
  });
}

export function initMobileNav() {
  const toggle = document.querySelector('[data-mobile-toggle]');
  const drawer = document.querySelector('[data-mobile-drawer]');
  if (!toggle || !drawer) return;
  toggle.addEventListener('click', () => {
    drawer.hidden = !drawer.hidden;
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      drawer.hidden = true;
    }
  });
}

export function basePathFromPage() {
  if (window.location.pathname.includes('/pages/')) {
    return '..';
  }
  return '.';
}
