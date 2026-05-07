/**
 * Chat UI Manager
 * Handles all DOM manipulation and UI updates
 */

class ChatUI {
  constructor(config) {
    this.config = config;
    this.currentAiMessage = null;
    this.cacheElements();
  }

  /**
   * Cache DOM elements for better performance
   */
  cacheElements() {
    this.form = document.getElementById('chat-form');
    this.messageInput = document.getElementById('message-input');
    this.chatBox = document.getElementById('chat-box');
    this.typingIndicator = document.getElementById('typing-indicator');
    this.submitButton = document.getElementById('chat_submit');
    this.statusBadge = document.getElementById('socket-status');
  }

  /**
   * Update connection status display
   */
  setStatus(text) {
    if (this.statusBadge) {
      this.statusBadge.textContent = text;
    }
  }

  /**
   * Show typing indicator
   */
  showTyping() {
    if (this.typingIndicator) {
      this.typingIndicator.style.display = 'flex';
    }
    this.disableSubmit(true);
  }

  /**
   * Hide typing indicator
   */
  hideTyping() {
    if (this.typingIndicator) {
      this.typingIndicator.style.display = 'none';
    }
    this.disableSubmit(false);
  }

  /**
   * Enable or disable submit button
   */
  disableSubmit(disabled) {
    if (this.submitButton) {
      this.submitButton.disabled = disabled;
      this.submitButton.style.opacity = disabled ? '0.5' : '1';
      this.submitButton.style.cursor = disabled ? 'not-allowed' : 'pointer';
    }
  }

  /**
   * Get message input value
   */
  getMessageInput() {
    return this.messageInput ? this.messageInput.value.trim() : '';
  }

  /**
   * Clear message input
   */
  clearInput() {
    if (this.messageInput) {
      this.messageInput.value = '';
      this.messageInput.focus();
    }
  }

  /**
   * Append user message to chat
   */
  addUserMessage(text) {
    if (!this.chatBox) return;

    const messageEl = document.createElement('div');
    messageEl.className = 'message user-message';
    messageEl.innerHTML = `
      <div class="message-header">
        <i data-lucide="user"></i>
        <span>You</span>
      </div>
      <div></div>
    `;
    messageEl.querySelector('div:last-child').textContent = text;
    this.chatBox.appendChild(messageEl);
    if (typeof window.renderLucideIcons === 'function') {
      window.renderLucideIcons();
    }
    this.scrollToBottom();
  }

  /**
   * Create AI response container
   */
  createAiMessageContainer() {
    if (!this.chatBox) return null;

    this.currentAiMessage = document.createElement('div');
    this.currentAiMessage.className = 'message ai-response';
    this.currentAiMessage.innerHTML = `
      <div class="message-header">
        <i data-lucide="bot"></i>
        <span>Zaiwa</span>
      </div>
      <div class="markdown-content"></div>
    `;
    this.chatBox.appendChild(this.currentAiMessage);
    if (typeof window.renderLucideIcons === 'function') {
      window.renderLucideIcons();
    }
    this.scrollToBottom();
    return this.currentAiMessage;
  }

  /**
   * Update current AI message content
   */
  updateAiMessage(content) {
    if (!this.currentAiMessage) {
      this.createAiMessageContainer();
    }
    if (this.currentAiMessage) {
      const contentEl = this.currentAiMessage.querySelector('.markdown-content');
      if (contentEl) {
        contentEl.innerHTML = content;
      }
      this.scrollToBottom();
    }
  }

  /**
   * Finalize AI message
   */
  finalizeAiMessage() {
    this.currentAiMessage = null;
    this.hideTyping();
  }

  /**
   * Auto-scroll to bottom of chat
   */
  scrollToBottom() {
    if (this.chatBox) {
      this.chatBox.scrollTop = this.chatBox.scrollHeight;
    }
  }

  /**
   * Get form element
   */
  getForm() {
    return this.form;
  }

  /**
   * Get submit button element
   */
  getSubmitButton() {
    return this.submitButton;
  }

  /**
   * Get message input element
   */
  getInputField() {
    return this.messageInput;
  }
}
