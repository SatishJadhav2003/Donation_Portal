// Charity Platform - Shared JavaScript Functions

const API_BASE_URL = 'http://127.0.0.1:5000';

// API Helper Functions
async function apiCall(endpoint, method = 'GET', body = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json'
        },
        credentials: 'include'
    };

    if (body) {
        options.body = JSON.stringify(body);
    }

    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
        const data = await response.json();
        return { success: response.ok, status: response.status, data };
    } catch (error) {
        console.error('API Call Error:', error);
        return { success: false, error: 'Connection error' };
    }
}

// Check if user is authenticated
async function isUserLoggedIn() {
    const result = await apiCall('/check-auth');
    return result.success && result.data.logged_in;
}

// Get current user info
async function getCurrentUser() {
    const result = await apiCall('/check-auth');
    if (result.success && result.data.logged_in) {
        return result.data;
    }
    return null;
}

// Redirect to login if not authenticated
async function requireAuth() {
    const loggedIn = await isUserLoggedIn();
    if (!loggedIn) {
        window.location.href = 'login.html';
    }
}

// Format Indian Rupee
function formatRupee(amount) {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR'
    }).format(amount);
}

// Format date
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

// Show error message
function showError(elementId, message) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = '✗ ' + message;
        element.style.display = 'block';
    }
}

// Show success message
function showSuccess(elementId, message) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = '✓ ' + message;
        element.style.display = 'block';
    }
}

// Clear messages
function clearMessages(errorId, successId) {
    if (errorId) {
        const errorEl = document.getElementById(errorId);
        if (errorEl) errorEl.textContent = '';
    }
    if (successId) {
        const successEl = document.getElementById(successId);
        if (successEl) successEl.textContent = '';
    }
}

// Validate email
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// Validate mobile number (Indian format)
function isValidMobile(mobile) {
    return /^\d{10}$/.test(mobile);
}

// LocalStorage helpers
const LocalStorage = {
    set: (key, value) => localStorage.setItem(key, JSON.stringify(value)),
    get: (key) => {
        const item = localStorage.getItem(key);
        return item ? JSON.parse(item) : null;
    },
    remove: (key) => localStorage.removeItem(key),
    clear: () => localStorage.clear()
};

console.log('✓ Charity Platform JavaScript utilities loaded');
