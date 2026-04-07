/* ============================================================
   Smart Ration Shop Distribution Monitoring System
   main.js  –  Global JavaScript
   ============================================================ */

(function () {
  'use strict';

  /* ── Sidebar Toggle ───────────────────────────────────────── */
  const sidebarToggleBtn = document.getElementById('sidebarToggle');
  if (sidebarToggleBtn) {
    sidebarToggleBtn.addEventListener('click', () => {
      const isMobile = window.innerWidth < 769;
      if (isMobile) {
        document.body.classList.toggle('sidebar-open');

        // Overlay management
        let overlay = document.querySelector('.sidebar-overlay');
        if (document.body.classList.contains('sidebar-open')) {
          if (!overlay) {
            overlay = document.createElement('div');
            overlay.className = 'sidebar-overlay';
            document.body.appendChild(overlay);
          }
          overlay.addEventListener('click', () => {
            document.body.classList.remove('sidebar-open');
            overlay.remove();
          });
        } else if (overlay) {
          overlay.remove();
        }
      } else {
        document.body.classList.toggle('sidebar-collapsed');
      }
    });
  }

  /* ── Auto-dismiss flash alerts ───────────────────────────── */
  setTimeout(() => {
    document.querySelectorAll('.alert.alert-success, .alert.alert-info').forEach(el => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
      bsAlert.close();
    });
  }, 4000);

  /* ── DataTable-like search within tables ─────────────────── */
  const tableSearchInput = document.getElementById('tableSearch');
  if (tableSearchInput) {
    tableSearchInput.addEventListener('keyup', function () {
      const filter = this.value.toLowerCase();
      document.querySelectorAll('.searchable-table tbody tr').forEach(row => {
        row.style.display =
          row.textContent.toLowerCase().includes(filter) ? '' : 'none';
      });
    });
  }

  /* ── Form validation bootstrap style ────────────────────── */
  document.querySelectorAll('form[novalidate]').forEach(form => {
    form.addEventListener('submit', function (e) {
      if (!this.checkValidity()) {
        e.preventDefault();
        e.stopPropagation();
      }
      this.classList.add('was-validated');
    });
  });

  /* ── Confirm delete links ────────────────────────────────── */
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', function (e) {
      if (!confirm(this.dataset.confirm || 'Are you sure?')) {
        e.preventDefault();
      }
    });
  });

  /* ── Tooltip initialisation ──────────────────────────────── */
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
    new bootstrap.Tooltip(el);
  });

  /* ── Active nav-link highlighter (fallback) ──────────────── */
  const currentPath = window.location.pathname;
  document.querySelectorAll('#sidebar .nav-link').forEach(link => {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });

  /* ── SMS simulation helper ───────────────────────────────── */
  window.simulateSMS = function (phone, message) {
    console.log(`[SMS SIM] To: ${phone} | Msg: ${message}`);
    const toast = document.createElement('div');
    toast.className = 'toast align-items-center text-white bg-success border-0 position-fixed bottom-0 end-0 m-3';
    toast.setAttribute('role', 'alert');
    toast.style.zIndex = 9999;
    toast.innerHTML = `
      <div class="d-flex">
        <div class="toast-body">
          <i class="bi bi-phone me-1"></i>
          SMS sent to ${phone}: <em>${message}</em>
        </div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto"
                data-bs-dismiss="toast"></button>
      </div>`;
    document.body.appendChild(toast);
    const bsToast = new bootstrap.Toast(toast, { delay: 3500 });
    bsToast.show();
    toast.addEventListener('hidden.bs.toast', () => toast.remove());
  };

  /* ── Stock alert simulation ──────────────────────────────── */
  window.checkStockAlerts = function () {
    fetch('/api/dashboard_chart')
      .catch(() => {/* silently fail */});
  };

  /* ── Print helper ────────────────────────────────────────── */
  window.printReport = function () {
    window.print();
  };

  /* ══════════════════════════════════════════════════════════
     ADVANCED TN FEATURES
     ══════════════════════════════════════════════════════════ */

  /* ── Page Load Progress Bar ──────────────────────────────── */
  const pageLoader = document.getElementById('tn-page-loader');
  if (pageLoader) {
    window.addEventListener('load', () => {
      pageLoader.style.opacity = '0';
      pageLoader.style.transition = 'opacity 0.5s';
      setTimeout(() => pageLoader.remove(), 600);
    });
  }

  /* ── Dark Mode (persisted via localStorage) ──────────────── */
  (function initDarkMode() {
    if (localStorage.getItem('tn-dark-mode') === 'on') {
      document.body.classList.add('dark-mode');
      const icon = document.querySelector('#darkModeToggle i');
      if (icon) icon.className = 'bi bi-sun-fill';
    }
  })();

  window.toggleDarkMode = function () {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    localStorage.setItem('tn-dark-mode', isDark ? 'on' : 'off');
    const icon = document.querySelector('#darkModeToggle i');
    if (icon) icon.className = isDark ? 'bi bi-sun-fill' : 'bi bi-moon-stars-fill';
  };

  /* ── TN Toast Notification System ────────────────────────── */
  window.tnToast = function (type, title, message, duration) {
    duration = duration || 4000;
    let container = document.getElementById('tn-toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'tn-toast-container';
      document.body.appendChild(container);
    }
    const icons = {
      success: 'bi-check-circle-fill',
      error:   'bi-x-circle-fill',
      warning: 'bi-exclamation-triangle-fill',
      info:    'bi-info-circle-fill'
    };
    const toast = document.createElement('div');
    toast.className = 'tn-toast tn-toast-' + type;
    toast.innerHTML =
      '<i class="bi ' + (icons[type] || icons.info) + '"></i>' +
      '<div><strong>' + title + '</strong>' +
        (message ? '<div style="font-size:.85rem;opacity:.85">' + message + '</div>' : '') +
      '</div>' +
      '<button onclick="this.parentElement.remove()" ' +
        'style="margin-left:auto;background:none;border:none;color:inherit;' +
               'font-size:1.2rem;cursor:pointer;padding:0 4px;line-height:1">&times;</button>';
    container.appendChild(toast);
    requestAnimationFrame(() => toast.classList.add('show'));
    setTimeout(function () {
      toast.classList.remove('show');
      setTimeout(() => toast.remove(), 400);
    }, duration);
  };

  /* ── Stat Counter Count-Up Animation ─────────────────────── */
  document.querySelectorAll('.stat-number[data-count]').forEach(function (el) {
    const target = parseInt(el.dataset.count, 10);
    if (isNaN(target)) return;
    const obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        obs.disconnect();
        let current = 0;
        const interval = setInterval(function () {
          current += Math.max(1, Math.ceil(target / 60));
          if (current >= target) { current = target; clearInterval(interval); }
          el.textContent = current.toLocaleString('en-IN');
        }, 16);
      });
    }, { threshold: 0.5 });
    obs.observe(el);
  });

  /* ── FAB Speed-Dial ───────────────────────────────────────── */
  const fabMain = document.getElementById('tn-fab-main');
  if (fabMain) {
    fabMain.addEventListener('click', function (e) {
      e.stopPropagation();
      const container = fabMain.closest('.tn-fab-container');
      container.classList.toggle('open');
      const icon = fabMain.querySelector('i');
      if (icon) icon.className = container.classList.contains('open') ? 'bi bi-x-lg' : 'bi bi-plus-lg';
    });
    document.addEventListener('click', function () {
      const container = fabMain.closest('.tn-fab-container');
      if (container) {
        container.classList.remove('open');
        const icon = fabMain.querySelector('i');
        if (icon) icon.className = 'bi bi-plus-lg';
      }
    });
  }

  /* ── Ripple Effect on .ripple-btn ────────────────────────── */
  document.addEventListener('click', function (e) {
    const btn = e.target.closest('.ripple-btn');
    if (!btn) return;
    const existing = btn.querySelector('.ripple');
    if (existing) existing.remove();
    const circle = document.createElement('span');
    const diameter = Math.max(btn.clientWidth, btn.clientHeight);
    const rect = btn.getBoundingClientRect();
    circle.className = 'ripple';
    circle.style.width  = diameter + 'px';
    circle.style.height = diameter + 'px';
    circle.style.left   = (e.clientX - rect.left - diameter / 2) + 'px';
    circle.style.top    = (e.clientY - rect.top  - diameter / 2) + 'px';
    btn.style.position = 'relative';
    btn.style.overflow = 'hidden';
    btn.appendChild(circle);
    setTimeout(() => circle.remove(), 700);
  });

  /* ── Announcement Ticker ──────────────────────────────────── */
  (function initTicker() {
    const ticker = document.querySelector('.tn-ticker-content');
    if (!ticker) return;
    const messages = [
      '🌾 Rice: 5 kg per family this month  ',
      '⚠️ Carry original Ration Card during collection  ',
      '📅 Distribution window: 1st – 20th of every month  ',
      '📣 New BPL applications open at district offices  ',
      '🏛️ Tamil Nadu Civil Supplies Corporation – Serving 3.5 Crore families  ',
      '📱 Report grievances at 1967 (Toll-Free)  '
    ];
    ticker.textContent = messages.join('  ●  ');
  })();

  /* ── Skeleton → Content helper ───────────────────────────── */
  window.hideSkeleton = function (skeletonId, contentId) {
    const sk = document.getElementById(skeletonId);
    const ct = document.getElementById(contentId);
    if (sk) sk.style.display = 'none';
    if (ct) ct.style.display = '';
  };

})();
