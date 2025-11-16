// Configuration
const API_BASE_URL = 'http://localhost:8000';
const DEFAULT_USER_ID = 'user-001';

// State
let people = [];
let filteredPeople = [];
let currentUserId = DEFAULT_USER_ID;

// DOM Elements
const peopleList = document.getElementById('peopleList');
const loadingState = document.getElementById('loadingState');
const errorState = document.getElementById('errorState');
const emptyState = document.getElementById('emptyState');
const errorMessage = document.querySelector('.error-message');
const refreshBtn = document.getElementById('refreshBtn');
const retryBtn = document.getElementById('retryBtn');
const sortBy = document.getElementById('sortBy');
const tagFilter = document.getElementById('tagFilter');
const userIdInput = document.getElementById('userId');
const applySettingsBtn = document.getElementById('applySettingsBtn');
const statsBar = document.getElementById('statsBar');
const totalCount = document.getElementById('totalCount');
const avgStrength = document.getElementById('avgStrength');
const withInteractions = document.getElementById('withInteractions');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    loadPeople();
});

// Event Listeners
function setupEventListeners() {
    refreshBtn.addEventListener('click', () => {
        loadPeople();
    });
    
    retryBtn.addEventListener('click', () => {
        loadPeople();
    });
    
    sortBy.addEventListener('change', () => {
        applyFilters();
    });
    
    tagFilter.addEventListener('change', () => {
        applyFilters();
    });
    
    applySettingsBtn.addEventListener('click', () => {
        currentUserId = userIdInput.value.trim() || DEFAULT_USER_ID;
        loadPeople();
    });
}

// Load People
async function loadPeople() {
    showLoading();
    hideError();
    hideEmpty();
    
    try {
        const response = await fetch(`${API_BASE_URL}/people?user_id=${encodeURIComponent(currentUserId)}`);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        people = data.people || [];
        updateTagFilter();
        applyFilters();
        updateStats();
        
        hideLoading();
        
        if (filteredPeople.length === 0) {
            showEmpty();
        }
    } catch (error) {
        console.error('Error loading people:', error);
        hideLoading();
        showError(error.message || 'Failed to load people');
    }
}

// Update Tag Filter Options
function updateTagFilter() {
    const allTags = new Set();
    people.forEach(person => {
        (person.tags || []).forEach(tag => allTags.add(tag));
    });
    
    const sortedTags = Array.from(allTags).sort();
    
    // Clear existing options except "All Tags"
    tagFilter.innerHTML = '<option value="all">All Tags</option>';
    
    sortedTags.forEach(tag => {
        const option = document.createElement('option');
        option.value = tag;
        option.textContent = tag;
        tagFilter.appendChild(option);
    });
}

// Apply Filters and Sorting
function applyFilters() {
    filteredPeople = [...people];
    
    // Apply tag filter
    const selectedTag = tagFilter.value;
    if (selectedTag !== 'all') {
        filteredPeople = filteredPeople.filter(person => 
            (person.tags || []).includes(selectedTag)
        );
    }
    
    // Apply sorting
    const sortValue = sortBy.value;
    filteredPeople.sort((a, b) => {
        switch (sortValue) {
            case 'name-asc':
                return (a.name || '').localeCompare(b.name || '');
            case 'name-desc':
                return (b.name || '').localeCompare(a.name || '');
            case 'strength-desc':
                return (b.relationship_strength || 0) - (a.relationship_strength || 0);
            case 'strength-asc':
                return (a.relationship_strength || 0) - (b.relationship_strength || 0);
            case 'recent-desc':
                return new Date(b.last_interaction || 0) - new Date(a.last_interaction || 0);
            case 'recent-asc':
                return new Date(a.last_interaction || 0) - new Date(b.last_interaction || 0);
            default:
                return 0;
        }
    });
    
    renderPeople();
    updateStats();
    
    if (filteredPeople.length === 0) {
        showEmpty();
    } else {
        hideEmpty();
    }
}

// Render People
function renderPeople() {
    if (filteredPeople.length === 0) {
        peopleList.innerHTML = '';
        return;
    }
    
    peopleList.innerHTML = filteredPeople.map(person => createPersonCard(person)).join('');
}

// Create Person Card
function createPersonCard(person) {
    const name = person.name || 'Unknown';
    const initials = getInitials(name);
    const strength = person.relationship_strength || 0;
    const strengthPercent = Math.min(100, (strength / 20) * 100); // Normalize to 0-100% (assuming max ~20)
    const lastInteraction = formatLastInteraction(person.last_interaction);
    const tags = person.tags || [];
    const personId = person.person_id || '';
    
    return `
        <div class="person-card">
            <div class="person-header">
                <div class="person-avatar">${initials}</div>
                <div class="person-info">
                    <div class="person-name">${escapeHtml(name)}</div>
                    <div class="person-meta">
                        ${personId ? `<span class="person-id">${escapeHtml(personId)}</span>` : ''}
                    </div>
                </div>
            </div>
            
            <div class="strength-section">
                <div class="strength-label">
                    <span>Relationship Strength</span>
                    <span class="strength-value">${strength.toFixed(2)}</span>
                </div>
                <div class="strength-bar">
                    <div class="strength-fill" style="width: ${strengthPercent}%"></div>
                </div>
            </div>
            
            ${lastInteraction ? `
                <div class="last-interaction">
                    <span class="last-interaction-label">Last Interaction:</span> ${lastInteraction}
                </div>
            ` : `
                <div class="last-interaction">
                    <span class="last-interaction-label">Last Interaction:</span> Never
                </div>
            `}
            
            ${tags.length > 0 ? `
                <div class="tags-section">
                    <div class="tags-label">Tags</div>
                    <div class="tags-list">
                        ${tags.map(tag => `<span class="tag">${escapeHtml(tag)}</span>`).join('')}
                    </div>
                </div>
            ` : ''}
        </div>
    `;
}

// Get Initials
function getInitials(name) {
    if (!name) return '?';
    const parts = name.trim().split(/\s+/);
    if (parts.length >= 2) {
        return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
    }
    return name.substring(0, 2).toUpperCase();
}

// Format Last Interaction
function formatLastInteraction(timestamp) {
    if (!timestamp) return null;
    
    try {
        const date = new Date(timestamp);
        const now = new Date();
        const diffMs = now - date;
        const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));
        const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
        const diffMinutes = Math.floor(diffMs / (1000 * 60));
        
        if (diffDays === 0) {
            if (diffHours === 0) {
                if (diffMinutes === 0) {
                    return 'Just now';
                }
                return `${diffMinutes} minute${diffMinutes === 1 ? '' : 's'} ago`;
            }
            return `${diffHours} hour${diffHours === 1 ? '' : 's'} ago`;
        } else if (diffDays === 1) {
            return 'Yesterday';
        } else if (diffDays < 7) {
            return `${diffDays} days ago`;
        } else if (diffDays < 30) {
            const weeks = Math.floor(diffDays / 7);
            return `${weeks} week${weeks === 1 ? '' : 's'} ago`;
        } else if (diffDays < 365) {
            const months = Math.floor(diffDays / 30);
            return `${months} month${months === 1 ? '' : 's'} ago`;
        } else {
            const years = Math.floor(diffDays / 365);
            return `${years} year${years === 1 ? '' : 's'} ago`;
        }
    } catch (e) {
        return timestamp;
    }
}

// Update Stats
function updateStats() {
    const total = filteredPeople.length;
    const withInt = filteredPeople.filter(p => p.last_interaction).length;
    
    const strengths = filteredPeople
        .map(p => p.relationship_strength || 0)
        .filter(s => s > 0);
    
    const avg = strengths.length > 0
        ? (strengths.reduce((a, b) => a + b, 0) / strengths.length)
        : 0;
    
    totalCount.textContent = total;
    withInteractions.textContent = withInt;
    avgStrength.textContent = avg.toFixed(2);
}

// Utility Functions
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showLoading() {
    loadingState.classList.remove('hidden');
    peopleList.innerHTML = '';
    statsBar.style.opacity = '0.5';
}

function hideLoading() {
    loadingState.classList.add('hidden');
    statsBar.style.opacity = '1';
}

function showError(message) {
    errorState.classList.remove('hidden');
    errorMessage.textContent = message;
    peopleList.innerHTML = '';
}

function hideError() {
    errorState.classList.add('hidden');
}

function showEmpty() {
    emptyState.classList.remove('hidden');
}

function hideEmpty() {
    emptyState.classList.add('hidden');
}

