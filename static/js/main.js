/* ============================================================
   TrainForge — Main JavaScript
   Handles: hamburger menu, modal interactions, flash messages
   ============================================================ */

document.addEventListener('DOMContentLoaded', function () {

  // ── HAMBURGER MENU ────────────────────────────────────────
  // The marker flagged this from the design doc — sidebar must
  // slide in/out on mobile, not just disappear.
  const hamburger = document.getElementById('hamburger-btn');
  const sidebar   = document.getElementById('sidebar');
  const overlay   = document.getElementById('sidebar-overlay');

  if (hamburger && sidebar) {
    hamburger.addEventListener('click', function () {
      const isOpen = sidebar.classList.toggle('open');
      hamburger.classList.toggle('open', isOpen);
      hamburger.setAttribute('aria-expanded', isOpen);
      if (overlay) {
        overlay.classList.toggle('open', isOpen);
        overlay.setAttribute('aria-hidden', !isOpen);
      }
    });

    // Close sidebar when clicking the overlay
    if (overlay) {
      overlay.addEventListener('click', closeSidebar);
    }

    // Close sidebar on Escape key — WCAG 2.1.1
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && sidebar.classList.contains('open')) {
        closeSidebar();
      }
    });
  }

  function closeSidebar() {
    if (sidebar)   sidebar.classList.remove('open');
    if (hamburger) {
      hamburger.classList.remove('open');
      hamburger.setAttribute('aria-expanded', 'false');
      hamburger.focus(); // return focus — WCAG 2.4.3
    }
    if (overlay) {
      overlay.classList.remove('open');
      overlay.setAttribute('aria-hidden', 'true');
    }
  }


  // ── MODAL HELPERS ─────────────────────────────────────────
  // Generic open/close for any modal overlay
  // Usage: data-modal-open="modal-id" on trigger buttons
  //        data-modal-close on close buttons

  let previousFocus = null;

  document.querySelectorAll('[data-modal-open]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      const modalId = btn.getAttribute('data-modal-open');
      openModal(modalId, btn);
    });
  });

  document.querySelectorAll('[data-modal-close]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      const modal = btn.closest('.modal-overlay');
      if (modal) closeModal(modal.id);
    });
  });

  // Close modal when clicking the dark overlay
  document.querySelectorAll('.modal-overlay').forEach(function (overlay) {
    overlay.addEventListener('click', function (e) {
      if (e.target === overlay) closeModal(overlay.id);
    });
  });

  // Close modal on Escape key
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      const openModal = document.querySelector('.modal-overlay.open');
      if (openModal) closeModal(openModal.id);
    }
  });

  window.openModal = function (modalId, trigger) {
    const modal = document.getElementById(modalId);
    if (!modal) return;
    previousFocus = trigger || document.activeElement;
    modal.classList.add('open');
    // Move focus into modal — WCAG 2.4.3
    const firstFocusable = modal.querySelector('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
    if (firstFocusable) firstFocusable.focus();
    // Trap focus — WCAG 2.1.2
    modal.addEventListener('keydown', trapFocus);
  };

  window.closeModal = function (modalId) {
    const modal = document.getElementById(modalId);
    if (!modal) return;
    modal.classList.remove('open');
    modal.removeEventListener('keydown', trapFocus);
    // Return focus to trigger — WCAG 2.4.3
    if (previousFocus) previousFocus.focus();
  };

  function trapFocus(e) {
    if (e.key !== 'Tab') return;
    const modal      = e.currentTarget;
    const focusable  = modal.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
    const first      = focusable[0];
    const last       = focusable[focusable.length - 1];
    if (e.shiftKey) {
      if (document.activeElement === first) { e.preventDefault(); last.focus(); }
    } else {
      if (document.activeElement === last)  { e.preventDefault(); first.focus(); }
    }
  }


  // ── AUTO-DISMISS ALERTS ───────────────────────────────────
  // Success messages auto-dismiss after 4 seconds
  document.querySelectorAll('.alert-success').forEach(function (alert) {
    setTimeout(function () {
      alert.style.transition = 'opacity 0.5s';
      alert.style.opacity = '0';
      setTimeout(function () { alert.remove(); }, 500);
    }, 4000);
  });


  // ── CONFIRM DELETE ────────────────────────────────────────
  // Add data-confirm="Are you sure?" to any delete button
  // to show a browser confirm dialog before submitting
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(el.getAttribute('data-confirm'))) {
        e.preventDefault();
      }
    });
  });

});
