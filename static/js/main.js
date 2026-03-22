/**
 * Material Design 3 Component Interactions
 * Scri-Kitty Unified App
 */

// === Navigation Drawer ===
function initNavigationDrawer() {
  const drawer = document.querySelector('.m3-navigation-drawer');
  const drawerToggle = document.querySelector('[data-drawer-toggle]');
  const drawerOverlay = document.querySelector('.drawer-overlay');
  
  if (!drawer) return;
  
  function openDrawer() {
    drawer.classList.add('m3-navigation-drawer--open');
    drawerOverlay?.classList.add('drawer-overlay--visible');
    document.body.style.overflow = 'hidden';
  }
  
  function closeDrawer() {
    drawer.classList.remove('m3-navigation-drawer--open');
    drawerOverlay?.classList.remove('drawer-overlay--visible');
    document.body.style.overflow = '';
  }
  
  drawerToggle?.addEventListener('click', openDrawer);
  drawerOverlay?.addEventListener('click', closeDrawer);
  
  // Close on escape key
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && drawer.classList.contains('m3-navigation-drawer--open')) {
      closeDrawer();
    }
  });
}

// === Snackbar ===
class Snackbar {
  constructor(options = {}) {
    this.container = options.container || document.body;
    this.duration = options.duration || 4000;
  }
  
  show(message, actionText, actionCallback) {
    // Remove existing snackbar
    const existing = this.container.querySelector('.m3-snackbar');
    if (existing) existing.remove();
    
    // Create snackbar
    const snackbar = document.createElement('div');
    snackbar.className = 'm3-snackbar';
    snackbar.innerHTML = `
      <span class="m3-snackbar__message">${message}</span>
      ${actionText ? `<button class="m3-snackbar__action">${actionText}</button>` : ''}
    `;
    
    this.container.appendChild(snackbar);
    
    // Add action handler
    if (actionText && actionCallback) {
      snackbar.querySelector('.m3-snackbar__action').addEventListener('click', () => {
        actionCallback();
        this.hide(snackbar);
      });
    }
    
    // Show animation
    requestAnimationFrame(() => {
      snackbar.classList.add('m3-snackbar--visible');
    });
    
    // Auto hide
    if (this.duration > 0) {
      setTimeout(() => this.hide(snackbar), this.duration);
    }
    
    return snackbar;
  }
  
  hide(snackbar) {
    if (!snackbar) return;
    snackbar.classList.remove('m3-snackbar--visible');
    setTimeout(() => snackbar.remove(), 300);
  }
}

// === Dialog ===
class Dialog {
  constructor(options = {}) {
    this.container = options.container || document.body;
  }
  
  show(title, content, actions = []) {
    // Remove existing dialog
    const existing = this.container.querySelector('.m3-dialog-overlay');
    if (existing) existing.remove();
    
    // Create dialog
    const overlay = document.createElement('div');
    overlay.className = 'm3-dialog-overlay';
    overlay.innerHTML = `
      <div class="m3-dialog" role="dialog" aria-modal="true">
        <h2 class="m3-dialog__title">${title}</h2>
        <div class="m3-dialog__content">${content}</div>
        <div class="m3-dialog__actions">
          ${actions.map(action => `
            <button class="m3-button ${action.variant === 'filled' ? 'm3-button--filled' : 'm3-button--text'}" 
                    data-action="${action.label}">
              ${action.label}
            </button>
          `).join('')}
        </div>
      </div>
    `;
    
    this.container.appendChild(overlay);
    
    // Show animation
    requestAnimationFrame(() => {
      overlay.classList.add('m3-dialog-overlay--visible');
    });
    
    // Handle actions
    overlay.querySelectorAll('[data-action]').forEach(button => {
      button.addEventListener('click', () => {
        const action = actions.find(a => a.label === button.dataset.action);
        if (action?.handler) {
          action.handler();
        }
        this.hide(overlay);
      });
    });
    
    // Close on overlay click
    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) {
        this.hide(overlay);
      }
    });
    
    // Close on escape
    const handleEscape = (e) => {
      if (e.key === 'Escape') {
        this.hide(overlay);
        document.removeEventListener('keydown', handleEscape);
      }
    };
    document.addEventListener('keydown', handleEscape);
    
    return overlay;
  }
  
  hide(overlay) {
    if (!overlay) return;
    overlay.classList.remove('m3-dialog-overlay--visible');
    setTimeout(() => overlay.remove(), 300);
  }
}

// === File Upload Helper ===
function initFileUpload(options) {
  const { dropZone, input, onFilesSelected } = options;
  
  if (!dropZone) return;
  
  // Click to upload
  dropZone.addEventListener('click', () => {
    input?.click();
  });
  
  // File input change
  input?.addEventListener('change', (e) => {
    if (e.target.files?.length) {
      onFilesSelected(Array.from(e.target.files));
    }
  });
  
  // Drag and drop
  dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('upload-area--dragover');
  });
  
  dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('upload-area--dragover');
  });
  
  dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('upload-area--dragover');
    if (e.dataTransfer?.files?.length) {
      onFilesSelected(Array.from(e.dataTransfer.files));
    }
  });
}

// === Theme Toggle ===
function initThemeToggle() {
  const toggle = document.querySelector('[data-theme-toggle]');
  const html = document.documentElement;
  
  if (!toggle) return;
  
  // Check saved preference
  const savedTheme = localStorage.getItem('theme');
  if (savedTheme) {
    html.classList.toggle('dark-theme', savedTheme === 'dark');
  }
  
  toggle.addEventListener('click', () => {
    const isDark = html.classList.toggle('dark-theme');
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
  });
}

// === Form Helper ===
async function submitForm(endpoint, formData, options = {}) {
  const { onStart, onSuccess, onError } = options;
  
  try {
    onStart?.();
    
    const response = await fetch(endpoint, {
      method: 'POST',
      body: formData,
    });
    
    const result = await response.json();
    
    if (response.ok && (result.success || !('success' in result))) {
      onSuccess?.(result);
    } else {
      onError?.(result.error || result.message || 'Operation failed');
    }
  } catch (error) {
    onError?.(error.message);
  }
}

// === Initialize on DOM Ready ===
document.addEventListener('DOMContentLoaded', () => {
  initNavigationDrawer();
  initThemeToggle();
});

// === Export for module usage ===
window.ScriKitty = {
  Snackbar,
  Dialog,
  initFileUpload,
  submitForm,
};
