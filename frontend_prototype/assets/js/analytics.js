import { loadLocal, saveLocal } from './storage.js';

export function trackEvent(name, params = {}) {
  const entry = { name, params, ts: new Date().toISOString() };
  const log = loadLocal('analytics_log', []);
  log.push(entry);
  saveLocal('analytics_log', log);
  console.log('[track]', entry);
}
