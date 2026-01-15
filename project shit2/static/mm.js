// Green Community - Main JavaScript (Updated for Flask)

console.log("🌿 Smart Green Community website loaded!");

// Update login status based on Flask-rendered HTML
function updateLoginStatus() {
    const userNav = document.getElementById('user-nav'); // Example nav container
    const loginBtn = document.getElementById('login-btn');
    const logoutBtn = document.getElementById('logout-btn');

    // Flask renders these elements conditionally in base.html
    if (userNav) {
        userNav.style.display = "block"; // show user info
    }
    if (loginBtn) {
        loginBtn.style.display = "none"; // hide login button
    }
    if (logoutBtn) {
        logoutBtn.style.display = "inline-block"; // show logout button
    }
}

// Scroll to calculator function
function scrollToCalculator() {
    document.getElementById('calculator')?.scrollIntoView({
        behavior: 'smooth'
    });
}

// Carbon Calculator Function - Updated for Flask API
async function calculateCarbon() {
    const electricity = parseFloat(document.getElementById('electricity')?.value) || 0;
    const car = parseFloat(document.getElementById('car')?.value) || 0;
    const diet = document.getElementById('diet')?.value || 'meat-light';

    try {
        const response = await fetch('/api/calculate-carbon', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ electricity, car, diet })
        });

        const data = await response.json();

        const resultBox = document.getElementById('result');
        if (resultBox) {
            resultBox.innerHTML = `
                <h3>Your Monthly Carbon Footprint</h3>
                <div class="co2-number">${data.co2} kg</div>
                <p>of CO₂ emissions</p>
                <div style="margin: 1rem 0; padding: 1rem; background: #e8f5e8; border-radius: 8px;">
                    <i class="fas fa-tree"></i> You would need <strong>${data.trees} trees</strong> 
                    to absorb this CO₂ for one year
                </div>
                <p>Try reducing electricity usage and car trips to lower your impact!</p>
            `;
            resultBox.style.display = 'block';
            setTimeout(() => {
                resultBox.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }, 100);
        }
    } catch (error) {
        console.error('Error calculating carbon:', error);
        alert('Error calculating carbon footprint. Please try again.');
    }
}

// Load recycling items from Flask backend
async function loadRecyclingItems() {
    try {
        const response = await fetch('/api/recycling-items');
        const items = await response.json();
        displayItems(items);
    } catch (error) {
        console.error('Error loading items:', error);
        displayItems(getLocalItems());
    }
}

// Display items function
function displayItems(items) {
    const grid = document.getElementById('itemsGrid');
    if (!grid) return;

    grid.innerHTML = items.map(item => `
        <div class="item-card">
            <i class="${getItemIcon(item.category)}"></i>
            <h3>${item.name}</h3>
            <p><strong>Category:</strong> ${item.category}</p>
            <p><strong>Dispose in:</strong> ${item.disposal}</p>
            <p>${item.tips}</p>
        </div>
    `).join('');
}

// Get icon based on category
function getItemIcon(category) {
    const icons = {
        'Plastic': 'fas fa-wine-bottle',
        'Glass': 'fas fa-glass-whiskey',
        'Paper': 'fas fa-newspaper',
        'Metal': 'fas fa-cube',
        'Hazardous': 'fas fa-radiation',
        'Textile': 'fas fa-tshirt',
        'Organic': 'fas fa-leaf'
    };
    return icons[category] || 'fas fa-trash';
}

// Local fallback items
function getLocalItems() {
    return [
        { name: "Plastic Bottle", category: "Plastic", disposal: "Recycling Bin", tips: "Remove cap and rinse before recycling" },
        { name: "Glass Jar", category: "Glass", disposal: "Recycling Bin", tips: "Clean and remove labels if possible" },
        { name: "Newspaper", category: "Paper", disposal: "Recycling Bin", tips: "Keep dry and clean" }
    ];
}

// Search items function
function searchItems() {
    const searchInput = document.getElementById('searchItem');
    if (!searchInput) return;

    const term = searchInput.value.toLowerCase();
    const cards = document.querySelectorAll('.item-card');

    cards.forEach(card => {
        card.style.display = card.textContent.toLowerCase().includes(term) ? 'block' : 'none';
    });
}

// Complete challenge function for dashboard
async function completeChallenge(challengeId) {
    try {
        const response = await fetch(`/complete_challenge/${challengeId}`);
        const data = await response.json();

        if (data.success) {
            alert(`🎉 Challenge completed! +${data.points} points!`);
            setTimeout(() => location.reload(), 500);
        } else {
            alert(data.error || 'Failed to complete challenge');
        }
    } catch (error) {
        console.error('Error completing challenge:', error);
        alert('Error completing challenge. Please try again.');
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log("Page loaded!");
    updateLoginStatus();

    if (document.getElementById('itemsGrid')) loadRecyclingItems();

    const inputs = document.querySelectorAll('#calculator input, #calculator select');
    inputs.forEach(input => {
        input.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') calculateCarbon();
        });
    });

    const searchInput = document.getElementById('searchItem');
    if (searchInput) searchInput.addEventListener('input', searchItems);

    // Animation for results
    const style = document.createElement('style');
    style.textContent = `
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .result-box { animation: fadeIn 0.5s ease; }
    `;
    document.head.appendChild(style);
});
