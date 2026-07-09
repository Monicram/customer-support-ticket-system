class App {
    constructor() {
        this.user = null;
        this.currentPage = 'dashboard';
        this.init();
    }

    async init() {
        if (!ApiService.token) {
            window.location.href = 'index.html';
            return;
        }

        try {
            this.user = await ApiService.getMe();
            this.setupUI();
            this.loadPage('dashboard');
            this.setupEventListeners();
        } catch (err) {
            console.error(err);
            ApiService.logout();
        }
    }

    async deleteTicket(id) {
        if(await this.confirm("Are you sure you want to delete this ticket?")) {
            try {
                await ApiService.deleteTicket(id);
                this.showToast("Ticket deleted");
                this.loadTickets();
                this.loadPage('tickets');
            } catch (err) {
                this.showToast(err.message, 'danger');
            }
        }
    }

    // --- Users ---
    async loadUsers() {
        try {
            const data = await ApiService.getUsers();
            const tbody = document.getElementById('users-table-body');
            tbody.innerHTML = data.users.map(u => `
                <tr>
                    <td>${u.name}</td>
                    <td>${u.email}</td>
                    <td><span class="badge bg-secondary">${u.role}</span></td>
                    <td>${u.is_active ? '<span class="text-success">Active</span>' : '<span class="text-danger">Inactive</span>'}</td>
                    <td>
                        <button class="btn btn-sm btn-outline-danger" onclick="app.deleteUser(${u.id})"><i class="bi bi-trash"></i></button>
                    </td>
                </tr>
            `).join('');
        } catch (err) {
            this.showToast(err.message, 'danger');
        }
    }

    async deleteUser(id) {
        if(await this.confirm("Delete this user?")) {
            try {
                await ApiService.deleteUser(id);
                this.showToast("User deleted");
                this.loadUsers();
            } catch (err) {
                this.showToast(err.message, 'danger');
            }
        }
    }

    // --- Departments ---
    async loadDepartments() {
        try {
            const data = await ApiService.getDepartments();
            const tbody = document.getElementById('departments-table-body');
            tbody.innerHTML = data.map(d => `
                <tr>
                    <td>${d.name}</td>
                    <td>${d.agent_count}</td>
                    <td>${d.ticket_count}</td>
                    <td>
                        <button class="btn btn-sm btn-outline-danger" onclick="app.deleteDepartment(${d.id})"><i class="bi bi-trash"></i></button>
                    </td>
                </tr>
            `).join('');
        } catch(err) {
            this.showToast(err.message, 'danger');
        }
    }

    async promptCreateDepartment() {
        const name = prompt("Enter department name:");
        if (name) {
            try {
                await ApiService.createDepartment(name);
                this.showToast("Department created");
                this.loadDepartments();
            } catch (err) {
                this.showToast(err.message, 'danger');
            }
        }
    }

    async deleteDepartment(id) {
        if(await this.confirm("Delete this department?")) {
            try {
                await ApiService.deleteDepartment(id);
                this.showToast("Department deleted");
                this.loadDepartments();
            } catch (err) {
                this.showToast(err.message, 'danger');
            }
        }
    }

    // --- Notifications ---
    async loadNotifications() {
        try {
            const list = document.getElementById('notification-list');
            list.innerHTML = '<li><span class="dropdown-item text-muted text-center">Loading...</span></li>';
            
            const data = await ApiService.getNotifications();
            const badge = document.getElementById('notification-badge');
            
            const unreadCount = data.filter(n => !n.is_read).length;
            if(unreadCount > 0) {
                badge.textContent = unreadCount;
                badge.style.display = 'block';
            } else {
                badge.style.display = 'none';
            }
            
            if(data.length === 0) {
                list.innerHTML = '<li><span class="dropdown-item text-muted text-center">No notifications</span></li>';
                return;
            }
            
            list.innerHTML = data.map(n => `
                <li>
                    <a class="dropdown-item ${n.is_read ? '' : 'fw-bold bg-light'}" href="#" onclick="app.viewTicket(${n.ticket_id}); app.markNotificationRead(${n.id})">
                        <small class="text-primary">${n.type}</small><br>
                        ${n.message}
                    </a>
                </li>
            `).join('');
        } catch(err) {
            console.error(err);
        }
    }

    async markNotificationRead(id) {
        try {
            await ApiService.markNotificationRead(id);
            this.loadNotifications();
        } catch(err) { console.error(err); }
    }

    async markAllNotificationsRead(e) {
        e.preventDefault();
        try {
            await ApiService.markAllNotificationsRead();
            this.loadNotifications();
        } catch(err) { console.error(err); }
    }

    // --- Reports ---
    exportReport(format) {
        const start = document.getElementById('export-start').value;
        const end = document.getElementById('export-end').value;
        const status = document.getElementById('export-status').value;
        
        let url = `${API_URL}/reports/export/${format}?`;
        if (start) url += `start_date=${start}&`;
        if (end) url += `end_date=${end}&`;
        if (status) url += `status=${status}&`;
        
        const token = localStorage.getItem('access_token');
        
        fetch(url, { headers: { 'Authorization': `Bearer ${token}` } })
            .then(res => {
                if(!res.ok) throw new Error("Export failed");
                return res.blob();
            })
            .then(blob => {
                const a = document.createElement('a');
                a.href = window.URL.createObjectURL(blob);
                a.download = `tickets_export.${format === 'excel' ? 'xlsx' : format}`;
                a.click();
            })
            .catch(err => this.showToast(err.message, 'danger'));
    }

    // --- Settings ---
    loadSettings() {
        document.getElementById('profile-name').value = this.user.name;
        document.getElementById('profile-phone').value = this.user.phone || '';
        
        document.getElementById('profile-form').onsubmit = async (e) => {
            e.preventDefault();
            try {
                await fetch(`${API_URL}/auth/profile`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${localStorage.getItem('access_token')}` },
                    body: JSON.stringify({ name: document.getElementById('profile-name').value, phone: document.getElementById('profile-phone').value })
                });
                this.showToast('Profile updated');
                this.user.name = document.getElementById('profile-name').value;
                document.getElementById('user-name').textContent = this.user.name;
            } catch(err) { this.showToast(err.message, 'danger'); }
        };

        document.getElementById('password-form').onsubmit = async (e) => {
            e.preventDefault();
            try {
                const res = await fetch(`${API_URL}/auth/change-password`, {
                    method: 'PATCH',
                    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${localStorage.getItem('access_token')}` },
                    body: JSON.stringify({ current_password: document.getElementById('current-pass').value, new_password: document.getElementById('new-pass').value })
                });
                const data = await res.json();
                if(!res.ok) throw new Error(data.error);
                this.showToast('Password updated');
                e.target.reset();
            } catch(err) { this.showToast(err.message, 'danger'); }
        };
    }

    showToast(message, type = 'success') {
        const toastContainer = document.getElementById('toastContainer');
        const toastEl = document.createElement('div');
        toastEl.className = `toast align-items-center text-white bg-${type} border-0 fade-in`;
        toastEl.setAttribute('role', 'alert');
        toastEl.setAttribute('aria-live', 'assertive');
        toastEl.setAttribute('aria-atomic', 'true');
        toastEl.innerHTML = `
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        `;
        toastContainer.appendChild(toastEl);
        const toast = new bootstrap.Toast(toastEl, { delay: 3000 });
        toast.show();
        toastEl.addEventListener('hidden.bs.toast', () => toastEl.remove());
    }

    async confirm(message, title = 'Confirm') {
        return new Promise((resolve) => {
            document.getElementById('confirmTitle').textContent = title;
            document.getElementById('confirmMessage').textContent = message;
            const modal = new bootstrap.Modal(document.getElementById('confirmModal'));
            const confirmBtn = document.getElementById('confirmBtn');
            
            const handleConfirm = () => {
                modal.hide();
                confirmBtn.removeEventListener('click', handleConfirm);
                resolve(true);
            };
            
            confirmBtn.addEventListener('click', handleConfirm);
            document.getElementById('confirmModal').addEventListener('hidden.bs.modal', () => {
                confirmBtn.removeEventListener('click', handleConfirm);
                resolve(false);
            }, { once: true });
            
            modal.show();
        });
    }

    setupUI() {
        document.getElementById('user-name').textContent = this.user.name;
        document.getElementById('user-role').textContent = this.user.role;
        document.getElementById('user-avatar').textContent = this.user.name.charAt(0).toUpperCase();

        if (this.user.role === 'Admin') {
            document.getElementById('nav-users').classList.remove('d-none');
        }
        
        // Theme toggler
        const themeToggle = document.getElementById('theme-toggle');
        themeToggle.addEventListener('click', () => {
            const html = document.documentElement;
            const currentTheme = html.getAttribute('data-theme');
            const newTheme = currentTheme === 'light' ? 'dark' : 'light';
            html.setAttribute('data-theme', newTheme);
            themeToggle.innerHTML = newTheme === 'light' ? '<i class="bi bi-moon"></i>' : '<i class="bi bi-sun"></i>';
        });
    }

    setupEventListeners() {
        document.querySelectorAll('.sidebar-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                document.querySelectorAll('.sidebar-link').forEach(l => l.classList.remove('active'));
                link.classList.add('active');
                this.loadPage(link.getAttribute('data-page'));
            });
        });
    }

    async loadPage(page) {
        this.currentPage = page;
        
        document.querySelectorAll('.page-view').forEach(el => el.classList.add('d-none'));
        
        switch(page) {
            case 'dashboard':
                document.getElementById('view-dashboard').classList.remove('d-none');
                this.loadDashboardStats();
                break;
            case 'tickets':
                document.getElementById('view-tickets').classList.remove('d-none');
                this.loadTickets();
                break;
            case 'users':
                document.getElementById('view-users').classList.remove('d-none');
                this.loadUsers();
                break;
            case 'departments':
                document.getElementById('view-departments').classList.remove('d-none');
                this.loadDepartments();
                break;
            case 'reports':
                document.getElementById('view-reports').classList.remove('d-none');
                break;
            case 'settings':
                document.getElementById('view-settings').classList.remove('d-none');
                this.loadSettings();
                break;
        }
    }

    async renderDashboard() {
        const content = document.getElementById('app-content');
        
        if (this.user.role === 'Customer') {
            content.innerHTML = `
                <div class="row">
                    <div class="col-12 mb-4">
                        <div class="custom-card p-4 d-flex justify-content-between align-items-center bg-primary text-white">
                            <div>
                                <h4>Welcome back, ${this.user.name}!</h4>
                                <p class="mb-0 text-white-50">Need help? We're here for you.</p>
                            </div>
                            <button class="btn btn-light" data-bs-toggle="modal" data-bs-target="#createTicketModal">
                                Create Ticket
                            </button>
                        </div>
                    </div>
                </div>
            `;
            this.loadDepartmentsForSelect();
            return;
        }

        try {
            const stats = await ApiService.getDashboardStats();
            content.innerHTML = `
                <div class="row g-4 mb-4">
                    <div class="col-md-3">
                        <div class="custom-card p-4">
                            <h6 class="text-muted mb-2">Total Tickets</h6>
                            <h3 class="mb-0">${stats.total_tickets}</h3>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="custom-card p-4">
                            <h6 class="text-muted mb-2">Open Tickets</h6>
                            <h3 class="mb-0 text-warning">${stats.open_tickets}</h3>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="custom-card p-4">
                            <h6 class="text-muted mb-2">Resolved</h6>
                            <h3 class="mb-0 text-success">${stats.resolved}</h3>
                        </div>
                    </div>
                    <div class="col-md-3">
                        <div class="custom-card p-4">
                            <h6 class="text-muted mb-2">Critical</h6>
                            <h3 class="mb-0 text-danger">${stats.critical}</h3>
                        </div>
                    </div>
                </div>
                <div class="row g-4">
                    <div class="col-md-6">
                        <div class="custom-card p-4">
                            <h6 class="mb-4">Tickets by Status</h6>
                            <canvas id="statusChart" height="200"></canvas>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="custom-card p-4">
                            <h6 class="mb-4">Tickets by Priority</h6>
                            <canvas id="priorityChart" height="200"></canvas>
                        </div>
                    </div>
                </div>
            `;
            this.initCharts();
        } catch (err) {
            content.innerHTML = `<div class="alert alert-danger">Error loading dashboard: ${err.message}</div>`;
        }
    }

    async initCharts() {
        if(this.user.role === 'Customer') return;
        
        try {
            const statusData = await ApiService.getChartStatus();
            const priorityData = await ApiService.getChartPriority();
            
            const commonOptions = { responsive: true, plugins: { legend: { position: 'bottom' } } };

            new Chart(document.getElementById('statusChart'), {
                type: 'doughnut',
                data: {
                    labels: statusData.map(d => d.status),
                    datasets: [{ data: statusData.map(d => d.count), backgroundColor: ['#F59E0B', '#2563EB', '#22C55E'] }]
                },
                options: commonOptions
            });

            new Chart(document.getElementById('priorityChart'), {
                type: 'pie',
                data: {
                    labels: priorityData.map(d => d.priority),
                    datasets: [{ data: priorityData.map(d => d.count), backgroundColor: ['#3b82f6', '#f59e0b', '#ef4444'] }]
                },
                options: commonOptions
            });

            if (this.user.role === 'Admin') {
                const trendsData = await ApiService.getChartTrends();
                new Chart(document.getElementById('trendsChart'), {
                    type: 'line',
                    data: {
                        labels: trendsData.map(d => d.period),
                        datasets: [{ label: 'Tickets Created', data: trendsData.map(d => d.count), borderColor: '#2563EB', tension: 0.1 }]
                    },
                    options: { responsive: true }
                });

                const agentData = await ApiService.getChartAgentPerf();
                new Chart(document.getElementById('agentPerfChart'), {
                    type: 'bar',
                    data: {
                        labels: agentData.map(d => d.agent),
                        datasets: [{ label: 'Resolved Tickets', data: agentData.map(d => d.resolved), backgroundColor: '#22C55E' }]
                    },
                    options: { responsive: true }
                });

                const deptData = await ApiService.getChartDeptPerf();
                new Chart(document.getElementById('deptPerfChart'), {
                    type: 'bar',
                    data: {
                        labels: deptData.map(d => d.department),
                        datasets: [{ label: 'Total Tickets', data: deptData.map(d => d.count), backgroundColor: '#8b5cf6' }]
                    },
                    options: { responsive: true }
                });
            }
        } catch (err) {
            console.error('Error loading charts:', err);
        }
    }

    async renderTicketsList() {
        const content = document.getElementById('app-content');
        
        let headerHtml = `
            <div class="d-flex justify-content-between mb-4">
                <div class="d-flex gap-2">
                    <input type="text" id="search-input" class="form-control" placeholder="Search tickets..." style="width: 250px;">
                    <select id="status-filter" class="form-select" style="width: 150px;">
                        <option value="">All Statuses</option>
                        <option value="Open">Open</option>
                        <option value="In Progress">In Progress</option>
                        <option value="Resolved">Resolved</option>
                        <option value="Closed">Closed</option>
                    </select>
                </div>
        `;
        
        if (this.user.role === 'Customer') {
            headerHtml += `<button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#createTicketModal">Create Ticket</button>`;
            this.loadDepartmentsForSelect();
        }
        
        headerHtml += `</div>`;

        content.innerHTML = headerHtml + `
            <div class="custom-card">
                <table class="table table-hover mb-0">
                    <thead class="table-light">
                        <tr>
                            <th>Ticket ID</th>
                            <th>Subject</th>
                            <th>Status</th>
                            <th>Priority</th>
                            <th>Updated</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody id="tickets-table-body">
                        <tr><td colspan="6" class="text-center py-4">Loading...</td></tr>
                    </tbody>
                </table>
            </div>
            <div class="d-flex justify-content-end mt-3" id="pagination-controls"></div>
        `;

        const loadData = async () => {
            const search = document.getElementById('search-input').value;
            const status = document.getElementById('status-filter').value;
            try {
                const data = await ApiService.getTickets({ search, status });
                const tbody = document.getElementById('tickets-table-body');
                tbody.innerHTML = '';
                
                if (data.tickets.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="6" class="text-center py-4 text-muted">No tickets found</td></tr>';
                    return;
                }

                data.tickets.forEach(t => {
                    let statusClass = 'bg-secondary text-white';
                    if(t.status === 'Open') statusClass = 'status-open';
                    if(t.status === 'Resolved') statusClass = 'status-resolved';
                    if(t.status === 'Critical') statusClass = 'status-critical';

                    tbody.innerHTML += `
                        <tr>
                            <td><strong>${t.ticket_number}</strong></td>
                            <td>${t.subject}</td>
                            <td><span class="status-badge ${statusClass}">${t.status}</span></td>
                            <td>${t.priority}</td>
                            <td>${new Date(t.updated_at).toLocaleDateString()}</td>
                            <td>
                                <button class="btn btn-sm btn-outline-primary" onclick="app.viewTicket(${t.id})">View</button>
                            </td>
                        </tr>
                    `;
                });
            } catch(e) {
                console.error(e);
            }
        };

        document.getElementById('search-input').addEventListener('input', debounce(loadData, 500));
        document.getElementById('status-filter').addEventListener('change', loadData);
        
        await loadData();
    }

    async loadDepartmentsForSelect() {
        try {
            const depts = await ApiService.request('/departments/');
            const select = document.getElementById('t-department');
            select.innerHTML = '<option value="">Select Department (Optional)</option>';
            depts.forEach(d => {
                select.innerHTML += `<option value="${d.id}">${d.name}</option>`;
            });
        } catch(e) {}
    }

    async submitTicket() {
        const subject = document.getElementById('t-subject').value;
        const category = document.getElementById('t-category').value;
        const department_id = document.getElementById('t-department').value;
        const description = document.getElementById('t-description').value;

        try {
            await ApiService.request('/tickets/', {
                method: 'POST',
                body: JSON.stringify({ subject, category, department_id, description })
            });
            bootstrap.Modal.getInstance(document.getElementById('createTicketModal')).hide();
            this.loadPage('tickets');
        } catch(e) {
            alert(e.message);
        }
    }

    async viewTicket(id) {
        document.getElementById('page-title').textContent = 'Ticket Details';
        const content = document.getElementById('app-content');
        content.innerHTML = '<div class="text-center mt-5"><div class="spinner-border text-primary"></div></div>';

        try {
            const ticket = await ApiService.getTicket(id);
            
            let statusOptions = '';
            if (this.user.role !== 'Customer') {
                statusOptions = `
                    <div class="mt-4 border-top pt-3">
                        <h6>Update Status</h6>
                        <div class="d-flex gap-2">
                            <select id="update-status" class="form-select w-auto">
                                <option value="Open" ${ticket.status==='Open'?'selected':''}>Open</option>
                                <option value="In Progress" ${ticket.status==='In Progress'?'selected':''}>In Progress</option>
                                <option value="Waiting for Customer" ${ticket.status==='Waiting for Customer'?'selected':''}>Waiting for Customer</option>
                                <option value="Resolved" ${ticket.status==='Resolved'?'selected':''}>Resolved</option>
                                <option value="Closed" ${ticket.status==='Closed'?'selected':''}>Closed</option>
                            </select>
                            <button class="btn btn-primary" onclick="app.updateStatus(${ticket.id})">Update</button>
                        </div>
                    </div>
                `;
            }

            let commentsHtml = '';
            ticket.comments.forEach(c => {
                const bubbleClass = c.user_role === 'Customer' ? 'customer' : (c.is_internal ? 'internal' : 'agent');
                commentsHtml += `
                    <div class="chat-bubble ${bubbleClass}">
                        <div class="d-flex justify-content-between mb-1">
                            <strong>${c.user} ${c.is_internal ? '<span class="badge bg-warning ms-1">Internal Note</span>' : ''}</strong>
                            <small class="text-muted">${new Date(c.created_at).toLocaleString()}</small>
                        </div>
                        <div>${c.content}</div>
                    </div>
                `;
            });

            content.innerHTML = `
                <div class="row">
                    <div class="col-md-8">
                        <div class="custom-card p-4 mb-4">
                            <div class="d-flex justify-content-between align-items-start mb-3">
                                <div>
                                    <h4 class="mb-1">${ticket.subject}</h4>
                                    <span class="text-muted">#${ticket.ticket_number} • Created on ${new Date(ticket.created_at).toLocaleDateString()}</span>
                                </div>
                                <span class="status-badge status-${ticket.status.toLowerCase().replace(' ','-')}">${ticket.status}</span>
                            </div>
                            <div class="p-3 bg-light rounded mb-4 text-dark border">
                                ${ticket.description}
                            </div>
                            
                            <hr/>
                            <h5 class="mb-3">Conversation</h5>
                            <div class="comments-section mb-4">
                                ${commentsHtml || '<p class="text-muted">No replies yet.</p>'}
                            </div>

                            <div class="reply-box mt-4">
                                <h6>Add Reply</h6>
                                <textarea id="reply-content" class="form-control mb-2" rows="3" placeholder="Type your reply here..."></textarea>
                                ${this.user.role !== 'Customer' ? `
                                    <div class="form-check mb-2">
                                        <input class="form-check-input" type="checkbox" id="reply-internal">
                                        <label class="form-check-label text-warning" for="reply-internal">
                                            Internal Note (Not visible to customer)
                                        </label>
                                    </div>
                                ` : ''}
                                <button class="btn btn-primary" onclick="app.postReply(${ticket.id})">Post Reply</button>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="custom-card p-4 mb-4">
                            <h6 class="border-bottom pb-2 mb-3">Ticket Info</h6>
                            <div class="mb-2"><strong>Customer:</strong> ${ticket.customer}</div>
                            <div class="mb-2"><strong>Assigned to:</strong> ${ticket.assigned_to || 'Unassigned'}</div>
                            <div class="mb-2"><strong>Department:</strong> ${ticket.department || 'N/A'}</div>
                            <div class="mb-2"><strong>Priority:</strong> <span class="badge bg-secondary">${ticket.priority}</span></div>
                            <div class="mb-2"><strong>Category:</strong> ${ticket.category}</div>
                            ${ticket.sla_deadline ? `<div class="mb-2"><strong>SLA Deadline:</strong> ${new Date(ticket.sla_deadline).toLocaleString()}</div>` : ''}
                            
                            ${statusOptions}
                        </div>
                    </div>
                </div>
            `;
        } catch(e) {
            content.innerHTML = `<div class="alert alert-danger">Error: ${e.message}</div>`;
        }
    }

    async postReply(ticketId) {
        const content = document.getElementById('reply-content').value;
        const isInternalCb = document.getElementById('reply-internal');
        const is_internal = isInternalCb ? isInternalCb.checked : false;

        if(!content) return;

        try {
            await ApiService.request(`/tickets/${ticketId}/comments`, {
                method: 'POST',
                body: JSON.stringify({ content, is_internal })
            });
            this.viewTicket(ticketId);
        } catch(e) {
            alert(e.message);
        }
    }

    async updateStatus(ticketId) {
        const status = document.getElementById('update-status').value;
        try {
            await ApiService.request(`/tickets/${ticketId}/status`, {
                method: 'PATCH',
                body: JSON.stringify({ status })
            });
            this.viewTicket(ticketId);
        } catch(e) {
            alert(e.message);
        }
    }
}

// Utility debounce
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

const app = new App();
