/**
 * Chat Application Main Handler
 * Integrates WebSocket and UI management
 */

class ChatApp {
  constructor(chatId) {
    this.chatId = chatId;
    this.ws = new ChatWebSocket(chatId);
    this.ui = new ChatUI({ chatId });
    this.connectionToastId = null;
    this.hasConnected = false;
    this.init();
  }

  /**
   * Initialize the chat application
   */
  init() {
    this.setupWebSocketListeners();
    this.setupFormListeners();
    this.ws.connect();
  }

  /**
   * Setup WebSocket event listeners
   */
  setupWebSocketListeners() {
    // Handle status changes
    this.ws.on('statusChange', (status) => {
      this.ui.setStatus(status);
      this.handleStatusToast(status);
    });

    // Handle incoming messages
    this.ws.on('message', (data) => {
      this.handleMessage(data);
    });

    // Handle connection errors
    this.ws.on('error', (error) => {
      console.error('WebSocket error:', error);
      if (window.appToast) {
        window.appToast.error(error?.message || 'WebSocket connection error');
      }
      this.ui.hideTyping();
    });

    // Handle disconnection
    this.ws.on('close', () => {
      console.log('WebSocket disconnected');
      this.ui.hideTyping();
      this.ui.finalizeAiMessage();
      if (this.hasConnected && window.appToast) {
        window.appToast.info('Connection closed.');
      }
    });
  }

  handleStatusToast(status) {
    if (!window.appToast) {
      return;
    }

    if (status === 'Connecting...') {
      if (!this.connectionToastId) {
        this.connectionToastId = window.appToast.loading('Connecting to chat...');
      }
      return;
    }

    if (status === 'Online') {
      if (this.connectionToastId) {
        window.appToast.dismiss(this.connectionToastId);
        this.connectionToastId = null;
      }
      if (!this.hasConnected) {
        window.appToast.success('Connected to chat.');
      }
      this.hasConnected = true;
      return;
    }

    if (status === 'Error') {
      if (this.connectionToastId) {
        window.appToast.dismiss(this.connectionToastId);
        this.connectionToastId = null;
      }
      window.appToast.error('Unable to connect to chat.');
      return;
    }

    if (status === 'Disconnected' && this.connectionToastId) {
      window.appToast.dismiss(this.connectionToastId);
      this.connectionToastId = null;
    }
  }

  /**
   * Setup form event listeners
   */
  setupFormListeners() {
    const form = this.ui.getForm();
    if (form) {
      form.addEventListener('submit', (e) => {
        e.preventDefault();
        this.handleSubmit();
      });
    }

    // Optional: Allow Shift+Enter for new line, Enter to send
    const inputField = this.ui.getInputField();
    if (inputField) {
      inputField.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
          e.preventDefault();
          this.handleSubmit();
        }
      });
    }
  }

  /**
   * Handle form submission
   */
  handleSubmit() {
    const message = this.ui.getMessageInput();
    if (!message) {
      return;
    }

    // Add user message to UI
    this.ui.addUserMessage(message);
    this.ui.clearInput();

    // Reset AI message state
    this.ui.showTyping();

    // Send via WebSocket
    if (!this.ws.send(message)) {
      // Message will be sent when connection opens
      console.log('Message queued, waiting for connection...');
      if (window.appToast) {
        window.appToast.info('Message queued while reconnecting...');
      }
    }
  }

  /**
   * Handle incoming WebSocket message
   */
  handleMessage(data) {
    try {
      if (data.sender === 'ai') {
        // AI is starting to respond
        this.ui.showTyping();
        if (!this.ui.currentAiMessage) {
          this.ui.createAiMessageContainer();
        }
        // Update with parsed markdown if available
        this.ui.updateAiMessage(data.message || '');
      } else if (data.event === 'ai_response_complete' || data.close) {
        // AI finished responding - hide typing indicator and close current stream
        this.ui.finalizeAiMessage();
      }
    } catch (err) {
      console.error('Error handling message:', err);
    }
  }

  /**
   * Cleanup (for page unload)
   */
  destroy() {
    this.ws.disconnect();
  }
}

// Initialize on DOM ready
document.addEventListener('DOMContentLoaded', () => {
  const chatId = document.querySelector('[data-chat-id]')?.dataset.chatId;
  if (chatId) {
    window.chatApp = new ChatApp(chatId);
  }
});

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
  if (window.chatApp) {
    window.chatApp.destroy();
  }
});
