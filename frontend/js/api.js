const API_URL = 'http://localhost:5000/api/v1';

class ApiService {
    static get token() {
        return localStorage.getItem('access_token');
    }

    static set token(value) {
        localStorage.setItem('access_token', value);
    }

    static get refreshToken() {
        return localStorage.getItem('refresh_token');
    }

    static async request(endpoint, options = {}) {
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        const config = {
            ...options,
            headers
        };

        try {
            const response = await fetch(`${API_URL}${endpoint}`, config);
            
            if (response.status === 401 && this.refreshToken) {
                // Try to refresh token
                const refreshRes = await fetch(`${API_URL}/auth/refresh`, {
                    method: 'POST',
                    headers: { 'Authorization': `Bearer ${this.refreshToken}` }
                });
                
                if (refreshRes.ok) {
                    const data = await refreshRes.json();
                    this.token = data.access_token;
                    // Retry original request
                    headers['Authorization'] = `Bearer ${this.token}`;
                    config.headers = headers;
                    const retryResponse = await fetch(`${API_URL}${endpoint}`, config);
                    return this.handleResponse(retryResponse);
                } else {
                    this.logout();
                    throw new Error("Session expired");
                }
            }
            
            return this.handleResponse(response);
        } catch (error) {
            console.error("API Error:", error);
            throw error;
        }
    }

    static async handleResponse(response) {
        if (!response.ok) {
            const errData = await response.json().catch(() => ({}));
            throw new Error(errData.error || `HTTP error ${response.status}`);
        }
        // Handle no content
        if (response.status === 204) return null;
        return response.json();
    }

    static logout() {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        localStorage.removeItem('user');
        window.location.href = '/index.html';
    }

    static async login(email, password) {
        const data = await this.request('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });
        this.token = data.access_token;
        localStorage.setItem('refresh_token', data.refresh_token);
        localStorage.setItem('user', JSON.stringify(data.user));
        return data.user;
    }

    static async getMe() {
        return this.request('/auth/me');
    }

    static async getTickets(params = {}) {
        const queryString = new URLSearchParams(params).toString();
        return this.request(`/tickets/?${queryString}`);
    }

    static async getTicket(id) {
        return this.request(`/tickets/${id}`);
    }

    static async getDashboardStats() { return this.request('/dashboard/stats'); }
    static async getChartStatus() { return this.request('/dashboard/charts/status'); }
    static async getChartPriority() { return this.request('/dashboard/charts/priority'); }
    static async getChartTrends() { return this.request('/dashboard/charts/trends'); }
    static async getChartAgentPerf() { return this.request('/dashboard/charts/agent-performance'); }
    static async getChartDeptPerf() { return this.request('/dashboard/charts/department-performance'); }

    // Users
    static async getUsers() { return this.request('/users/'); }
    static async deleteUser(id) { return this.request(`/users/${id}`, { method: 'DELETE' }); }
    
    // Departments
    static async getDepartments() { return this.request('/departments/'); }
    static async createDepartment(name) { return this.request('/departments/', { method: 'POST', body: JSON.stringify({ name }) }); }
    static async deleteDepartment(id) { return this.request(`/departments/${id}`, { method: 'DELETE' }); }
    
    // Notifications
    static async getNotifications() { return this.request('/notifications/'); }
    static async markNotificationRead(id) { return this.request(`/notifications/${id}/read`, { method: 'PATCH' }); }
    static async markAllNotificationsRead() { return this.request('/notifications/read-all', { method: 'POST' }); }
    
    // Ticket Actions
    static async deleteTicket(id) { return this.request(`/tickets/${id}`, { method: 'DELETE' }); }
    static async reassignTicket(id, agent_id) { return this.request(`/tickets/${id}/reassign`, { method: 'PATCH', body: JSON.stringify({ agent_id }) }); }
    static async updateTicketPriority(id, priority) { return this.request(`/tickets/${id}/priority`, { method: 'PATCH', body: JSON.stringify({ priority }) }); }
}
