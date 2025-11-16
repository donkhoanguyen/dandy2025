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
const personModal = document.getElementById('personModal');
const modalOverlay = document.getElementById('modalOverlay');
const modalClose = document.getElementById('modalClose');
const modalBody = document.getElementById('modalBody');
const toast = document.getElementById('toast');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Verify modal elements exist
    if (!personModal) {
        console.error('personModal element not found in DOM');
    }
    if (!modalOverlay) {
        console.error('modalOverlay element not found in DOM');
    }
    if (!modalClose) {
        console.error('modalClose element not found in DOM');
    }
    if (!modalBody) {
        console.error('modalBody element not found in DOM');
    }
    if (!toast) {
        console.error('toast element not found in DOM');
    }
    
    console.log('Modal elements check:', {
        personModal: !!personModal,
        modalOverlay: !!modalOverlay,
        modalClose: !!modalClose,
        modalBody: !!modalBody,
        toast: !!toast
    });
    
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
    
    modalOverlay.addEventListener('click', closeModal);
    modalClose.addEventListener('click', closeModal);
    
    // Keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !personModal.classList.contains('hidden')) {
            closeModal();
        }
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
    
    peopleList.innerHTML = '';
    filteredPeople.forEach(person => {
        const card = createPersonCard(person);
        peopleList.appendChild(card);
    });
}

// Create Person Card
function createPersonCard(person) {
    const name = person.name || 'Unknown';
    const initials = getInitials(name);
    const strength = person.relationship_strength || 0;
    const strengthPercent = Math.min(100, (strength / 20) * 100); // Normalize to 0-100% (assuming max ~20)
    const lastInteraction = formatLastInteraction(person.last_interaction);
    const tags = person.tags || [];
    const personId = person.person_id || person.actor_id || '';
    
    if (!personId) {
        console.warn('Person card created without person_id:', person);
    }
    
    const card = document.createElement('div');
    card.className = 'person-card';
    card.style.cursor = 'pointer';
    
    // Make entire card clickable
    card.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        console.log('Person card clicked, personId:', personId, 'person:', person);
        if (personId) {
            showPersonDetail(personId);
        } else {
            console.error('Cannot show person detail: personId is empty');
            showToast('Error: Person ID is missing', true);
        }
    });
    
    card.innerHTML = `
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
    `;
    
    return card;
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

// Person Detail Modal Functions
async function showPersonDetail(personId) {
    console.log('showPersonDetail called with personId:', personId);
    
    if (!personId) {
        console.error('showPersonDetail: personId is empty');
        showToast('Error: Person ID is missing', true);
        return;
    }
    
    if (!personModal) {
        console.error('showPersonDetail: personModal element not found');
        showToast('Error: Modal element not found', true);
        return;
    }
    
    showLoading();
    
    try {
        const url = `${API_BASE_URL}/people/${encodeURIComponent(personId)}?user_id=${encodeURIComponent(currentUserId)}`;
        console.log('Fetching person details from:', url);
        
        const response = await fetch(url);
        
        if (!response.ok) {
            const errorText = await response.text();
            console.error('API error response:', response.status, errorText);
            throw new Error(`HTTP error! status: ${response.status}, message: ${errorText}`);
        }
        
        const person = await response.json();
        
        if (person.error) {
            throw new Error(person.error);
        }
        
        // Debug: log what we received
        console.log('Person detail data:', person);
        console.log('Interactions:', person.interactions);
        console.log('Events:', person.events);
        console.log('Tasks:', person.tasks);
        console.log('Memories:', person.memories);
        
        displayPersonDetail(person);
        personModal.classList.remove('hidden');
        console.log('Modal should now be visible');
        
    } catch (error) {
        console.error('Error loading person details:', error);
        showToast(`Failed to load person details: ${error.message}`, true);
    } finally {
        hideLoading();
    }
}

function displayPersonDetail(person) {
    const strength = person.relationship_strength || 0;
    const strengthPercent = Math.min(100, (strength / 20) * 100);
    const lastInteraction = person.last_interaction ? formatDate(person.last_interaction) : 'Never';
    
    modalBody.innerHTML = `
        <div class="modal-section">
            <div class="person-info" style="margin-bottom: var(--spacing-lg);">
                <div class="person-avatar" style="width: 64px; height: 64px; font-size: 24px;">
                    ${getInitials(person.name)}
                </div>
                <div>
                    <div class="person-name" style="font-size: 24px;">${escapeHtml(person.name)}</div>
                    <div class="relationship-type">${escapeHtml(person.relationship_type || 'other')}</div>
                </div>
            </div>
        </div>
        
        <div class="modal-section">
            <div class="modal-section-title">Relationship Strength</div>
            <div class="modal-section-content">
                <div style="display: flex; align-items: center; gap: var(--spacing-md);">
                    <div style="flex: 1;">
                        <div class="strength-bar" style="height: 24px;">
                            <div class="strength-fill" style="width: ${strengthPercent}%"></div>
                        </div>
                    </div>
                    <div style="font-size: 18px; font-weight: 600;">${strength.toFixed(2)}</div>
                </div>
            </div>
        </div>
        
        <div class="modal-section">
            <div class="modal-section-title">Metadata</div>
            <div class="modal-metadata">
                <div class="metadata-item">
                    <div class="metadata-label">Last Interaction</div>
                    <div class="metadata-value">${escapeHtml(lastInteraction)}</div>
                </div>
                ${person.ideal_cadence_days ? `
                    <div class="metadata-item">
                        <div class="metadata-label">Ideal Cadence</div>
                        <div class="metadata-value">${person.ideal_cadence_days} days</div>
                    </div>
                ` : ''}
                ${person.email ? `
                    <div class="metadata-item">
                        <div class="metadata-label">Email</div>
                        <div class="metadata-value">${escapeHtml(person.email)}</div>
                    </div>
                ` : ''}
                ${person.location ? `
                    <div class="metadata-item">
                        <div class="metadata-label">Location</div>
                        <div class="metadata-value">${escapeHtml(person.location)}</div>
                    </div>
                ` : ''}
            </div>
        </div>
        
        ${person.tags && person.tags.length > 0 ? `
            <div class="modal-section">
                <div class="modal-section-title">Tags</div>
                <div class="modal-section-content">
                    <div class="tags-list">
                        ${person.tags.map(tag => `<span class="tag">${escapeHtml(tag)}</span>`).join('')}
                    </div>
                </div>
            </div>
        ` : ''}
        
        <div class="modal-section">
            <div class="modal-section-title">Recent Interactions (${(person.interactions && person.interactions.length) || 0})</div>
            <div class="modal-section-content">
                ${person.interactions && person.interactions.length > 0 ? 
                    person.interactions.map(interaction => `
                        <div style="margin-bottom: var(--spacing-sm); padding: var(--spacing-sm); background: var(--bg-secondary); border-radius: var(--radius-md);">
                            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: var(--spacing-xs);">
                                <strong>${escapeHtml(interaction.channel || 'Interaction')}</strong>
                                <small>${formatDate(interaction.timestamp)}</small>
                            </div>
                            ${interaction.summary ? `<div style="font-size: 14px; color: var(--text-secondary);">${escapeHtml(interaction.summary)}</div>` : ''}
                            ${interaction.sentiment !== null && interaction.sentiment !== undefined ? `
                                <div style="margin-top: var(--spacing-xs);">
                                    <span style="font-size: 12px; color: var(--text-tertiary);">
                                        Sentiment: ${interaction.sentiment > 0 ? '😊' : interaction.sentiment < 0 ? '😟' : '😐'} ${interaction.sentiment.toFixed(2)}
                                    </span>
                                </div>
                            ` : ''}
                        </div>
                    `).join('') :
                    '<div style="padding: var(--spacing-md); text-align: center; color: var(--text-tertiary); font-style: italic;">No interactions recorded yet</div>'
                }
            </div>
        </div>
        
        <div class="modal-section">
            <div class="modal-section-title">Upcoming Events (${(person.events && person.events.length) || 0})</div>
            <div class="modal-section-content">
                ${person.events && person.events.length > 0 ? 
                    person.events.map(event => `
                        <div style="margin-bottom: var(--spacing-sm); padding: var(--spacing-sm); background: var(--bg-secondary); border-radius: var(--radius-md);">
                            <strong>${escapeHtml(event.title || 'Event')}</strong><br>
                            <small>${formatDate(event.date)}</small>
                            ${event.location ? `<br><small>📍 ${escapeHtml(event.location)}</small>` : ''}
                        </div>
                    `).join('') :
                    '<div style="padding: var(--spacing-md); text-align: center; color: var(--text-tertiary); font-style: italic;">No upcoming events</div>'
                }
            </div>
        </div>
        
        <div class="modal-section">
            <div class="modal-section-title">Open Tasks (${(person.tasks && person.tasks.length) || 0})</div>
            <div class="modal-section-content">
                ${person.tasks && person.tasks.length > 0 ? 
                    person.tasks.map(task => `
                        <div style="margin-bottom: var(--spacing-sm); padding: var(--spacing-sm); background: var(--bg-secondary); border-radius: var(--radius-md);">
                            ${escapeHtml(task.description || 'Task')}
                            ${task.due_date ? `<br><small>Due: ${formatDate(task.due_date)}</small>` : ''}
                        </div>
                    `).join('') :
                    '<div style="padding: var(--spacing-md); text-align: center; color: var(--text-tertiary); font-style: italic;">No open tasks</div>'
                }
            </div>
        </div>
        
        <div class="modal-section">
            <div class="modal-section-title">Memories (${(person.memories && person.memories.length) || 0})</div>
            <div class="modal-section-content">
                ${person.memories && person.memories.length > 0 ? 
                    person.memories.map(memory => `
                        <div style="margin-bottom: var(--spacing-sm); padding: var(--spacing-sm); background: var(--bg-secondary); border-radius: var(--radius-md);">
                            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: var(--spacing-xs);">
                                <strong>${escapeHtml(memory.kind || 'Memory')}</strong>
                                <small>${formatDate(memory.created_at)}</small>
                            </div>
                            <div style="font-size: 14px; color: var(--text-secondary);">${escapeHtml(memory.content || '')}</div>
                        </div>
                    `).join('') :
                    '<div style="padding: var(--spacing-md); text-align: center; color: var(--text-tertiary); font-style: italic;">No memories recorded yet</div>'
                }
            </div>
        </div>
    `;
}

function closeModal() {
    personModal.classList.add('hidden');
}

function formatDate(dateString) {
    if (!dateString) return 'Unknown';
    try {
        const date = new Date(dateString);
        return date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    } catch (e) {
        return dateString;
    }
}

function showToast(message, isError = false) {
    toast.textContent = message;
    toast.classList.remove('hidden');
    toast.classList.add('show');
    
    if (isError) {
        toast.style.background = 'var(--error)';
    } else {
        toast.style.background = 'var(--bg-card)';
    }
    
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => {
            toast.classList.add('hidden');
        }, 300);
    }, 3000);
}

// Global function for onclick
window.showPersonDetail = function(personId) {
    showPersonDetail(personId);
};

