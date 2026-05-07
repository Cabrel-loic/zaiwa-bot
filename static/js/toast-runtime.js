// Vanilla JS Toast System - No React dependency
const TOAST_ROOT_ID = 'app-toast-root';

class ToastManager {
  constructor() {
    this.toasts = new Map();
    this.nextId = 1;
  }

  createContainer() {
    const container = document.getElementById(TOAST_ROOT_ID);
    if (!container) return null;
    
    container.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      z-index: 9999;
      pointer-events: none;
    `;
    
    return container;
  }

  showToast(message, type = 'info', duration = 3500) {
    const container = this.createContainer();
    if (!container) return null;

    const id = this.nextId++;
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.style.cssText = `
      background: white;
      border: 1px solid #e5e7eb;
      border-radius: 12px;
      padding: 12px 16px;
      margin-bottom: 10px;
      box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
      max-width: 440px;
      pointer-events: auto;
      display: flex;
      align-items: center;
      gap: 12px;
      transform: translateX(100%);
      transition: transform 0.3s ease-out;
      opacity: 0;
    `;

    // Icon based on type
    const icons = {
      success: '✓',
      error: '✕',
      info: 'ℹ',
      loading: '⟳'
    };

    const colors = {
      success: { bg: '#10b981', text: 'white' },
      error: { bg: '#ef4444', text: 'white' },
      info: { bg: '#3b82f6', text: 'white' },
      loading: { bg: '#6b7280', text: 'white' }
    };

    const icon = document.createElement('div');
    icon.style.cssText = `
      width: 20px;
      height: 20px;
      border-radius: 50%;
      background: ${colors[type].bg};
      color: ${colors[type].text};
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: bold;
      font-size: 12px;
      flex-shrink: 0;
    `;
    icon.textContent = icons[type];

    if (type === 'loading') {
      icon.style.animation = 'spin 1s linear infinite';
    }

    const text = document.createElement('div');
    text.style.cssText = `
      flex: 1;
      color: #111827;
      font-size: 14px;
      line-height: 1.4;
    `;
    text.textContent = message;

    toast.appendChild(icon);
    toast.appendChild(text);

    container.appendChild(toast);

    // Animate in
    requestAnimationFrame(() => {
      toast.style.transform = 'translateX(0)';
      toast.style.opacity = '1';
    });

    const toastData = { element: toast, type, timeout: null };
    this.toasts.set(id, toastData);

    // Auto dismiss
    if (type !== 'loading' && duration > 0) {
      toastData.timeout = setTimeout(() => this.dismiss(id), duration);
    }

    return id;
  }

  dismiss(id) {
    const toast = this.toasts.get(id);
    if (!toast) return;

    if (toast.timeout) {
      clearTimeout(toast.timeout);
    }

    toast.element.style.transform = 'translateX(100%)';
    toast.element.style.opacity = '0';

    setTimeout(() => {
      if (toast.element.parentNode) {
        toast.element.parentNode.removeChild(toast.element);
      }
      this.toasts.delete(id);
    }, 300);
  }
}

// Add spin animation for loading
if (!document.querySelector('#toast-styles')) {
  const style = document.createElement('style');
  style.id = 'toast-styles';
  style.textContent = `
    @keyframes spin {
      from { transform: rotate(0deg); }
      to { transform: rotate(360deg); }
    }
  `;
  document.head.appendChild(style);
}

const toastManager = new ToastManager();

window.appToast = {
  info(message, options = {}) {
    return toastManager.showToast(message, 'info', options.duration || 3500);
  },
  success(message, options = {}) {
    return toastManager.showToast(message, 'success', options.duration || 2600);
  },
  error(message, options = {}) {
    return toastManager.showToast(message, 'error', options.duration || 4000);
  },
  loading(message, options = {}) {
    return toastManager.showToast(message, 'loading', 0); // No auto-dismiss for loading
  },
  dismiss(toastId) {
    toastManager.dismiss(toastId);
  },
  promise(promiseOrFactory, messages, options = {}) {
    const loadingId = this.loading(messages.loading || 'Loading...');
    
    Promise.resolve(promiseOrFactory)
      .then((result) => {
        this.dismiss(loadingId);
        this.success(messages.success || 'Success!');
        return result;
      })
      .catch((error) => {
        this.dismiss(loadingId);
        this.error(messages.error || error.message || 'An error occurred');
        throw error;
      });
    
    return loadingId;
  },
};

document.addEventListener('DOMContentLoaded', () => {
  // Initialize toast container
  toastManager.createContainer();
});
