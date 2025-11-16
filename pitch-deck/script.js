// Slide Navigation
let currentSlide = 1;
const totalSlides = document.querySelectorAll('.slide').length;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    updateSlide();
    updateProgress();
    
    // Show keyboard hint briefly
    const hint = document.getElementById('keyboardHint');
    hint.classList.add('show');
    setTimeout(() => {
        hint.classList.remove('show');
    }, 3000);
});

// Navigation Functions
function goToSlide(slideNumber) {
    if (slideNumber < 1) slideNumber = 1;
    if (slideNumber > totalSlides) slideNumber = totalSlides;
    
    currentSlide = slideNumber;
    updateSlide();
    updateProgress();
}

function nextSlide() {
    if (currentSlide < totalSlides) {
        goToSlide(currentSlide + 1);
    }
}

function prevSlide() {
    if (currentSlide > 1) {
        goToSlide(currentSlide - 1);
    }
}

function updateSlide() {
    // Hide all slides
    document.querySelectorAll('.slide').forEach(slide => {
        slide.classList.remove('active');
    });
    
    // Show current slide
    const activeSlide = document.querySelector(`[data-slide="${currentSlide}"]`);
    if (activeSlide) {
        activeSlide.classList.add('active');
    }
    
    // Update counter
    document.getElementById('currentSlide').textContent = currentSlide;
    document.getElementById('totalSlides').textContent = totalSlides;
    
    // Update nav buttons
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    
    prevBtn.disabled = currentSlide === 1;
    nextBtn.disabled = currentSlide === totalSlides;
}

function updateProgress() {
    const progress = (currentSlide / totalSlides) * 100;
    document.getElementById('progressFill').style.width = `${progress}%`;
}

// Button Event Listeners
document.getElementById('nextBtn').addEventListener('click', nextSlide);
document.getElementById('prevBtn').addEventListener('click', prevSlide);

// Keyboard Navigation
document.addEventListener('keydown', (e) => {
    switch(e.key) {
        case 'ArrowRight':
        case ' ':
        case 'PageDown':
            e.preventDefault();
            nextSlide();
            break;
        case 'ArrowLeft':
        case 'PageUp':
            e.preventDefault();
            prevSlide();
            break;
        case 'Home':
            e.preventDefault();
            goToSlide(1);
            break;
        case 'End':
            e.preventDefault();
            goToSlide(totalSlides);
            break;
    }
});

// Touch/Swipe Support
let touchStartX = 0;
let touchEndX = 0;

document.addEventListener('touchstart', (e) => {
    touchStartX = e.changedTouches[0].screenX;
}, { passive: true });

document.addEventListener('touchend', (e) => {
    touchEndX = e.changedTouches[0].screenX;
    handleSwipe();
}, { passive: true });

function handleSwipe() {
    const swipeThreshold = 50;
    const diff = touchStartX - touchEndX;
    
    if (Math.abs(diff) > swipeThreshold) {
        if (diff > 0) {
            // Swipe left - next slide
            nextSlide();
        } else {
            // Swipe right - previous slide
            prevSlide();
        }
    }
}

// Click on slide to advance (optional)
document.querySelectorAll('.slide').forEach(slide => {
    slide.addEventListener('click', (e) => {
        // Only advance if clicking on the slide content, not on interactive elements
        if (e.target === slide || e.target.classList.contains('slide-content')) {
            const rect = slide.getBoundingClientRect();
            const clickX = e.clientX - rect.left;
            const slideWidth = rect.width;
            
            // Click on right half = next, left half = previous
            if (clickX > slideWidth / 2) {
                nextSlide();
            } else {
                prevSlide();
            }
        }
    });
});

// Fullscreen support
function toggleFullscreen() {
    if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen().catch(err => {
            console.log('Error attempting to enable fullscreen:', err);
        });
    } else {
        document.exitFullscreen();
    }
}

// Press 'F' for fullscreen
document.addEventListener('keydown', (e) => {
    if (e.key === 'f' || e.key === 'F') {
        if (e.target.tagName !== 'INPUT' && e.target.tagName !== 'TEXTAREA') {
            toggleFullscreen();
        }
    }
});

// Auto-hide navigation after inactivity
let navTimeout;
function resetNavTimeout() {
    clearTimeout(navTimeout);
    const navControls = document.querySelector('.nav-controls');
    navControls.style.opacity = '1';
    
    navTimeout = setTimeout(() => {
        navControls.style.opacity = '0.3';
        navControls.style.transition = 'opacity 0.5s ease';
    }, 3000);
}

// Reset timeout on mouse movement
document.addEventListener('mousemove', resetNavTimeout);
resetNavTimeout();

// Presentation mode indicator
let isPresenting = false;
document.addEventListener('keydown', (e) => {
    if (e.key === 'p' || e.key === 'P') {
        if (e.target.tagName !== 'INPUT' && e.target.tagName !== 'TEXTAREA') {
            isPresenting = !isPresenting;
            const hint = document.getElementById('keyboardHint');
            if (isPresenting) {
                hint.textContent = 'Presentation Mode: Use ← → to navigate';
                hint.classList.add('show');
                setTimeout(() => hint.classList.remove('show'), 2000);
            }
        }
    }
});

// Export slide number for external control
window.pitchDeck = {
    goToSlide,
    nextSlide,
    prevSlide,
    getCurrentSlide: () => currentSlide,
    getTotalSlides: () => totalSlides
};

