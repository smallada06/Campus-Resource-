/**
 * Campus Resource Hub - Main JavaScript
 * 
 * This file contains the main JavaScript functionality for the Campus Resource Hub application.
 * Includes common utilities, event handlers, and interactive features.
 * 
 * Author: AiDD 2025
 * Date: October 28, 2025
 */

// Global CRH (Campus Resource Hub) namespace
window.CRH = window.CRH || {};

// Configuration
CRH.config = {
    apiBaseUrl: '/api',
    csrfToken: document.querySelector('meta[name="csrf-token"]')?.getAttribute('content'),
    toastDuration: 5000,
    animationDuration: 300
};

// Utility functions
CRH.utils = {
    /**
     * Show a toast notification
     * @param {string} message - The message to display
     * @param {string} type - The type of toast (success, error, warning, info)
     * @param {number} duration - Duration in milliseconds
     */
    showToast: function(message, type = 'info', duration = CRH.config.toastDuration) {
        // Create toast container if it doesn't exist
        let toastContainer = document.getElementById('toast-container');
        if (!toastContainer) {
            toastContainer = document.createElement('div');
            toastContainer.id = 'toast-container';
            toastContainer.className = 'toast-container position-fixed top-0 end-0 p-3';
            toastContainer.style.zIndex = '1080';
            document.body.appendChild(toastContainer);
        }

        // Create toast element
        const toastId = 'toast-' + Date.now();
        const toastHtml = `
            <div id="${toastId}" class="toast align-items-center text-bg-${type} border-0" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="d-flex">
                    <div class="toast-body">
                        ${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
                </div>
            </div>
        `;

        toastContainer.insertAdjacentHTML('beforeend', toastHtml);
        
        // Initialize and show toast
        const toastElement = document.getElementById(toastId);
        const toast = new bootstrap.Toast(toastElement, {
            autohide: true,
            delay: duration
        });
        
        toast.show();

        // Remove toast element after it's hidden
        toastElement.addEventListener('hidden.bs.toast', function() {
            this.remove();
        });
    },

    /**
     * Show loading state on a button
     * @param {HTMLElement} button - The button element
     * @param {string} loadingText - Text to show while loading
     */
    showButtonLoading: function(button, loadingText = 'Loading...') {
        if (!button) return;
        
        button.dataset.originalText = button.innerHTML;
        button.innerHTML = `
            <span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
            ${loadingText}
        `;
        button.disabled = true;
    },

    /**
     * Hide loading state on a button
     * @param {HTMLElement} button - The button element
     */
    hideButtonLoading: function(button) {
        if (!button || !button.dataset.originalText) return;
        
        button.innerHTML = button.dataset.originalText;
        button.disabled = false;
        delete button.dataset.originalText;
    },

    /**
     * Format date for display
     * @param {Date|string} date - Date to format
     * @param {Object} options - Intl.DateTimeFormat options
     * @returns {string} Formatted date string
     */
    formatDate: function(date, options = {}) {
        const defaultOptions = {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        };
        
        const formatOptions = { ...defaultOptions, ...options };
        const dateObj = typeof date === 'string' ? new Date(date) : date;
        
        return new Intl.DateTimeFormat('en-US', formatOptions).format(dateObj);
    },

    /**
     * Debounce function calls
     * @param {Function} func - Function to debounce
     * @param {number} wait - Wait time in milliseconds
     * @returns {Function} Debounced function
     */
    debounce: function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },

    /**
     * Make API request with CSRF token
     * @param {string} url - Request URL
     * @param {Object} options - Fetch options
     * @returns {Promise} Fetch promise
     */
    apiRequest: function(url, options = {}) {
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
            }
        };

        // Add CSRF token if available
        if (CRH.config.csrfToken) {
            defaultOptions.headers['X-CSRFToken'] = CRH.config.csrfToken;
        }

        const finalOptions = {
            ...defaultOptions,
            ...options,
            headers: {
                ...defaultOptions.headers,
                ...options.headers
            }
        };

        return fetch(url, finalOptions);
    }
};

// Feature modules
CRH.features = {
    /**
     * Search functionality
     */
    search: {
        init: function() {
            const searchForm = document.querySelector('.search-form form');
            if (!searchForm) return;

            // Auto-complete search
            const searchInput = searchForm.querySelector('input[name="q"]');
            if (searchInput) {
                const debouncedSearch = CRH.utils.debounce(this.performSearch, 300);
                searchInput.addEventListener('input', debouncedSearch);
            }

            // Filter changes
            const filterSelects = searchForm.querySelectorAll('select');
            filterSelects.forEach(select => {
                select.addEventListener('change', () => {
                    // Optional: Auto-submit on filter change
                    // searchForm.submit();
                });
            });
        },

        performSearch: function(event) {
            const query = event.target.value.trim();
            if (query.length < 2) return;

            // TODO: Implement real-time search suggestions
            console.log('Searching for:', query);
        }
    },

    /**
     * Booking functionality
     */
    booking: {
        init: function() {
            this.initDateTimePickers();
            this.initAvailabilityCheck();
            this.initBookingForm();
        },

        initDateTimePickers: function() {
            // TODO: Initialize date/time pickers
            const dateInputs = document.querySelectorAll('input[type="datetime-local"]');
            dateInputs.forEach(input => {
                input.addEventListener('change', this.checkAvailability.bind(this));
            });
        },

        initAvailabilityCheck: function() {
            const resourceId = document.querySelector('[data-resource-id]')?.dataset.resourceId;
            if (!resourceId) return;

            // TODO: Implement real-time availability checking
        },

        initBookingForm: function() {
            const bookingForm = document.querySelector('#booking-form');
            if (!bookingForm) return;

            bookingForm.addEventListener('submit', this.handleBookingSubmit.bind(this));
        },

        checkAvailability: function() {
            const startInput = document.querySelector('input[name="start_datetime"]');
            const endInput = document.querySelector('input[name="end_datetime"]');
            const resourceId = document.querySelector('[data-resource-id]')?.dataset.resourceId;

            if (!startInput || !endInput || !resourceId) return;

            const start = startInput.value;
            const end = endInput.value;

            if (!start || !end) return;

            // Check availability via API
            const url = `/resources/api/availability/${resourceId}?start=${start}&end=${end}`;
            
            CRH.utils.apiRequest(url)
                .then(response => response.json())
                .then(data => {
                    this.updateAvailabilityUI(data.available);
                })
                .catch(error => {
                    console.error('Availability check failed:', error);
                });
        },

        updateAvailabilityUI: function(isAvailable) {
            const availabilityIndicator = document.querySelector('#availability-indicator');
            if (!availabilityIndicator) return;

            if (isAvailable) {
                availabilityIndicator.innerHTML = `
                    <div class="alert alert-success">
                        <i class="bi bi-check-circle"></i> Resource is available for selected time
                    </div>
                `;
            } else {
                availabilityIndicator.innerHTML = `
                    <div class="alert alert-danger">
                        <i class="bi bi-exclamation-triangle"></i> Resource is not available for selected time
                    </div>
                `;
            }
        },

        handleBookingSubmit: function(event) {
            event.preventDefault();
            
            const submitButton = event.target.querySelector('button[type="submit"]');
            CRH.utils.showButtonLoading(submitButton, 'Creating Booking...');

            // TODO: Implement booking submission
            setTimeout(() => {
                CRH.utils.hideButtonLoading(submitButton);
                CRH.utils.showToast('Booking functionality will be implemented soon!', 'info');
            }, 2000);
        }
    },

    /**
     * AI Chat functionality
     */
    aiChat: {
        init: function() {
            const chatContainer = document.querySelector('#ai-chat-container');
            if (!chatContainer) return;

            this.initChatInterface();
        },

        initChatInterface: function() {
            const chatForm = document.querySelector('#ai-chat-form');
            const chatInput = document.querySelector('#ai-chat-input');
            const chatMessages = document.querySelector('#ai-chat-messages');

            if (!chatForm || !chatInput || !chatMessages) return;

            chatForm.addEventListener('submit', (event) => {
                event.preventDefault();
                this.sendMessage(chatInput.value, chatMessages);
                chatInput.value = '';
            });
        },

        sendMessage: function(message, chatContainer) {
            if (!message.trim()) return;

            // Add user message to chat
            this.addMessage(message, 'user', chatContainer);

            // Show typing indicator
            const typingId = this.showTypingIndicator(chatContainer);

            // Send message to AI endpoint
            CRH.utils.apiRequest('/ai/api/chat', {
                method: 'POST',
                body: JSON.stringify({ message: message })
            })
            .then(response => response.json())
            .then(data => {
                this.hideTypingIndicator(typingId);
                this.addMessage(data.message, 'ai', chatContainer);
                
                // Add suggestions if available
                if (data.suggestions) {
                    this.addSuggestions(data.suggestions, chatContainer);
                }
            })
            .catch(error => {
                this.hideTypingIndicator(typingId);
                this.addMessage('Sorry, I encountered an error. Please try again.', 'ai', chatContainer);
                console.error('AI chat error:', error);
            });
        },

        addMessage: function(message, sender, container) {
            const messageElement = document.createElement('div');
            messageElement.className = `chat-message ${sender}`;
            messageElement.innerHTML = `
                <div class="message-content">${message}</div>
                <div class="message-time">${new Date().toLocaleTimeString()}</div>
            `;
            
            container.appendChild(messageElement);
            container.scrollTop = container.scrollHeight;
        },

        showTypingIndicator: function(container) {
            const typingId = 'typing-' + Date.now();
            const typingElement = document.createElement('div');
            typingElement.id = typingId;
            typingElement.className = 'chat-message ai typing';
            typingElement.innerHTML = `
                <div class="message-content">
                    <span class="typing-dots">
                        <span></span>
                        <span></span>
                        <span></span>
                    </span>
                </div>
            `;
            
            container.appendChild(typingElement);
            container.scrollTop = container.scrollHeight;
            
            return typingId;
        },

        hideTypingIndicator: function(typingId) {
            const typingElement = document.getElementById(typingId);
            if (typingElement) {
                typingElement.remove();
            }
        },

        addSuggestions: function(suggestions, container) {
            const suggestionsElement = document.createElement('div');
            suggestionsElement.className = 'chat-suggestions';
            
            const suggestionButtons = suggestions.map(suggestion => 
                `<button class="btn btn-outline-primary btn-sm me-2 mb-2 suggestion-btn">${suggestion}</button>`
            ).join('');
            
            suggestionsElement.innerHTML = `
                <div class="message-content">
                    <small class="text-muted">Quick suggestions:</small><br>
                    ${suggestionButtons}
                </div>
            `;
            
            container.appendChild(suggestionsElement);
            
            // Add click handlers for suggestions
            suggestionsElement.querySelectorAll('.suggestion-btn').forEach(btn => {
                btn.addEventListener('click', () => {
                    this.sendMessage(btn.textContent, container);
                    suggestionsElement.remove();
                });
            });
            
            container.scrollTop = container.scrollHeight;
        }
    },

    /**
     * Theme switcher
     */
    theme: {
        init: function() {
            const themeToggle = document.querySelector('#theme-toggle');
            if (!themeToggle) return;

            // Load saved theme
            const savedTheme = localStorage.getItem('crh-theme') || 'light';
            this.setTheme(savedTheme);

            // Toggle theme on button click
            themeToggle.addEventListener('click', () => {
                const currentTheme = document.documentElement.getAttribute('data-bs-theme');
                const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
                this.setTheme(newTheme);
            });
        },

        setTheme: function(theme) {
            document.documentElement.setAttribute('data-bs-theme', theme);
            localStorage.setItem('crh-theme', theme);
            
            const themeToggle = document.querySelector('#theme-toggle');
            if (themeToggle) {
                const icon = themeToggle.querySelector('i');
                if (icon) {
                    icon.className = theme === 'dark' ? 'bi bi-sun' : 'bi bi-moon';
                }
            }
        }
    }
};

// Initialize application
CRH.init = function() {
    console.log('Campus Resource Hub - Initializing...');

    // Initialize all features
    Object.values(this.features).forEach(feature => {
        if (typeof feature.init === 'function') {
            feature.init();
        }
    });

    // Global event listeners
    this.initGlobalEventListeners();

    // Initialize tooltips and popovers
    this.initBootstrapComponents();

    console.log('Campus Resource Hub - Initialized successfully');
};

// Global event listeners
CRH.initGlobalEventListeners = function() {
    // Handle all form submissions with loading states
    document.addEventListener('submit', function(event) {
        const form = event.target;
        const submitButton = form.querySelector('button[type="submit"]');
        
        if (submitButton && !form.hasAttribute('data-no-loading')) {
            CRH.utils.showButtonLoading(submitButton);
        }
    });

    // Handle navigation with loading states
    document.addEventListener('click', function(event) {
        const link = event.target.closest('a[data-loading]');
        if (link) {
            CRH.utils.showButtonLoading(link, 'Loading...');
        }
    });

    // Auto-dismiss alerts
    document.addEventListener('DOMContentLoaded', function() {
        const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
        alerts.forEach(alert => {
            if (!alert.querySelector('.btn-close')) {
                setTimeout(() => {
                    alert.style.opacity = '0';
                    setTimeout(() => alert.remove(), 300);
                }, 5000);
            }
        });
    });
};

// Initialize Bootstrap components
CRH.initBootstrapComponents = function() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Initialize modals with focus management
    const modalElements = document.querySelectorAll('.modal');
    modalElements.forEach(modalElement => {
        modalElement.addEventListener('shown.bs.modal', function() {
            const firstInput = this.querySelector('input, select, textarea');
            if (firstInput) {
                firstInput.focus();
            }
        });
    });
};

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    CRH.init();
});

// Handle page visibility changes
document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        console.log('Page hidden - pausing real-time updates');
    } else {
        console.log('Page visible - resuming real-time updates');
    }
});

// Export CRH to global scope for console debugging
window.CRH = CRH;
