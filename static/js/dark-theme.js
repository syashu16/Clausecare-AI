// ClauseCare - LakshayAI Inspired Dark Theme JavaScript
document.addEventListener('DOMContentLoaded', function() {
    
    // Initialize all components
    initNavigation();
    initFileUpload();
    initScrollEffects();
    initAnimations();
    initButtons();
    
    // Navigation functionality
    function initNavigation() {
        const mobileMenuBtn = document.getElementById('mobile-menu-btn');
        const mobileMenu = document.getElementById('mobile-menu');
        
        if (mobileMenuBtn && mobileMenu) {
            mobileMenuBtn.addEventListener('click', function() {
                const icon = this.querySelector('i');
                
                mobileMenu.classList.toggle('hidden');
                icon.classList.toggle('fa-bars');
                icon.classList.toggle('fa-times');
            });
        }
        
        // Smooth scrolling for anchor links
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function(e) {
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    // Close mobile menu if open
                    if (mobileMenu && !mobileMenu.classList.contains('hidden')) {
                        mobileMenu.classList.add('hidden');
                        mobileMenuBtn.querySelector('i').classList.replace('fa-times', 'fa-bars');
                    }
                    
                    // Smooth scroll to target
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
        
        // Navbar scroll effect
        window.addEventListener('scroll', function() {
            const navbar = document.querySelector('.navbar');
            if (navbar) {
                if (window.scrollY > 100) {
                    navbar.style.background = 'rgba(2, 6, 23, 0.95)';
                    navbar.style.borderBottom = '1px solid rgba(148, 163, 184, 0.2)';
                } else {
                    navbar.style.background = 'rgba(2, 6, 23, 0.9)';
                    navbar.style.borderBottom = '1px solid rgba(148, 163, 184, 0.1)';
                }
            }
        });
    }
    
    // File Upload Functionality
    function initFileUpload() {
        const uploadArea = document.getElementById('upload-area');
        const fileInput = document.getElementById('file-input');
        const analyzeBtn = document.getElementById('analyze-btn');
        
        if (uploadArea && fileInput) {
            // Click to upload
            uploadArea.addEventListener('click', function() {
                fileInput.click();
            });
            
            // Drag and drop
            uploadArea.addEventListener('dragover', function(e) {
                e.preventDefault();
                this.style.borderColor = '#3b82f6';
                this.style.background = 'rgba(59, 130, 246, 0.1)';
            });
            
            uploadArea.addEventListener('dragleave', function(e) {
                e.preventDefault();
                this.style.borderColor = '#475569';
                this.style.background = 'transparent';
            });
            
            uploadArea.addEventListener('drop', function(e) {
                e.preventDefault();
                this.style.borderColor = '#475569';
                this.style.background = 'transparent';
                
                const files = e.dataTransfer.files;
                if (files.length > 0) {
                    handleFileSelect(files[0]);
                }
            });
            
            // File input change
            fileInput.addEventListener('change', function(e) {
                if (e.target.files.length > 0) {
                    handleFileSelect(e.target.files[0]);
                }
            });
        }
        
        function handleFileSelect(file) {
            // Validate file type
            const allowedTypes = ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];
            if (!allowedTypes.includes(file.type)) {
                showNotification('Please select a PDF or DOC file', 'error');
                return;
            }
            
            // Validate file size (10MB)
            if (file.size > 10 * 1024 * 1024) {
                showNotification('File size should be less than 10MB', 'error');
                return;
            }
            
            // Update UI
            const uploadIcon = uploadArea.querySelector('i');
            const uploadText = uploadArea.querySelector('h4');
            const uploadSubtext = uploadArea.querySelector('p');
            
            if (uploadIcon) uploadIcon.className = 'fas fa-file-check text-green-400 text-2xl';
            if (uploadText) uploadText.textContent = file.name;
            if (uploadSubtext) uploadSubtext.textContent = `${(file.size / 1024 / 1024).toFixed(2)} MB • Ready to analyze`;
            
            // Enable analyze button
            if (analyzeBtn) {
                analyzeBtn.disabled = false;
                analyzeBtn.querySelector('span').textContent = 'Analyze Document';
                analyzeBtn.classList.add('hover:shadow-lg', 'hover:shadow-blue-500/25');
            }
            
            showNotification('Document uploaded successfully!', 'success');
        }
    }
    
    // Scroll Effects
    function initScrollEffects() {
        // Parallax effect for floating orbs
        window.addEventListener('scroll', function() {
            const scrolled = window.pageYOffset;
            const parallax = scrolled * 0.5;
            
            document.querySelectorAll('.floating-orb').forEach((orb, index) => {
                const speed = 0.1 + (index * 0.05);
                orb.style.transform = `translateY(${scrolled * speed}px)`;
            });
        });
        
        // Fade in animation on scroll
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };
        
        const observer = new IntersectionObserver(function(entries) {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }
            });
        }, observerOptions);
        
        // Observe all cards and sections
        document.querySelectorAll('.glass-card, .card').forEach(card => {
            card.style.opacity = '0';
            card.style.transform = 'translateY(20px)';
            card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
            observer.observe(card);
        });
    }
    
    // Animation utilities
    function initAnimations() {
        // Add stagger animation to feature cards
        const featureCards = document.querySelectorAll('.glass-card');
        featureCards.forEach((card, index) => {
            card.style.animationDelay = `${index * 0.1}s`;
        });
        
        // Typewriter effect for hero text (if needed)
        const heroTitle = document.querySelector('.hero h1');
        if (heroTitle) {
            // Add typing animation class if desired
            heroTitle.classList.add('animate-fadeIn');
        }
        
        // Counter animation for stats
        const statsNumbers = document.querySelectorAll('.stat-number, [class*="text-2xl font-bold"]');
        statsNumbers.forEach(stat => {
            if (stat.textContent.match(/\d+/)) {
                animateCounter(stat);
            }
        });
    }
    
    // Button interactions
    function initButtons() {
        // Demo button
        const tryDemoBtn = document.getElementById('try-demo-btn');
        if (tryDemoBtn) {
            tryDemoBtn.addEventListener('click', function() {
                // Scroll to demo section
                const demoSection = document.getElementById('demo');
                if (demoSection) {
                    demoSection.scrollIntoView({ behavior: 'smooth' });
                } else {
                    // Navigate to demo page if no section exists
                    window.location.href = '/demo';
                }
            });
        }
        
        // Upload document button
        const uploadDocBtn = document.getElementById('upload-doc-btn');
        if (uploadDocBtn) {
            uploadDocBtn.addEventListener('click', function() {
                const uploadSection = document.getElementById('demo');
                if (uploadSection) {
                    uploadSection.scrollIntoView({ behavior: 'smooth' });
                } else {
                    window.location.href = '/upload';
                }
            });
        }
        
        // Analyze button
        const analyzeBtn = document.getElementById('analyze-btn');
        if (analyzeBtn) {
            analyzeBtn.addEventListener('click', function() {
                if (!this.disabled) {
                    startAnalysis();
                }
            });
        }
        
        // Get started button
        const getStartedBtn = document.getElementById('get-started-btn');
        if (getStartedBtn) {
            getStartedBtn.addEventListener('click', function() {
                window.location.href = '/upload';
            });
        }
        
        // Add ripple effect to buttons
        document.querySelectorAll('.btn').forEach(button => {
            button.addEventListener('click', createRipple);
        });
    }
    
    // Helper Functions
    
    function showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `fixed top-4 right-4 z-50 px-6 py-3 rounded-xl text-white font-medium shadow-lg transform translate-x-full opacity-0 transition-all duration-300`;
        
        // Set color based on type
        switch (type) {
            case 'success':
                notification.classList.add('bg-green-500');
                break;
            case 'error':
                notification.classList.add('bg-red-500');
                break;
            case 'warning':
                notification.classList.add('bg-orange-500');
                break;
            default:
                notification.classList.add('bg-blue-500');
        }
        
        notification.textContent = message;
        document.body.appendChild(notification);
        
        // Animate in
        setTimeout(() => {
            notification.classList.remove('translate-x-full', 'opacity-0');
        }, 100);
        
        // Animate out and remove
        setTimeout(() => {
            notification.classList.add('translate-x-full', 'opacity-0');
            setTimeout(() => {
                document.body.removeChild(notification);
            }, 300);
        }, 3000);
    }
    
    function createRipple(event) {
        const button = event.currentTarget;
        const circle = document.createElement('span');
        const diameter = Math.max(button.clientWidth, button.clientHeight);
        const radius = diameter / 2;
        
        circle.style.width = circle.style.height = `${diameter}px`;
        circle.style.left = `${event.clientX - button.offsetLeft - radius}px`;
        circle.style.top = `${event.clientY - button.offsetTop - radius}px`;
        circle.classList.add('ripple');
        
        const ripple = button.getElementsByClassName('ripple')[0];
        if (ripple) {
            ripple.remove();
        }
        
        button.appendChild(circle);
    }
    
    function animateCounter(element) {
        const target = parseInt(element.textContent.replace(/\D/g, ''));
        const duration = 2000;
        const step = target / (duration / 16);
        let current = 0;
        
        const timer = setInterval(() => {
            current += step;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            
            const suffix = element.textContent.replace(/\d/g, '').replace(/\+/g, '');
            element.textContent = Math.floor(current) + suffix;
        }, 16);
    }
    
    function startAnalysis() {
        const analyzeBtn = document.getElementById('analyze-btn');
        const uploadArea = document.getElementById('upload-area');
        
        if (analyzeBtn) {
            // Update button state
            analyzeBtn.disabled = true;
            analyzeBtn.innerHTML = `
                <div class="animate-spin w-5 h-5 border-2 border-white border-t-transparent rounded-full"></div>
                <span>Analyzing...</span>
            `;
            
            // Simulate analysis process
            setTimeout(() => {
                showAnalysisResults();
            }, 3000);
        }
    }
    
    function showAnalysisResults() {
        const analyzeBtn = document.getElementById('analyze-btn');
        
        // Create results container
        const resultsContainer = document.createElement('div');
        resultsContainer.className = 'mt-8 space-y-4';
        resultsContainer.innerHTML = `
            <div class="glass-card rounded-xl p-6 border border-slate-800/50">
                <h3 class="text-xl font-bold text-white mb-4">Analysis Results</h3>
                <div class="space-y-3">
                    <div class="flex items-center justify-between p-3 bg-green-500/10 border border-green-500/20 rounded-lg">
                        <div class="flex items-center space-x-3">
                            <i class="fas fa-shield-check text-green-400"></i>
                            <span class="text-green-400 font-medium">Risk Score</span>
                        </div>
                        <span class="text-green-400 font-semibold">Low Risk (8.2/10)</span>
                    </div>
                    
                    <div class="flex items-center justify-between p-3 bg-orange-500/10 border border-orange-500/20 rounded-lg">
                        <div class="flex items-center space-x-3">
                            <i class="fas fa-exclamation-triangle text-orange-400"></i>
                            <span class="text-orange-400 font-medium">Issues Found</span>
                        </div>
                        <span class="text-orange-400 font-semibold">2 Minor Issues</span>
                    </div>
                    
                    <div class="flex items-center justify-between p-3 bg-blue-500/10 border border-blue-500/20 rounded-lg">
                        <div class="flex items-center space-x-3">
                            <i class="fas fa-language text-blue-400"></i>
                            <span class="text-blue-400 font-medium">Translation Available</span>
                        </div>
                        <span class="text-blue-400 font-semibold">हिंदी, ગુજરાતી, தமிழ்</span>
                    </div>
                </div>
                
                <div class="mt-6 flex gap-4">
                    <button class="btn btn-primary">
                        <i class="fas fa-download mr-2"></i>
                        Download Report
                    </button>
                    <button class="btn btn-secondary">
                        <i class="fas fa-eye mr-2"></i>
                        View Details
                    </button>
                </div>
            </div>
        `;
        
        // Add results to page
        const demoContainer = document.querySelector('.demo-container, .max-w-4xl');
        if (demoContainer) {
            demoContainer.appendChild(resultsContainer);
        }
        
        // Reset analyze button
        if (analyzeBtn) {
            analyzeBtn.disabled = false;
            analyzeBtn.innerHTML = `
                <i class="fas fa-brain mr-2"></i>
                <span>Analyze Another Document</span>
            `;
        }
        
        showNotification('Analysis completed successfully!', 'success');
        
        // Scroll to results
        resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
});

// Add CSS for ripple effect
const style = document.createElement('style');
style.textContent = `
    .ripple {
        position: absolute;
        border-radius: 50%;
        background-color: rgba(255, 255, 255, 0.3);
        transform: scale(0);
        animation: ripple-animation 0.6s linear;
        pointer-events: none;
    }
    
    @keyframes ripple-animation {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
    
    .btn {
        position: relative;
        overflow: hidden;
    }
    
    .animate-fadeIn {
        animation: fadeIn 1s ease-in-out;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }
`;
document.head.appendChild(style);