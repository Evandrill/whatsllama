// Modern JavaScript for WhatsLLaMA Popup
class WhatsLLaMAPopup {
  constructor() {
    this.SERVER_URL = 'http://localhost:3000';
    this.elements = {};
    this.debounceTimers = {};
    this.isConnected = false;
    
    this.init();
  }

  // Initialize the popup
  init() {
    this.cacheElements();
    this.bindEvents();
    this.showLoading();
    this.loadData();
    this.startConnectionMonitoring();
  }

  // Cache DOM elements for better performance
  cacheElements() {
    this.elements = {
      loadingOverlay: document.getElementById('loadingOverlay'),
      toggleActive: document.getElementById('toggleActive'),
      relaunchActive: document.getElementById('relaunchActive'),
      relaunchHours: document.getElementById('relaunchHours'),
      relaunchPrompt: document.getElementById('relaunchPrompt'),
      saveStatus: document.getElementById('saveStatus'),
      statusIndicator: document.getElementById('statusIndicator'),
      statusText: document.getElementById('statusText'),
      totalConversations: document.getElementById('totalConversations'),
      totalMessagesSent: document.getElementById('totalMessagesSent'),
      conversationStatsList: document.getElementById('conversationStatsList'),
      refreshStats: document.getElementById('refreshStats'),
      toastContainer: document.getElementById('toastContainer'),
      allInputs: document.querySelectorAll('input, textarea')
    };
  }

  // Bind event listeners
  bindEvents() {
    // Main controls
    this.elements.toggleActive.addEventListener('change', () => this.saveSettings());
    this.elements.relaunchActive.addEventListener('change', () => this.saveSettings());
    
    // Debounced inputs
    this.elements.relaunchHours.addEventListener('input', () => this.debouncedSave('hours'));
    this.elements.relaunchPrompt.addEventListener('input', () => this.debouncedSave('prompt'));
    
    // Refresh button
    this.elements.refreshStats.addEventListener('click', () => this.refreshStatistics());
    
    // Keyboard shortcuts
    document.addEventListener('keydown', (e) => this.handleKeyboardShortcuts(e));
  }

  // Handle keyboard shortcuts
  handleKeyboardShortcuts(event) {
    if (event.ctrlKey || event.metaKey) {
      switch (event.key) {
        case 'r':
          event.preventDefault();
          this.refreshStatistics();
          break;
        case 's':
          event.preventDefault();
          this.saveSettings();
          break;
      }
    }
  }

  // Show loading overlay
  showLoading() {
    this.elements.loadingOverlay.classList.remove('hidden');
  }

  // Hide loading overlay
  hideLoading() {
    setTimeout(() => {
      this.elements.loadingOverlay.classList.add('hidden');
    }, 500);
  }

  // Update connection status
  updateConnectionStatus(connected, message = '') {
    this.isConnected = connected;
    const { statusIndicator, statusText } = this.elements;
    
    statusIndicator.className = 'status-indicator';
    
    if (connected) {
      statusIndicator.classList.add('connected');
      statusText.textContent = message || 'Connecté';
      this.updateSaveStatus('success', 'Connecté au serveur');
    } else {
      statusIndicator.classList.add('error');
      statusText.textContent = message || 'Déconnecté';
      this.updateSaveStatus('error', 'Serveur hors ligne');
    }
    
    // Enable/disable inputs based on connection
    this.elements.allInputs.forEach(input => {
      input.disabled = !connected;
    });
  }

  // Load data from server
  async loadData() {
    try {
      const [settingsResponse, statsResponse] = await Promise.all([
        this.fetchWithTimeout(`${this.SERVER_URL}/settings`),
        this.fetchWithTimeout(`${this.SERVER_URL}/stats`)
      ]);

      if (settingsResponse.ok && statsResponse.ok) {
        const settings = await settingsResponse.json();
        const stats = await statsResponse.json();
        
        this.populateSettings(settings);
        this.updateStatistics(stats);
        this.updateConnectionStatus(true);
      } else {
        throw new Error('Server response error');
      }
    } catch (error) {
      console.error('Failed to load data:', error);
      this.updateConnectionStatus(false, 'Erreur de connexion');
      this.updateStatistics(null);
    } finally {
      this.hideLoading();
    }
  }

  // Fetch with timeout
  fetchWithTimeout(url, options = {}, timeout = 5000) {
    return Promise.race([
      fetch(url, options),
      new Promise((_, reject) =>
        setTimeout(() => reject(new Error('Request timeout')), timeout)
      )
    ]);
  }

  // Populate settings in the UI
  populateSettings(settings) {
    this.elements.toggleActive.checked = !!settings.isActive;
    this.elements.relaunchActive.checked = !!settings.relaunchActive;
    this.elements.relaunchHours.value = settings.relaunchHours || 48;
    this.elements.relaunchPrompt.value = settings.relaunchPrompt || '';
  }

  // Update statistics display
  updateStatistics(stats) {
    if (stats) {
      this.elements.totalConversations.textContent = stats.totalConversations || 0;
      this.elements.totalMessagesSent.textContent = stats.totalMessagesSent || 0;
      this.updateConversationsList(stats.conversationsDetail || []);
    } else {
      this.elements.totalConversations.textContent = 'N/A';
      this.elements.totalMessagesSent.textContent = 'N/A';
      this.updateConversationsList([]);
    }
  }

  // Update conversations list
  updateConversationsList(conversations) {
    const container = this.elements.conversationStatsList;
    
    if (!conversations.length) {
      container.innerHTML = '<div class="no-conversations">Aucune conversation pour le moment</div>';
      return;
    }

    container.innerHTML = conversations
      .map(convo => `
        <div class="conversation-item">
          <span class="conversation-name" title="${this.escapeHtml(convo.contactName)}">
            ${this.escapeHtml(convo.contactName)}
          </span>
          <span class="conversation-count">${convo.messagesSent}</span>
        </div>
      `)
      .join('');
  }

  // Escape HTML to prevent XSS
  escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  // Save settings to server
  async saveSettings() {
    if (!this.isConnected) {
      this.showToast('Impossible de sauvegarder : serveur déconnecté', 'error');
      return;
    }

    const settings = {
      isActive: this.elements.toggleActive.checked,
      relaunchActive: this.elements.relaunchActive.checked,
      relaunchHours: parseInt(this.elements.relaunchHours.value, 10) || 48,
      relaunchPrompt: this.elements.relaunchPrompt.value.trim()
    };

    try {
      this.updateSaveStatus('warning', 'Sauvegarde...');
      
      const response = await this.fetchWithTimeout(`${this.SERVER_URL}/settings`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(settings)
      });

      if (response.ok) {
        const data = await response.json();
        if (data.status === 'ok') {
          this.updateSaveStatus('success', 'Paramètres sauvegardés');
          this.showToast('Paramètres sauvegardés avec succès', 'success');
        } else {
          throw new Error('Save failed');
        }
      } else {
        throw new Error('Server error');
      }
    } catch (error) {
      console.error('Failed to save settings:', error);
      this.updateSaveStatus('error', 'Erreur de sauvegarde');
      this.showToast('Erreur lors de la sauvegarde', 'error');
    }
  }

  // Debounced save for input fields
  debouncedSave(type) {
    clearTimeout(this.debounceTimers[type]);
    this.debounceTimers[type] = setTimeout(() => {
      this.saveSettings();
    }, 800);
  }

  // Refresh statistics
  async refreshStatistics() {
    const refreshBtn = this.elements.refreshStats;
    const icon = refreshBtn.querySelector('i');
    
    // Add spinning animation
    icon.style.animation = 'spin 1s linear infinite';
    refreshBtn.disabled = true;

    try {
      const response = await this.fetchWithTimeout(`${this.SERVER_URL}/stats`);
      if (response.ok) {
        const stats = await response.json();
        this.updateStatistics(stats);
        this.showToast('Statistiques actualisées', 'success');
      } else {
        throw new Error('Failed to fetch stats');
      }
    } catch (error) {
      console.error('Failed to refresh stats:', error);
      this.showToast('Erreur lors de l\'actualisation', 'error');
    } finally {
      // Remove spinning animation
      setTimeout(() => {
        icon.style.animation = '';
        refreshBtn.disabled = false;
      }, 500);
    }
  }

  // Update save status
  updateSaveStatus(type, message) {
    const statusElement = this.elements.saveStatus;
    const dot = statusElement.querySelector('.status-dot');
    const messageElement = statusElement.querySelector('.status-message');
    
    // Reset classes
    dot.className = 'fas fa-circle status-dot';
    
    // Add appropriate class
    if (type === 'error') {
      dot.classList.add('error');
    } else if (type === 'warning') {
      dot.classList.add('warning');
    }
    
    messageElement.textContent = message;
    
    // Auto-hide success messages
    if (type === 'success') {
      setTimeout(() => {
        if (messageElement.textContent === message) {
          messageElement.textContent = 'Prêt';
          dot.className = 'fas fa-circle status-dot';
        }
      }, 3000);
    }
  }

  // Show toast notification
  showToast(message, type = 'info', duration = 3000) {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
      <div style="display: flex; align-items: center; gap: 8px;">
        <i class="fas fa-${this.getToastIcon(type)}"></i>
        <span>${this.escapeHtml(message)}</span>
      </div>
    `;
    
    this.elements.toastContainer.appendChild(toast);
    
    // Auto-remove toast
    setTimeout(() => {
      toast.classList.add('removing');
      setTimeout(() => {
        if (toast.parentNode) {
          toast.parentNode.removeChild(toast);
        }
      }, 250);
    }, duration);
  }

  // Get appropriate icon for toast type
  getToastIcon(type) {
    const icons = {
      success: 'check-circle',
      error: 'exclamation-circle',
      warning: 'exclamation-triangle',
      info: 'info-circle'
    };
    return icons[type] || icons.info;
  }

  // Start connection monitoring
  startConnectionMonitoring() {
    setInterval(() => {
      this.checkConnection();
    }, 10000); // Check every 10 seconds
  }

  // Check server connection
  async checkConnection() {
    try {
      const response = await this.fetchWithTimeout(`${this.SERVER_URL}/settings`, {}, 3000);
      if (response.ok && !this.isConnected) {
        this.updateConnectionStatus(true);
        this.loadData(); // Reload data when reconnected
      }
    } catch (error) {
      if (this.isConnected) {
        this.updateConnectionStatus(false);
      }
    }
  }
}

// Initialize the popup when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
  new WhatsLLaMAPopup();
});

// Add some utility functions for enhanced UX
document.addEventListener('visibilitychange', () => {
  if (!document.hidden) {
    // Refresh data when popup becomes visible
    const popup = window.whatsLLaMAPopup;
    if (popup) {
      popup.checkConnection();
    }
  }
});

// Handle popup resize
window.addEventListener('resize', () => {
  // Adjust layout if needed
  document.body.style.height = 'auto';
});

// Export for global access
window.WhatsLLaMAPopup = WhatsLLaMAPopup;

