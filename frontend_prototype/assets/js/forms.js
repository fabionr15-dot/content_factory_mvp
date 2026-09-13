import { loadLocal, saveLocal } from './storage.js';
import { trackEvent } from './analytics.js';

export function initContactForm() {
  const form = document.querySelector('[data-multistep-form]');
  if (!form) return;
  const steps = form.querySelectorAll('[data-step]');
  let current = 0;

  function showStep(index) {
    steps.forEach((step, idx) => {
      step.hidden = idx !== index;
    });
    current = index;
  }

  function collectData() {
    const data = Object.fromEntries(new FormData(form).entries());
    return data;
  }

  form.addEventListener('click', (event) => {
    const action = event.target.getAttribute('data-action');
    if (!action) return;
    event.preventDefault();

    if (action === 'next') {
      trackEvent('form_step_next', { step: current + 1 });
      showStep(Math.min(current + 1, steps.length - 1));
    }

    if (action === 'prev') {
      showStep(Math.max(current - 1, 0));
    }

    if (action === 'submit') {
      const data = collectData();
      if (!data.email || !data.consent) {
        alert('Please complete required fields.');
        return;
      }
      const queue = loadLocal('leads_queue', []);
      queue.push({ data, ts: new Date().toISOString() });
      saveLocal('leads_queue', queue);
      trackEvent('form_submit', { source: 'contact_form' });
      window.location.href = 'thank_you.html';
    }
  });

  showStep(0);
}
