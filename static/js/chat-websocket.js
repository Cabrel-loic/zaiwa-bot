/**
 * Chat WebSocket Manager
 * Handles all WebSocket communication with the chat server
 */

class ChatWebSocket {
  constructor(chatId) {
    this.chatId = chatId;
    this.socket = null;
    this.pendingMessage = null;
    this.listeners = {
      open: [],
      message: [],
      error: [],
      close: [],
      statusChange: [],
    };
  }

  /**
   * Build WebSocket URL with proper protocol
   */
  getUrl() {
    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    return `${protocol}://${window.location.host}/ws/chat/${this.chatId}/`;
  }

  /**
   * Subscribe to socket events
   */
  on(event, callback) {
    if (this.listeners[event]) {
      this.listeners[event].push(callback);
    }
  }

  /**
   * Emit socket events to all listeners
   */
  emit(event, data) {
    if (this.listeners[event]) {
      this.listeners[event].forEach((callback) => callback(data));
    }
  }

  /**
   * Get current socket status
   */
  getStatus() {
    if (!this.socket) return 'disconnected';
    const states = ['connecting', 'open', 'closing', 'closed'];
    return states[this.socket.readyState] || 'unknown';
  }

  /**
   * Connect to WebSocket server
   */
  connect() {
    // Don't connect if already connecting or connected
    if (
      this.socket &&
      (this.socket.readyState === WebSocket.OPEN ||
        this.socket.readyState === WebSocket.CONNECTING)
    ) {
      return;
    }

    this.socket = new WebSocket(this.getUrl());
    this.emit('statusChange', 'Connecting...');

    this.socket.onopen = () => {
      this.emit('statusChange', 'Online');
      this.emit('open', {});

      // Send any pending message
      if (this.pendingMessage) {
        this.send(this.pendingMessage);
        this.pendingMessage = null;
      }
    };

    this.socket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        this.emit('message', data);
      } catch (err) {
        console.error('Failed to parse WebSocket message:', err);
      }
    };

    this.socket.onerror = () => {
      this.emit('statusChange', 'Error');
      this.emit('error', { message: 'WebSocket connection error' });
    };

    this.socket.onclose = () => {
      this.emit('statusChange', 'Disconnected');
      this.emit('close', {});
    };
  }

  /**
   * Send message to server
   */
  send(message) {
    if (!message || !message.trim()) {
      return false;
    }

    if (!this.socket || this.socket.readyState === WebSocket.CLOSED) {
      this.pendingMessage = message;
      this.connect();
      return false;
    }

    if (this.socket.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify({ message: message.trim() }));
      return true;
    }

    this.pendingMessage = message;
    return false;
  }

  /**
   * Close WebSocket connection
   */
  disconnect() {
    if (this.socket) {
      this.socket.close();
      this.socket = null;
    }
  }
}
