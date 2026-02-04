/**
 * GetYourGuide Clone - Main JavaScript
 * Professional travel booking platform functionality
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // ====================
    // Auto-hide Messages
    // ====================
    const messages = document.querySelectorAll('.alert-dismissible');
    messages.forEach(function(message) {
        setTimeout(function() {
            const closeBtn = message.querySelector('.btn-close');
            if (closeBtn) {
                closeBtn.click();
            }
        }, 5000);
    });
    
    // ====================
    // Navbar Scroll Effect
    // ====================
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 50) {
                navbar.classList.add('shadow-sm');
            } else {
                navbar.classList.remove('shadow-sm');
            }
        });
    }
    
    // ====================
    // Tour Card Hover Effect
    // ====================
    const tourCards = document.querySelectorAll('.tour-card');
    tourCards.forEach(function(card) {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-4px)';
        });
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
    
    // ====================
    // Smooth Scroll for Anchor Links
    // ====================
    document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // ====================
    // Form Validation Enhancement
    // ====================
    const forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
    
    // ====================
    // Date Input Min Date
    // ====================
    const dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(function(input) {
        if (!input.getAttribute('min')) {
            const today = new Date();
            today.setDate(today.getDate() + 1);
            const minDate = today.toISOString().split('T')[0];
            input.setAttribute('min', minDate);
        }
    });
    
    // ====================
    // Dynamic Price Calculator (Booking Form)
    // ====================
    const personsInput = document.getElementById('id_number_of_persons');
    const priceDisplay = document.getElementById('total-price-display');
    const pricePerPerson = document.getElementById('price-per-person');
    
    if (personsInput && priceDisplay && pricePerPerson) {
        const basePrice = parseFloat(pricePerPerson.dataset.price);
        
        function updateTotalPrice() {
            const persons = parseInt(personsInput.value) || 1;
            const total = (basePrice * persons).toFixed(2);
            priceDisplay.textContent = '$' + total;
        }
        
        personsInput.addEventListener('change', updateTotalPrice);
        personsInput.addEventListener('input', updateTotalPrice);
    }
    
    // ====================
    // Search Suggestions (Optional Enhancement)
    // ====================
    const searchInput = document.querySelector('input[name="q"]');
    if (searchInput) {
        let debounceTimer;
        
        searchInput.addEventListener('input', function() {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(function() {
                // Could implement AJAX search suggestions here
            }, 300);
        });
    }
    
    // ====================
    // Lazy Loading Images
    // ====================
    const lazyImages = document.querySelectorAll('img[loading="lazy"]');
    if ('IntersectionObserver' in window) {
        const imageObserver = new IntersectionObserver(function(entries, observer) {
            entries.forEach(function(entry) {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.classList.add('loaded');
                    observer.unobserve(img);
                }
            });
        });
        
        lazyImages.forEach(function(img) {
            imageObserver.observe(img);
        });
    }
    
    // ====================
    // Back to Top Button
    // ====================
    const backToTopBtn = document.createElement('button');
    backToTopBtn.innerHTML = '<i class="bi bi-arrow-up"></i>';
    backToTopBtn.className = 'btn btn-primary btn-lg rounded-circle position-fixed';
    backToTopBtn.style.cssText = 'bottom: 30px; right: 30px; display: none; z-index: 9999; width: 50px; height: 50px;';
    document.body.appendChild(backToTopBtn);
    
    window.addEventListener('scroll', function() {
        if (window.scrollY > 300) {
            backToTopBtn.style.display = 'block';
        } else {
            backToTopBtn.style.display = 'none';
        }
    });
    
    backToTopBtn.addEventListener('click', function() {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
    
    // ====================
    // Rating Stars Interactive
    // ====================
    const ratingInputs = document.querySelectorAll('input[name="rating"]');
    ratingInputs.forEach(function(input) {
        input.addEventListener('change', function() {
            const rating = this.value;
            console.log('Rating selected:', rating);
        });
    });
    
    // ====================
    // Copy to Clipboard (Booking Number)
    // ====================
    const copyButtons = document.querySelectorAll('.copy-btn');
    copyButtons.forEach(function(btn) {
        btn.addEventListener('click', function() {
            const textToCopy = this.dataset.copy;
            navigator.clipboard.writeText(textToCopy).then(function() {
                // Show success message
                const originalText = btn.innerHTML;
                btn.innerHTML = '<i class="bi bi-check"></i> Copied!';
                setTimeout(function() {
                    btn.innerHTML = originalText;
                }, 2000);
            });
        });
    });
    
    // ====================
    // Filter Toggle (Mobile)
    // ====================
    const filterToggle = document.getElementById('filter-toggle');
    const filterSection = document.getElementById('filter-section');
    
    if (filterToggle && filterSection) {
        filterToggle.addEventListener('click', function() {
            filterSection.classList.toggle('d-none');
        });
    }
    
    // ====================
    // Confirm Delete/Cancel Actions
    // ====================
    const confirmActions = document.querySelectorAll('[data-confirm]');
    confirmActions.forEach(function(element) {
        element.addEventListener('click', function(e) {
            const message = this.dataset.confirm || 'Are you sure?';
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });
    
    // ====================
    // Image Gallery Lightbox (Simple)
    // ====================
    const galleryImages = document.querySelectorAll('.gallery-image');
    galleryImages.forEach(function(img) {
        img.addEventListener('click', function() {
            // Simple lightbox implementation
            const lightbox = document.createElement('div');
            lightbox.className = 'position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center';
            lightbox.style.cssText = 'background: rgba(0,0,0,0.9); z-index: 9999; cursor: zoom-out;';
            lightbox.innerHTML = '<img src="' + this.src + '" class="img-fluid" style="max-height: 90vh;">';
            
            lightbox.addEventListener('click', function() {
                this.remove();
            });
            
            document.body.appendChild(lightbox);
        });
    });
    
    // ====================
    // Newsletter Form
    // ====================
    const newsletterForm = document.getElementById('newsletter-form');
    if (newsletterForm) {
        newsletterForm.addEventListener('submit', function(e) {
            e.preventDefault();
            const email = this.querySelector('input[type="email"]').value;
            
            // Show success message
            alert('Thank you for subscribing! You will receive our newsletter at ' + email);
            this.reset();
        });
    }
    
    // ====================
    // Tooltips Initialization (Bootstrap)
    // ====================
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // ====================
    // Popovers Initialization (Bootstrap)
    // ====================
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function(popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
});

// ====================
// Utility Functions
// ====================

/**
 * Format currency
 */
function formatCurrency(amount, currency = 'USD') {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: currency
    }).format(amount);
}

/**
 * Format date
 */
function formatDate(dateString) {
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    return new Date(dateString).toLocaleDateString('en-US', options);
}

/**
 * Debounce function
 */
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

/**
 * AJAX request helper
 */
function ajaxRequest(url, method = 'GET', data = null) {
    return new Promise(function(resolve, reject) {
        const xhr = new XMLHttpRequest();
        xhr.open(method, url, true);
        xhr.setRequestHeader('X-Requested-With', 'XMLHttpRequest');
        
        if (method === 'POST' && data) {
            xhr.setRequestHeader('Content-Type', 'application/x-www-form-urlencoded');
        }
        
        xhr.onload = function() {
            if (xhr.status >= 200 && xhr.status < 300) {
                resolve(xhr.response);
            } else {
                reject(xhr.statusText);
            }
        };
        
        xhr.onerror = () => reject(xhr.statusText);
        xhr.send(data);
    });
}

// ====================
// Export for module usage
// ====================
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        formatCurrency,
        formatDate,
        debounce,
        ajaxRequest
    };
}
