/* =====================================================
   ClauseCare - Main JavaScript
   Core functionality and initialization
===================================================== */

class ClauseCareApp {
  constructor() {
    this.init();
  }

  init() {
    this.setupEventListeners();
    this.initializeComponents();
    this.handlePageLoad();
  }

  setupEventListeners() {
    // Navigation
    this.setupNavigation();
    
    // Mobile menu
    this.setupMobileMenu();
    
    // Smooth scrolling
    this.setupSmoothScrolling();
    
    // File upload
    this.setupFileUpload();
    
    // Language selector
    this.setupLanguageSelector();
    
    // Button interactions
    this.setupButtonInteractions();
    
    // Window events
    window.addEventListener('scroll', this.handleScroll.bind(this));
    window.addEventListener('resize', this.handleResize.bind(this));
    window.addEventListener('load', this.handleWindowLoad.bind(this));
  }

  initializeComponents() {
    // Initialize animations
    this.initializeScrollAnimations();
    
    // Initialize glassmorphism effects
    this.initializeGlassEffects();
    
    // Initialize particles
    this.initializeParticles();
    
    // Initialize demo animations
    this.initializeDemoAnimations();
  }

  handlePageLoad() {
    // Hide loading screen
    setTimeout(() => {
      const loadingScreen = document.getElementById('loading-screen');
      if (loadingScreen) {
        loadingScreen.style.opacity = '0';
        setTimeout(() => {
          loadingScreen.style.display = 'none';
        }, 500);
      }
    }, 2000);

    // Start intro animations
    this.startIntroAnimations();
  }

  setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    const navbar = document.getElementById('navbar');

    navLinks.forEach(link => {
      link.addEventListener('click', (e) => {
        e.preventDefault();
        
        // Remove active class from all links
        navLinks.forEach(l => l.classList.remove('active'));
        
        // Add active class to clicked link
        link.classList.add('active');
        
        // Smooth scroll to section
        const targetId = link.getAttribute('href').substring(1);
        const targetSection = document.getElementById(targetId);
        
        if (targetSection) {
          const headerHeight = navbar.offsetHeight;
          const targetPosition = targetSection.offsetTop - headerHeight;
          
          window.scrollTo({
            top: targetPosition,
            behavior: 'smooth'
          });
        }
      });
    });
  }

  setupMobileMenu() {
    const mobileMenuToggle = document.getElementById('mobile-menu-toggle');
    const navMenu = document.getElementById('nav-menu');

    if (mobileMenuToggle && navMenu) {
      mobileMenuToggle.addEventListener('click', () => {
        navMenu.classList.toggle('active');
        mobileMenuToggle.classList.toggle('active');
        
        // Animate menu toggle
        const spans = mobileMenuToggle.querySelectorAll('span');
        spans.forEach((span, index) => {
          span.style.transform = navMenu.classList.contains('active') 
            ? `rotate(${index === 0 ? 45 : index === 1 ? -45 : 0}deg) translateY(${index === 1 ? -6 : index === 2 ? 6 : 0}px)`
            : 'none';
        });
      });

      // Close menu when clicking outside
      document.addEventListener('click', (e) => {
        if (!mobileMenuToggle.contains(e.target) && !navMenu.contains(e.target)) {
          navMenu.classList.remove('active');
          mobileMenuToggle.classList.remove('active');
        }
      });
    }
  }

  setupSmoothScrolling() {
    // Add smooth scrolling to all anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
      anchor.addEventListener('click', function (e) {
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
  }

  setupFileUpload() {
    const uploadArea = document.getElementById('upload-area');
    const fileInput = document.getElementById('file-input');
    const analyzeBtn = document.getElementById('analyze-btn');

    if (uploadArea && fileInput) {
      // Click to upload
      uploadArea.addEventListener('click', () => {
        fileInput.click();
      });

      // Drag and drop
      uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
      });

      uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
      });

      uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        
        const files = e.dataTransfer.files;
        this.handleFileSelection(files);
      });

      // File input change
      fileInput.addEventListener('change', (e) => {
        this.handleFileSelection(e.target.files);
      });
    }

    // Analyze button
    if (analyzeBtn) {
      analyzeBtn.addEventListener('click', () => {
        this.analyzeDocument();
      });
    }
  }

  handleFileSelection(files) {
    if (files.length > 0) {
      const file = files[0];
      const uploadArea = document.getElementById('upload-area');
      const analyzeBtn = document.getElementById('analyze-btn');
      
      // Update UI
      uploadArea.innerHTML = `
        <div class="upload-icon">
          <i class="fas fa-file-pdf"></i>
        </div>
        <div class="upload-text">
          <h4>${file.name}</h4>
          <p>Size: ${this.formatFileSize(file.size)}</p>
          <small>Ready for analysis</small>
        </div>
      `;
      
      // Enable analyze button
      if (analyzeBtn) {
        analyzeBtn.disabled = false;
        analyzeBtn.classList.add('animate-pulse');
      }
    }
  }

  analyzeDocument() {
    const analyzeBtn = document.getElementById('analyze-btn');
    
    if (analyzeBtn) {
      // Show loading state
      analyzeBtn.innerHTML = `
        <div class="loading-dots">
          <span></span>
          <span></span>
          <span></span>
        </div>
        Analyzing...
      `;
      analyzeBtn.disabled = true;
      
      // Simulate analysis process
      setTimeout(() => {
        this.showAnalysisResults();
      }, 3000);
    }
  }

  showAnalysisResults() {
    // This would normally show real analysis results
    // For demo purposes, we'll show a success message
    this.showNotification('Analysis complete! Check your results below.', 'success');
    
    const analyzeBtn = document.getElementById('analyze-btn');
    if (analyzeBtn) {
      analyzeBtn.innerHTML = `
        <i class="fas fa-check"></i>
        Analysis Complete
      `;
      analyzeBtn.classList.add('btn-success');
    }
  }

  setupLanguageSelector() {
    const languageBtn = document.getElementById('language-btn');
    
    if (languageBtn) {
      languageBtn.addEventListener('click', () => {
        this.showLanguageMenu();
      });
    }
  }

  showLanguageMenu() {
    const languages = [
      { code: 'en', name: 'English', native: 'English' },
      { code: 'hi', name: 'Hindi', native: 'हिन्दी' },
      { code: 'ta', name: 'Tamil', native: 'தமிழ்' },
      { code: 'te', name: 'Telugu', native: 'తెలుగు' },
      { code: 'bn', name: 'Bengali', native: 'বাংলা' },
      { code: 'mr', name: 'Marathi', native: 'मराठी' },
      { code: 'gu', name: 'Gujarati', native: 'ગુજરાતી' },
      { code: 'kn', name: 'Kannada', native: 'ಕನ್ನಡ' },
      { code: 'ml', name: 'Malayalam', native: 'മലയാളം' }
    ];

    // Create language dropdown (implement as needed)
    console.log('Language menu:', languages);
  }

  setupButtonInteractions() {
    // Demo button
    const tryDemoBtn = document.getElementById('try-demo-btn');
    if (tryDemoBtn) {
      tryDemoBtn.addEventListener('click', () => {
        document.getElementById('demo').scrollIntoView({ behavior: 'smooth' });
      });
    }

    // Upload document button
    const uploadDocBtn = document.getElementById('upload-doc-btn');
    if (uploadDocBtn) {
      uploadDocBtn.addEventListener('click', () => {
        document.getElementById('demo').scrollIntoView({ behavior: 'smooth' });
      });
    }

    // Get started button
    const getStartedBtn = document.getElementById('get-started-btn');
    if (getStartedBtn) {
      getStartedBtn.addEventListener('click', () => {
        document.getElementById('demo').scrollIntoView({ behavior: 'smooth' });
      });
    }

    // Feature action buttons
    document.querySelectorAll('.feature-action').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const feature = e.target.closest('.feature-card').dataset.feature;
        this.handleFeatureAction(feature);
      });
    });
  }

  handleFeatureAction(feature) {
    switch (feature) {
      case 'document-processing':
        this.showDocumentProcessingDemo();
        break;
      case 'risk-assessment':
        this.showRiskAssessmentDemo();
        break;
      case 'translation':
        this.showTranslationDemo();
        break;
      case 'simplification':
        this.showSimplificationDemo();
        break;
      case 'qa-system':
        this.showQADemo();
        break;
      case 'negotiate-ai':
        this.showNegotiationDemo();
        break;
      default:
        document.getElementById('demo').scrollIntoView({ behavior: 'smooth' });
    }
  }

  handleScroll() {
    const navbar = document.getElementById('navbar');
    const scrolled = window.scrollY > 50;
    
    if (navbar) {
      navbar.classList.toggle('scrolled', scrolled);
    }

    // Update active navigation link
    this.updateActiveNavLink();
    
    // Trigger scroll animations
    this.triggerScrollAnimations();
  }

  updateActiveNavLink() {
    const sections = document.querySelectorAll('section[id]');
    const navLinks = document.querySelectorAll('.nav-link');
    const scrollPosition = window.scrollY + 100;

    sections.forEach(section => {
      const sectionTop = section.offsetTop;
      const sectionHeight = section.offsetHeight;
      const sectionId = section.getAttribute('id');

      if (scrollPosition >= sectionTop && scrollPosition < sectionTop + sectionHeight) {
        navLinks.forEach(link => {
          link.classList.remove('active');
          if (link.getAttribute('href') === `#${sectionId}`) {
            link.classList.add('active');
          }
        });
      }
    });
  }

  triggerScrollAnimations() {
    const elements = document.querySelectorAll('.scroll-reveal, .scroll-reveal-left, .scroll-reveal-right, .scroll-reveal-scale');
    
    elements.forEach(element => {
      const elementTop = element.getBoundingClientRect().top;
      const elementVisible = 150;
      
      if (elementTop < window.innerHeight - elementVisible) {
        element.classList.add('revealed');
      }
    });
  }

  handleResize() {
    // Handle window resize events
    this.updateParticles();
  }

  handleWindowLoad() {
    // Handle window load events
    this.initializeScrollAnimations();
  }

  initializeScrollAnimations() {
    // Add scroll reveal classes to elements
    const elementsToAnimate = [
      '.hero-text',
      '.hero-visual',
      '.section-header',
      '.feature-card',
      '.step-card',
      '.demo-container-large'
    ];

    elementsToAnimate.forEach(selector => {
      document.querySelectorAll(selector).forEach((element, index) => {
        element.classList.add('scroll-reveal');
        element.style.animationDelay = `${index * 0.1}s`;
      });
    });
  }

  initializeGlassEffects() {
    // Add enhanced glass effects to cards
    document.querySelectorAll('.glass-card').forEach(card => {
      card.addEventListener('mouseenter', () => {
        card.classList.add('glass-enhanced');
      });

      card.addEventListener('mouseleave', () => {
        card.classList.remove('glass-enhanced');
      });
    });
  }

  initializeParticles() {
    const particlesContainer = document.createElement('div');
    particlesContainer.className = 'particles-container';
    document.querySelector('.hero').appendChild(particlesContainer);

    // Create particles
    for (let i = 0; i < 20; i++) {
      this.createParticle(particlesContainer);
    }
  }

  createParticle(container) {
    const particle = document.createElement('div');
    particle.className = 'particle';
    
    const size = Math.random() * 4 + 2;
    const left = Math.random() * 100;
    const delay = Math.random() * 10;
    
    particle.style.width = `${size}px`;
    particle.style.height = `${size}px`;
    particle.style.left = `${left}%`;
    particle.style.animationDelay = `${delay}s`;
    
    container.appendChild(particle);
    
    // Remove and recreate particle after animation
    setTimeout(() => {
      if (particle.parentNode) {
        particle.remove();
        this.createParticle(container);
      }
    }, 10000 + delay * 1000);
  }

  updateParticles() {
    // Update particle positions on resize
    const particles = document.querySelectorAll('.particle');
    particles.forEach(particle => {
      const left = Math.random() * 100;
      particle.style.left = `${left}%`;
    });
  }

  initializeDemoAnimations() {
    // Start demo container animations
    const demoItems = document.querySelectorAll('.analysis-item');
    demoItems.forEach((item, index) => {
      setTimeout(() => {
        item.classList.add('animate-slide-up');
      }, (index + 1) * 500);
    });
  }

  startIntroAnimations() {
    // Hero text animation
    const heroTitle = document.querySelector('.hero-title');
    const heroDescription = document.querySelector('.hero-description');
    const heroStats = document.querySelector('.hero-stats');
    const heroActions = document.querySelector('.hero-actions');
    
    setTimeout(() => heroTitle?.classList.add('animate-slide-up'), 300);
    setTimeout(() => heroDescription?.classList.add('animate-slide-up'), 600);
    setTimeout(() => heroStats?.classList.add('animate-slide-up'), 900);
    setTimeout(() => heroActions?.classList.add('animate-slide-up'), 1200);
  }

  // Demo functions
  showDocumentProcessingDemo() {
    this.showNotification('Document Processing Demo - Upload a file to see OCR and NLP in action!', 'info');
    document.getElementById('demo').scrollIntoView({ behavior: 'smooth' });
  }

  showRiskAssessmentDemo() {
    this.showNotification('Risk Assessment Demo - See how AI identifies potential legal risks!', 'info');
    document.getElementById('demo').scrollIntoView({ behavior: 'smooth' });
  }

  showTranslationDemo() {
    this.showNotification('Translation Demo - Experience multilingual legal document translation!', 'info');
    document.getElementById('demo').scrollIntoView({ behavior: 'smooth' });
  }

  showSimplificationDemo() {
    this.showNotification('Text Simplification Demo - Watch complex legal text become plain English!', 'info');
    document.getElementById('demo').scrollIntoView({ behavior: 'smooth' });
  }

  showQADemo() {
    this.showNotification('Q&A Demo - Ask questions about your legal documents!', 'info');
    document.getElementById('demo').scrollIntoView({ behavior: 'smooth' });
  }

  showNegotiationDemo() {
    this.showNotification('NegotiateAI Demo - Get AI-powered negotiation assistance!', 'info');
    document.getElementById('demo').scrollIntoView({ behavior: 'smooth' });
  }

  // Utility functions
  formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }

  showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
      <div class="notification-content">
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        <span>${message}</span>
        <button class="notification-close">
          <i class="fas fa-times"></i>
        </button>
      </div>
    `;

    // Add to page
    document.body.appendChild(notification);

    // Auto remove after 5 seconds
    setTimeout(() => {
      notification.remove();
    }, 5000);

    // Close button
    notification.querySelector('.notification-close').addEventListener('click', () => {
      notification.remove();
    });
  }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
  new ClauseCareApp();
});

// Export for use in other modules
window.ClauseCareApp = ClauseCareApp;