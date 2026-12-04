// The counter is an aid only; the server enforces the length limit as well.
const description = document.getElementById('description');
const count = document.getElementById('description-count');
if (description && count) {
  const updateCount = () => { count.textContent = `${description.value.length.toLocaleString()} of 3,000 characters`; };
  description.addEventListener('input', updateCount);
  updateCount();
}

// Ask for a second, explicit action before a permanent deletion.
document.querySelectorAll('[data-open-dialog]').forEach((trigger) => {
  const dialog = document.getElementById(trigger.dataset.openDialog);
  if (!dialog || typeof dialog.showModal !== 'function') return;
  trigger.hidden = false;
  trigger.addEventListener('click', () => dialog.showModal());
  dialog.querySelector('[data-close-dialog]')?.addEventListener('click', () => dialog.close());
  dialog.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      event.preventDefault();
      dialog.close();
    }
  });
  dialog.addEventListener('close', () => trigger.focus());
});
