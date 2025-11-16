// Configuration
const API_BASE_URL = 'http://localhost:8000';
const DEFAULT_USER_ID = 'user-001';
const DEFAULT_HORIZON_DAYS = 14;
const DEFAULT_LIMIT = 7;

// State
let quests = [];
let filteredQuests = [];
let currentUserId = DEFAULT_USER_ID;
let currentHorizonDays = DEFAULT_HORIZON_DAYS;
let currentLimit = DEFAULT_LIMIT;

// DOM Elements
const questList = document.getElementById('questList');
const loadingState = document.getElementById('loadingState');
const errorState = document.getElementById('errorState');
const emptyState = document.getElementById('emptyState');
const errorMessage = document.querySelector('.error-message');
const refreshBtn = document.getElementById('refreshBtn');
const retryBtn = document.getElementById('retryBtn');
const typeFilter = document.getElementById('typeFilter');
const sortBy = document.getElementById('sortBy');
const horizonDaysInput = document.getElementById('horizonDays');
const limitInput = document.getElementById('limit');
const applySettingsBtn = document.getElementById('applySettingsBtn');
const questModal = document.getElementById('questModal');
const modalOverlay = document.getElementById('modalOverlay');
const modalClose = document.getElementById('modalClose');
const modalBody = document.getElementById('modalBody');
const toast = document.getElementById('toast');

// Pull to refresh state
let pullStartY = 0;
let pullDistance = 0;
let isPulling = false;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    loadQuests();
});

// Event Listeners
function setupEventListeners() {
    refreshBtn.addEventListener('click', () => {
        loadQuests();
    });
    
    retryBtn.addEventListener('click', () => {
        loadQuests();
    });
    
    typeFilter.addEventListener('change', () => {
        filterAndSortQuests();
    });
    
    sortBy.addEventListener('change', () => {
        filterAndSortQuests();
    });
    
    applySettingsBtn.addEventListener('click', () => {
        currentHorizonDays = parseInt(horizonDaysInput.value) || DEFAULT_HORIZON_DAYS;
        currentLimit = parseInt(limitInput.value) || DEFAULT_LIMIT;
        loadQuests();
    });
    
    modalOverlay.addEventListener('click', closeModal);
    modalClose.addEventListener('click', closeModal);
    
    // Pull to refresh
    let touchStartY = 0;
    let touchCurrentY = 0;
    
    window.addEventListener('touchstart', (e) => {
        if (window.scrollY === 0) {
            touchStartY = e.touches[0].clientY;
            isPulling = true;
        }
    });
    
    window.addEventListener('touchmove', (e) => {
        if (isPulling && window.scrollY === 0) {
            touchCurrentY = e.touches[0].clientY;
            pullDistance = touchCurrentY - touchStartY;
            
            if (pullDistance > 0 && pullDistance < 100) {
                // Visual feedback could be added here
            }
        }
    });
    
    window.addEventListener('touchend', () => {
        if (isPulling && pullDistance > 50) {
            loadQuests();
        }
        isPulling = false;
        pullDistance = 0;
    });
    
    // Keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !questModal.classList.contains('hidden')) {
            closeModal();
        }
        if (e.key === 'r' && (e.metaKey || e.ctrlKey)) {
            e.preventDefault();
            loadQuests();
        }
    });
}

// API Functions
async function fetchQuests(userId, horizonDays, limit) {
    const url = new URL(`${API_BASE_URL}/quests`);
    url.searchParams.append('user_id', userId);
    url.searchParams.append('horizon_days', horizonDays);
    url.searchParams.append('limit', limit);
    
    const response = await fetch(url);
    
    if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    return await response.json();
}

async function loadQuests() {
    showLoading();
    hideError();
    hideEmpty();
    
    try {
        const data = await fetchQuests(currentUserId, currentHorizonDays, currentLimit);
        quests = data.quests || [];
        
        if (quests.length === 0) {
            showEmpty();
        } else {
            filterAndSortQuests();
        }
        
        showToast('Quests loaded successfully');
    } catch (error) {
        console.error('Error loading quests:', error);
        showError(error.message || 'Failed to load quests. Please check if the backend is running.');
    } finally {
        hideLoading();
    }
}

// Display Functions
function filterAndSortQuests() {
    // Filter
    const selectedType = typeFilter.value;
    filteredQuests = quests.filter(quest => {
        if (selectedType === 'all') return true;
        return quest.quest_type === selectedType;
    });
    
    // Sort
    const sortValue = sortBy.value;
    filteredQuests.sort((a, b) => {
        switch (sortValue) {
            case 'priority-desc':
                return b.priority - a.priority;
            case 'priority-asc':
                return a.priority - b.priority;
            case 'name-asc':
                return a.person.name.localeCompare(b.person.name);
            case 'name-desc':
                return b.person.name.localeCompare(a.person.name);
            default:
                return 0;
        }
    });
    
    renderQuests();
}

function renderQuests() {
    questList.innerHTML = '';
    
    if (filteredQuests.length === 0) {
        showEmpty();
        return;
    }
    
    hideEmpty();
    
    filteredQuests.forEach(quest => {
        const card = createQuestCard(quest);
        questList.appendChild(card);
    });
}

function createQuestCard(quest) {
    const card = document.createElement('div');
    card.className = `quest-card quest-type-${quest.quest_type.toLowerCase().replace(/_/g, '-')}`;
    card.style.cursor = 'pointer';
    
    // Make entire card clickable
    card.addEventListener('click', (e) => {
        // Don't trigger if clicking on a button
        if (e.target.tagName === 'BUTTON' || e.target.closest('button')) {
            return;
        }
        showQuestDetail(quest.quest_id);
    });
    
    const priorityLevel = getPriorityLevel(quest.priority);
    const relationshipType = quest.metadata?.relationship_type || 'unknown';
    
    card.innerHTML = `
        <div class="quest-header">
            <div class="person-info">
                <div class="person-avatar">${getInitials(quest.person.name)}</div>
                <div>
                    <div class="person-name">${escapeHtml(quest.person.name)}</div>
                    <div class="relationship-type">${escapeHtml(relationshipType)}</div>
                </div>
            </div>
            <div class="quest-badges">
                <span class="quest-type-badge">${formatQuestType(quest.quest_type)}</span>
                <span class="priority-badge priority-${priorityLevel}">
                    ${quest.priority.toFixed(1)}
                </span>
            </div>
        </div>
        <div class="quest-title">${escapeHtml(quest.quest_title)}</div>
        <div class="quest-reason">${escapeHtml(quest.reason || '')}</div>
        <div class="quest-actions">
            <button class="btn-secondary" onclick="event.stopPropagation(); showQuestDetail('${quest.quest_id}')">
                View Details
            </button>
            <button class="btn-copy" onclick="event.stopPropagation(); copyMessage('${escapeForJs(quest.suggested_message)}')">
                Copy Message
            </button>
        </div>
    `;
    
    return card;
}

function showQuestDetail(questId) {
    const quest = filteredQuests.find(q => q.quest_id === questId);
    if (!quest) return;
    
    const relationshipStrength = quest.metadata?.relationship_strength || 0;
    const lastInteraction = quest.metadata?.last_interaction_at 
        ? formatDate(quest.metadata.last_interaction_at) 
        : 'Unknown';
    const upcomingEvents = quest.metadata?.upcoming_events || [];
    const openTasks = quest.metadata?.open_tasks || [];
    
    modalBody.innerHTML = `
        <div class="modal-section">
            <div class="person-info" style="margin-bottom: var(--spacing-lg);">
                <div class="person-avatar" style="width: 64px; height: 64px; font-size: 24px;">
                    ${getInitials(quest.person.name)}
                </div>
                <div>
                    <div class="person-name" style="font-size: 24px;">${escapeHtml(quest.person.name)}</div>
                    <div class="relationship-type">${escapeHtml(quest.metadata?.relationship_type || 'unknown')}</div>
                </div>
            </div>
        </div>
        
        <div class="modal-section">
            <div class="modal-section-title">Quest Type</div>
            <div class="modal-section-content">
                <span class="quest-type-badge">${formatQuestType(quest.quest_type)}</span>
                <span class="priority-badge priority-${getPriorityLevel(quest.priority)}" style="margin-left: var(--spacing-sm);">
                    Priority: ${quest.priority.toFixed(1)}
                </span>
            </div>
        </div>
        
        <div class="modal-section">
            <div class="modal-section-title">Quest Title</div>
            <div class="modal-section-content">${escapeHtml(quest.quest_title)}</div>
        </div>
        
        <div class="modal-section">
            <div class="modal-section-title">Explanation</div>
            <div class="modal-section-content">${escapeHtml(quest.quest_explanation)}</div>
        </div>
        
        <div class="modal-section">
            <div class="modal-section-title">Reason</div>
            <div class="modal-section-content">${escapeHtml(quest.reason || 'N/A')}</div>
        </div>
        
        <div class="modal-section">
            <div class="modal-section-title">Suggested Message</div>
            <div class="modal-message-box">${escapeHtml(quest.suggested_message)}</div>
            <button class="btn-copy" onclick="copyMessage('${escapeForJs(quest.suggested_message)}')" style="margin-top: var(--spacing-md); width: 100%;">
                Copy Message to Clipboard
            </button>
        </div>
        
        <div class="modal-section">
            <div class="modal-section-title">Metadata</div>
            <div class="modal-metadata">
                <div class="metadata-item">
                    <div class="metadata-label">Relationship Strength</div>
                    <div class="metadata-value">${(relationshipStrength * 100).toFixed(0)}%</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Last Interaction</div>
                    <div class="metadata-value">${escapeHtml(lastInteraction)}</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Upcoming Events</div>
                    <div class="metadata-value">${upcomingEvents.length}</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Open Tasks</div>
                    <div class="metadata-value">${openTasks.length}</div>
                </div>
            </div>
        </div>
        
        ${upcomingEvents.length > 0 ? `
            <div class="modal-section">
                <div class="modal-section-title">Upcoming Events</div>
                <div class="modal-section-content">
                    ${upcomingEvents.map(event => `
                        <div style="margin-bottom: var(--spacing-sm); padding: var(--spacing-sm); background: var(--bg-secondary); border-radius: var(--radius-md);">
                            <strong>${escapeHtml(event.title || 'Event')}</strong><br>
                            <small>${formatDate(event.date || event.start_date)}</small>
                        </div>
                    `).join('')}
                </div>
            </div>
        ` : ''}
        
        ${openTasks.length > 0 ? `
            <div class="modal-section">
                <div class="modal-section-title">Open Tasks</div>
                <div class="modal-section-content">
                    ${openTasks.map(task => `
                        <div style="margin-bottom: var(--spacing-sm); padding: var(--spacing-sm); background: var(--bg-secondary); border-radius: var(--radius-md);">
                            ${escapeHtml(task.title || task.description || 'Task')}
                        </div>
                    `).join('')}
                </div>
            </div>
        ` : ''}
    `;
    
    questModal.classList.remove('hidden');
}

function closeModal() {
    questModal.classList.add('hidden');
}

// Utility Functions
function getPriorityLevel(priority) {
    if (priority >= 5) return 'high';
    if (priority >= 3) return 'medium';
    return 'low';
}

function formatQuestType(type) {
    return type
        .replace(/_/g, ' ')
        .replace(/\b\w/g, l => l.toUpperCase());
}

function getInitials(name) {
    if (!name) return '?';
    const parts = name.trim().split(/\s+/);
    if (parts.length >= 2) {
        return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
    }
    return name.substring(0, 2).toUpperCase();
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

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function escapeForJs(text) {
    if (!text) return '';
    return text
        .replace(/\\/g, '\\\\')
        .replace(/'/g, "\\'")
        .replace(/"/g, '\\"')
        .replace(/\n/g, '\\n')
        .replace(/\r/g, '\\r');
}

// Copy Message Function (global for onclick)
window.copyMessage = function(message) {
    navigator.clipboard.writeText(message).then(() => {
        showToast('Message copied to clipboard');
    }).catch(err => {
        console.error('Failed to copy:', err);
        showToast('Failed to copy message', true);
    });
};

// Show Quest Detail Function (global for onclick)
window.showQuestDetail = function(questId) {
    showQuestDetail(questId);
};

// State Management Functions
function showLoading() {
    loadingState.classList.remove('hidden');
    questList.innerHTML = '';
}

function hideLoading() {
    loadingState.classList.add('hidden');
}

function showError(message) {
    errorMessage.textContent = message;
    errorState.classList.remove('hidden');
    questList.innerHTML = '';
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

function showToast(message, isError = false) {
    toast.textContent = message;
    toast.classList.remove('hidden');
    toast.classList.add('show');
    
    if (isError) {
        toast.style.background = 'var(--color-priority-high)';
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

