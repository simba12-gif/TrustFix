/**
 * TrustFix Authentication & Data System
 * Connects to the Flask API for all database operations.
 */

const API_BASE_URL = 'http://localhost:5000/api';

const TRUSTFIX_CATEGORIES = [
    "Plumbing",
    "Electrical",
    "Cleaning",
    "Carpentry",
    "Gardening",
    "Cooking",
    "Car Wash"
];

// Private in-memory state
let _currentUser = null;
let _initPromise = null;
const _listeners = [];

const TrustFixAuth = {
    async init() {
        if (_initPromise) return _initPromise;

        _initPromise = (async () => {
            // 1. Load areas
            try {
                const response = await this._fetch('/areas');
                if (response.ok) {
                    window.TRUSTFIX_AREAS = await response.json();
                }
            } catch (e) {
                console.error("Failed to load areas:", e);
            }
            
            // 2. Check session with backend
            try {
                const response = await this._fetch('/check-session');
                if (response.ok) {
                    _currentUser = await response.json();
                } else {
                    _currentUser = null;
                }
            } catch (e) {
                _currentUser = null;
            }

            this.updateUI();
            this.checkAuth();
            return _currentUser;
        })();

        return _initPromise;
    },

    // A helper for pages to wait until auth system is fully initialized
    async onReady() {
        if (!_initPromise) this.init();
        return _initPromise;
    },

    // Centralized fetch helper to include credentials
    async _fetch(endpoint, options = {}) {
        const url = endpoint.startsWith('http') ? endpoint : `${API_BASE_URL}${endpoint}`;
        const defaultOptions = {
            credentials: 'include',
            headers: { 'Content-Type': 'application/json' }
        };
        return fetch(url, { ...defaultOptions, ...options, headers: { ...defaultOptions.headers, ...options.headers } });
    },

    async signup(fullName, email, password, role, area, primaryService = null, phone = '') {
        const response = await this._fetch('/signup', {
            method: 'POST',
            body: JSON.stringify({ fullName, email, password, role, area, primaryService, phone })
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || 'Signup failed');
        return result;
    },

    async login(email, password) {
        const response = await this._fetch('/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });
        const user = await response.json();
        if (!response.ok) throw new Error(user.error || 'Login failed');
        
        _currentUser = user;
        return user;
    },

    async logout() {
        await this._fetch('/logout', { method: 'POST' });
        _currentUser = null;
        window.location.href = 'index.html';
    },

    getCurrentUser() {
        if (!_currentUser) return null;
        const user = { ..._currentUser };
        user.name = user.name || user.fullName;
        return user;
    },

    // --- BOOKINGS ---
    async getCustomerBookings(userId) {
        const response = await this._fetch(`/bookings/customer/${userId}`);
        return await response.json();
    },

    async getProviderBookings(providerId) {
        const response = await this._fetch(`/bookings/provider/${providerId}`);
        return await response.json();
    },

    async addBooking(bookingData) {
        const response = await this._fetch('/bookings', {
            method: 'POST',
            body: JSON.stringify(bookingData)
        });
        return await response.json();
    },

    async updateBookingStatus(id, status) {
        const response = await this._fetch(`/bookings/${id}/status`, {
            method: 'PUT',
            body: JSON.stringify({ status })
        });
        const result = await response.json();
        if (result.success) await this.refreshSession();
        return result;
    },

    // --- SERVICES ---
    async getFilteredProviders(areaId, category) {
        const response = await this._fetch(`/providers?area_id=${areaId}&category=${category}`);
        return await response.json();
    },

    async addService(serviceData) {
        const response = await this._fetch('/services', {
            method: 'POST',
            body: JSON.stringify(serviceData)
        });
        const result = await response.json();
        if (result.success) await this.refreshSession();
        return result;
    },
    
    async editService(id, serviceData) {
        const response = await this._fetch(`/services/${id}`, {
            method: 'PUT',
            body: JSON.stringify(serviceData)
        });
        const result = await response.json();
        if (result.success) await this.refreshSession();
        return result;
    },

    async deleteService(id) {
        const response = await this._fetch(`/services/${id}`, {
            method: 'DELETE'
        });
        const result = await response.json();
        if (result.success) await this.refreshSession();
        return result;
    },

    // --- REVIEWS, COMPLAINTS & PAYMENTS ---
    async addReview(reviewData) {
        const response = await this._fetch('/reviews', {
            method: 'POST',
            body: JSON.stringify(reviewData)
        });
        const result = await response.json();
        if (result.success) await this.refreshSession();
        return result;
    },

    async addComplaint(complaintData) {
        const response = await this._fetch('/complaints', {
            method: 'POST',
            body: JSON.stringify(complaintData)
        });
        const result = await response.json();
        if (result.success) await this.refreshSession();
        return result;
    },

    async getUserProfile(userId) {
        const response = await this._fetch(`/user/${userId}`);
        const user = await response.json();
        if (!response.ok) throw new Error(user.error || 'Failed to fetch profile');
        return user;
    },

    async refreshSession() {
        try {
            const response = await this._fetch('/check-session');
            if (response.ok) {
                _currentUser = await response.json();
            } else {
                _currentUser = null;
            }
            this.updateUI();
            this._broadcastChange();
            return _currentUser;
        } catch (e) {
            console.error("Session refresh failed:", e);
            return _currentUser;
        }
    },

    onChange(callback) {
        _listeners.push(callback);
    },

    _broadcastChange() {
        _listeners.forEach(cb => cb(_currentUser));
    },

    async getPaymentStatus(bookingId) {
        const response = await this._fetch(`/payments/${bookingId}`);
        return await response.json();
    },

    async processPayment(paymentData) {
        const response = await this._fetch('/payments', {
            method: 'POST',
            body: JSON.stringify(paymentData)
        });
        return await response.json();
    },

    async updateUserArea(areaId) {
        const user = this.getCurrentUser();
        if (!user) return;

        const response = await this._fetch('/user/update-area', {
            method: 'PUT',
            body: JSON.stringify({ user_id: user.user_id, area_id: areaId })
        });
        const result = await response.json();
        
        if (result.success) {
            await this.refreshSession();
            TrustFixUI.toast(`Location updated to ${_currentUser.area_name}`);
            if (window.location.pathname.includes('dashboard.html')) {
                window.location.reload();
            }
        }
    },

    redirectByRole(role) {
        if (!role) { window.location.href = 'index.html'; return; }
        const map = { admin: 'admin-dashboard.html', provider: 'provider-dashboard.html', customer: 'customer-dashboard.html' };
        const target = map[role.toLowerCase()] || 'customer-dashboard.html';
        window.location.href = target;
    },

    async checkAuth() {
        // If we are on a dashboard, we must have a user
        const path = window.location.pathname;
        const isDashboard = path.includes('dashboard.html');
        if (!isDashboard) return;

        // Ensure we wait for init if it hasn't finished
        if (!_initPromise) await this.init();
        else await _initPromise;

        const user = this.getCurrentUser();
        if (!user) {
            window.location.href = 'login.html';
        }
    },

    requireAuth(action = 'perform this action') {
        if (!this.getCurrentUser()) {
            window.location.href = `login.html?returnUrl=${encodeURIComponent(window.location.href)}`;
            return false;
        }
        return true;
    },

    async updateUI() {
        const user = this.getCurrentUser();
        const authNavs = document.querySelectorAll('.auth-nav, #authNav');
        authNavs.forEach(async (nav) => {
            if (user) {
                if (!window.TRUSTFIX_AREAS) {
                    const response = await this._fetch('/areas');
                    window.TRUSTFIX_AREAS = await response.json();
                }
                
                const areaOptions = window.TRUSTFIX_AREAS.map(a => `<option value="${a.area_id}" ${a.name === user.area_name ? 'selected' : ''}>${a.name}</option>`).join('');
                const displayName = user.name ? user.name.split(' ')[0] : 'User';
                
                nav.innerHTML = `
                    <div class="nav-user-dropdown">
                        <div class="nav-user-name">
                            <span class="material-symbols-outlined" style="font-size:20px;">account_circle</span>
                            <div class="hidden md:flex flex-col items-start leading-tight">
                                <span class="font-bold">Hi, ${displayName}</span>
                                <span class="text-[10px] opacity-70 uppercase tracking-tighter">📍 ${user.area_name}</span>
                            </div>
                        </div>
                        <div class="dropdown-content">
                            <div class="dropdown-header">
                                <strong>${user.name}</strong>
                                <span>${user.role}</span>
                            </div>
                            <hr>
                            <div class="dropdown-area-select">
                                <label>📍 Current Location</label>
                                <select onchange="TrustFixAuth.updateUserArea(this.value)" style="width:100%;">${areaOptions}</select>
                            </div>
                            <hr>
                            <button onclick="TrustFixAuth.redirectByRole('${user.role}')" class="flex items-center gap-2">
                                <span class="material-symbols-outlined text-[18px]">dashboard</span> Dashboard
                            </button>
                            <button onclick="TrustFixAuth.logout()" class="logout-btn flex items-center gap-2">
                                <span class="material-symbols-outlined text-[18px]">logout</span> Logout
                            </button>
                        </div>
                    </div>`;
            } else {
                // Ensure we don't break existing layouts by using flex
                nav.innerHTML = `
                    <div class="flex items-center gap-4">
                        <a href="login.html" class="text-on-surface hover:text-primary transition-colors text-label-md font-label-md px-4 py-2 inline-block">Login</a>
                        <a href="signup.html" class="bg-primary-container text-on-primary-container px-6 py-2 rounded-full font-label-md hover:scale-[1.02] transition-transform duration-200 active:scale-[0.98] inline-block">Get Started</a>
                    </div>
                `;
            }
        });
    }
};

const TrustFixUI = {
    toast(message, type = 'success') {
        const toast = document.createElement('div');
        toast.className = `toast toast-${type}`;
        toast.innerHTML = `<span class="toast-msg">${message}</span>`;
        document.body.appendChild(toast);
        setTimeout(() => toast.classList.add('show'), 100);
        setTimeout(() => { toast.classList.remove('show'); setTimeout(() => toast.remove(), 300); }, 3000);
    },
    setLoading(btn, isLoading, originalText = 'Submit') {
        if (isLoading) {
            btn.disabled = true;
            btn.dataset.original = btn.innerHTML;
            btn.innerHTML = '<span class="spinner"></span> Loading...';
        } else {
            btn.disabled = false;
            btn.innerHTML = btn.dataset.original || originalText;
        }
    }
};

const style = document.createElement('style');
style.textContent = `
    .toast { position: fixed; bottom: 30px; right: 30px; padding: 16px 24px; border-radius: 8px; color: #fff; font-weight: 500; transform: translateY(100px); opacity: 0; transition: all 0.3s ease; z-index: 9999; box-shadow: 0 10px 25px rgba(0,0,0,0.2); }
    .toast.show { transform: translateY(0); opacity: 1; }
    .toast-success { background: #10b981; }
    .toast-error { background: #ef4444; }
    .spinner { display: inline-block; width: 14px; height: 14px; border: 2px solid rgba(255,255,255,0.3); border-radius: 50%; border-top-color: #fff; animation: spin 0.8s linear infinite; margin-right: 8px; }
    @keyframes spin { to { transform: rotate(360deg); } }

    .nav-user-dropdown { position: relative; cursor: pointer; padding: 10px 0; margin: -10px 0; }
    .nav-user-name { font-weight: 600; font-size: 0.9rem; color: var(--text-dark); display: flex; align-items: center; gap: 4px; padding: 4px 8px; border-radius: 8px; transition: background 0.2s; }
    .nav-user-dropdown:hover .nav-user-name { background: rgba(0,0,0,0.05); }
    .dropdown-content { 
        position: absolute; top: 100%; right: 0; background: #fff; min-width: 240px; 
        box-shadow: 0 20px 40px rgba(0,0,0,0.12); border-radius: 16px; padding: 16px; 
        display: none; flex-direction: column; gap: 10px; z-index: 1000; margin-top: 8px;
        border: 1px solid rgba(0,0,0,0.06);
        animation: dropFade 0.2s ease-out;
    }
    /* Bridge to prevent closing when moving mouse to dropdown */
    .dropdown-content::before {
        content: '';
        position: absolute;
        top: -15px;
        left: 0;
        right: 0;
        height: 15px;
        background: transparent;
    }
    @keyframes dropFade {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .nav-user-dropdown:hover .dropdown-content { display: flex; }
    .dropdown-header { display: flex; flex-direction: column; padding: 4px 8px; }
    .dropdown-header strong { font-size: 0.9rem; color: #1a1400; }
    .dropdown-header span { font-size: 0.7rem; color: #666; text-transform: uppercase; letter-spacing: 0.5px; }
    .dropdown-content hr { border: 0; border-top: 1px solid #eee; margin: 4px 0; }
    .dropdown-content button { 
        text-align: left; padding: 8px; border-radius: 6px; font-size: 0.85rem; 
        color: #444; font-weight: 600; transition: all 0.2s; border: none; background: none; cursor: pointer;
    }
    .dropdown-content button:hover { background: #fff6df; color: #1a1400; }
    .dropdown-content .logout-btn { color: #ef4444; }
    .dropdown-content .logout-btn:hover { background: #fee2e2; }
    .dropdown-area-select { padding: 8px; }
    .dropdown-area-select label { font-size: 0.7rem; font-weight: 800; color: #999; text-transform: uppercase; display: block; margin-bottom: 4px; }
    .dropdown-area-select select { 
        padding: 6px; border-radius: 6px; border: 1px solid #eee; font-size: 0.8rem; 
        background: #f9f9f9; cursor: pointer; outline: none;
    }
`;
document.head.appendChild(style);

TrustFixAuth.init();
