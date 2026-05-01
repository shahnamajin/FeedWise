// Utility to handle JWT tokens
const TokenManager = {
    setTokens: (access, refresh) => {
        localStorage.setItem('access_token', access);
        localStorage.setItem('refresh_token', refresh);
    },
    getAccessToken: () => localStorage.getItem('access_token'),
    getRefreshToken: () => localStorage.getItem('refresh_token'),
    clearTokens: () => {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
    },
    isAuthenticated: () => !!localStorage.getItem('access_token')
};

// Update Navigation based on auth state
async function updateNavigation() {
    const navLinks = document.getElementById('nav-links');
    if (!navLinks) return;

    navLinks.innerHTML = ''; // Clear

    if (TokenManager.isAuthenticated()) {
        try {
            // Fetch user info to check role
            const response = await fetch('/api/users/me/', {
                headers: { 'Authorization': `Bearer ${TokenManager.getAccessToken()}` }
            });
            
            if (response.ok) {
                const user = await response.json();
                navLinks.innerHTML += `
                    <li class="nav-item">
                        <span class="nav-link text-light fw-bold me-3">Hello, ${user.username}</span>
                    </li>
                `;
                
                if (user.role === 'admin') {
                    navLinks.innerHTML += `<li class="nav-item"><a class="nav-link text-light" href="/admin-dashboard/"><i class="fa-solid fa-chart-pie"></i> Admin Dashboard</a></li>`;
                } else {
                    navLinks.innerHTML += `<li class="nav-item"><a class="nav-link text-light" href="/dashboard/"><i class="fa-solid fa-list"></i> My Dashboard</a></li>`;
                }
                navLinks.innerHTML += `
                    <li class="nav-item">
                        <a class="nav-link text-light" href="#" id="logout-btn"><i class="fa-solid fa-sign-out-alt"></i> Logout</a>
                    </li>
                `;
                
                document.getElementById('logout-btn').addEventListener('click', (e) => {
                    e.preventDefault();
                    TokenManager.clearTokens();
                    window.location.href = '/';
                });
            } else {
                TokenManager.clearTokens();
                renderGuestNav(navLinks);
            }
        } catch (error) {
            console.error("Error fetching user data:", error);
            TokenManager.clearTokens();
            renderGuestNav(navLinks);
        }
    } else {
        renderGuestNav(navLinks);
    }
}

function renderGuestNav(navLinks) {
    navLinks.innerHTML = `
        <li class="nav-item"><a class="nav-link text-light" href="/login/"><i class="fa-solid fa-sign-in-alt"></i> Login</a></li>
        <li class="nav-item"><a class="nav-link text-light" href="/register/"><i class="fa-solid fa-user-plus"></i> Register</a></li>
    `;
}

// Format Date
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' };
    return new Date(dateString).toLocaleDateString(undefined, options);
}

// Initial setup
document.addEventListener('DOMContentLoaded', () => {
    updateNavigation();
});
