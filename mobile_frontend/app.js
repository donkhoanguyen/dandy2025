// Locket-style Frontend App
// Standalone version - no backend required

// State
let currentPhoto = null;
let currentPhotoUrl = null;
let currentMessage = '';
let selectedContact = 'all';

// DOM Elements
const photoFrame = document.getElementById('photoFrame');
const mainPhoto = document.getElementById('mainPhoto');
const emptyPhoto = document.getElementById('emptyPhoto');
const cameraBtn = document.getElementById('cameraBtn');
const fileInput = document.getElementById('fileInput');
const addMessageBtn = document.getElementById('addMessageBtn');
const sendBtn = document.getElementById('sendBtn');
const cancelBtn = document.getElementById('cancelBtn');
const downloadBtn = document.getElementById('downloadBtn');
const contactsScroll = document.getElementById('contactsScroll');
const messageModal = document.getElementById('messageModal');
const messageInput = document.getElementById('messageInput');
const toast = document.getElementById('toast');
const toastMessage = document.getElementById('toastMessage');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    loadSavedPhoto();
});

// Event Listeners
function setupEventListeners() {
    // Camera
    cameraBtn.addEventListener('click', () => {
        fileInput.click();
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files && e.target.files[0]) {
            const file = e.target.files[0];
            loadPhoto(file);
        }
    });

    // Add message
    addMessageBtn.addEventListener('click', () => {
        messageModal.classList.remove('hidden');
        messageInput.value = currentMessage;
        messageInput.focus();
    });

    document.getElementById('closeMessageModal').addEventListener('click', closeMessageModal);
    document.getElementById('cancelMessageBtn').addEventListener('click', closeMessageModal);
    document.getElementById('saveMessageBtn').addEventListener('click', saveMessage);

    // Actions
    sendBtn.addEventListener('click', sendPhoto);
    cancelBtn.addEventListener('click', cancelPhoto);
    downloadBtn.addEventListener('click', downloadPhoto);

    // Contact selection
    document.querySelectorAll('.contact-item').forEach(item => {
        item.addEventListener('click', () => {
            document.querySelectorAll('.contact-item').forEach(i => i.classList.remove('selected'));
            item.classList.add('selected');
            selectedContact = item.dataset.contact;
        });
    });

    // Close modal on outside click
    messageModal.addEventListener('click', (e) => {
        if (e.target === messageModal) closeMessageModal();
    });
}

// Photo Functions
function loadPhoto(file) {
    const reader = new FileReader();
    reader.onload = (e) => {
        currentPhotoUrl = e.target.result;
        currentPhoto = file;
        
        mainPhoto.src = currentPhotoUrl;
        mainPhoto.classList.remove('hidden');
        emptyPhoto.style.display = 'none';
        
        // Save to localStorage
        localStorage.setItem('currentPhoto', currentPhotoUrl);
        
        showToast('Photo loaded! 📸');
    };
    reader.readAsDataURL(file);
}

function loadSavedPhoto() {
    const saved = localStorage.getItem('currentPhoto');
    if (saved) {
        currentPhotoUrl = saved;
        mainPhoto.src = currentPhotoUrl;
        mainPhoto.classList.remove('hidden');
        emptyPhoto.style.display = 'none';
    }
}

function cancelPhoto() {
    if (confirm('Discard this photo?')) {
        currentPhoto = null;
        currentPhotoUrl = null;
        currentMessage = '';
        mainPhoto.src = '';
        mainPhoto.classList.add('hidden');
        emptyPhoto.style.display = 'flex';
        localStorage.removeItem('currentPhoto');
        showToast('Photo discarded');
    }
}

function sendPhoto() {
    if (!currentPhotoUrl) {
        showToast('No photo to send', 'error');
        return;
    }

    // Simulate sending
    const contactName = document.querySelector('.contact-item.selected .contact-name').textContent;
    showToast(`Sent to ${contactName}! ✈️`);
    
    // Clear after sending
    setTimeout(() => {
        currentPhoto = null;
        currentPhotoUrl = null;
        currentMessage = '';
        mainPhoto.src = '';
        mainPhoto.classList.add('hidden');
        emptyPhoto.style.display = 'flex';
        localStorage.removeItem('currentPhoto');
    }, 1000);
}

function downloadPhoto() {
    if (!currentPhotoUrl) {
        showToast('No photo to download', 'error');
        return;
    }

    const link = document.createElement('a');
    link.href = currentPhotoUrl;
    link.download = `photo-${Date.now()}.jpg`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    showToast('Photo downloaded! 💾');
}

// Message Functions
function closeMessageModal() {
    messageModal.classList.add('hidden');
}

function saveMessage() {
    currentMessage = messageInput.value.trim();
    closeMessageModal();
    
    if (currentMessage) {
        addMessageBtn.textContent = currentMessage.length > 20 
            ? currentMessage.substring(0, 20) + '...' 
            : currentMessage;
        showToast('Message saved! 💬');
    } else {
        addMessageBtn.textContent = 'Add a message';
    }
}

// Utility Functions
function showToast(message, type = 'success') {
    toastMessage.textContent = message;
    toast.classList.remove('hidden');
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

// Prevent default drag behavior
document.addEventListener('dragover', (e) => e.preventDefault());
document.addEventListener('drop', (e) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        loadPhoto(e.dataTransfer.files[0]);
    }
});
