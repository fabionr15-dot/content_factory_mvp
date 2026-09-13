export function initLightbox() {
  const modal = document.querySelector('[data-modal]');
  const modalImage = document.querySelector('[data-modal-image]');
  const closeBtn = document.querySelector('[data-modal-close]');
  if (!modal || !modalImage || !closeBtn) return;

  document.querySelectorAll('[data-lightbox]').forEach((img) => {
    img.addEventListener('click', () => {
      modalImage.src = img.src;
      modal.classList.add('open');
      modal.setAttribute('aria-hidden', 'false');
    });
  });

  closeBtn.addEventListener('click', () => {
    modal.classList.remove('open');
    modal.setAttribute('aria-hidden', 'true');
  });
}
