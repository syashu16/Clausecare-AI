/* =====================================================
   ClauseCare - Main JavaScript
   Core functionality for Flask app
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
    
    // File upload
    this.setupFileUpload();
    
    // Button interactions
    this.setupButtonInteractions();
    
    // Window events
    window.addEventListener('scroll', this.handleScroll.bind(this));
    window.addEventListener('resize', this.handleResize.bind(this));
  }

  initializeComponents() {
    // Initialize scroll animations
    this.initializeScrollAnimations();
    
    // Initialize particles
    this.initializeParticles();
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
    }, 1500);
  }

  setupNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');

    navLinks.forEach(link => {
      link.addEventListener('click', (e) => {
        if (link.getAttribute('href').startsWith('#')) {
          e.preventDefault();
          
          // Remove active class from all links
          navLinks.forEach(l => l.classList.remove('active'));
          
          // Add active class to clicked link
          link.classList.add('active');
          
          // Smooth scroll to section
          const targetId = link.getAttribute('href').substring(1);
          const targetSection = document.getElementById(targetId);
          
          if (targetSection) {
            const headerHeight = 80;
            const targetPosition = targetSection.offsetTop - headerHeight;
            
            window.scrollTo({
              top: targetPosition,
              behavior: 'smooth'
            });
          }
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
        analyzeBtn.innerHTML = `
          <i class="fas fa-brain"></i>
          <span>Analyze Document</span>
        `;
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
      
      // Send to Flask backend
      fetch('/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        }
      })
      .then(response => response.json())
      .then(data => {
        this.showAnalysisResults(data);
      })
      .catch(error => {
        console.error('Error:', error);
        this.showNotification('Analysis failed. Please try again.', 'error');
      });
    }
  }

  showAnalysisResults(data) {
    const analyzeBtn = document.getElementById('analyze-btn');
    
    // Update button
    if (analyzeBtn) {
      analyzeBtn.innerHTML = `
        <i class="fas fa-check"></i>
        Analysis Complete
      `;
      analyzeBtn.classList.add('btn-success');
    }

    // Create results container
    let resultsContainer = document.getElementById('analysis-results');
    if (!resultsContainer) {
      resultsContainer = document.createElement('div');
      resultsContainer.id = 'analysis-results';
      resultsContainer.className = 'analysis-results glass-card';
      document.querySelector('.demo-container-large').appendChild(resultsContainer);
    }

    // Show results
    resultsContainer.innerHTML = `
      <div class="analysis-results-demo">
        <div class="result-card success">
          <div class="result-icon">
            <i class="fas fa-shield-alt"></i>
          </div>
          <div class="result-content">
            <h4>Risk Assessment</h4>
            <p>Risk Score: ${data.analysis.risk_score}/10</p>
            <p>Complexity: ${data.analysis.complexity}</p>
          </div>
        </div>
        
        <div class="result-card warning">
          <div class="result-icon">
            <i class="fas fa-exclamation-triangle"></i>
          </div>
          <div class="result-content">
            <h4>Issues Found</h4>
            <ul>
              ${data.analysis.issues.map(issue => `<li>${issue}</li>`).join('')}
            </ul>
          </div>
        </div>
        
        <div class="result-card info">
          <div class="result-icon">
            <i class="fas fa-lightbulb"></i>
          </div>
          <div class="result-content">
            <h4>Recommendations</h4>
            <ul>
              ${data.analysis.recommendations.map(rec => `<li>${rec}</li>`).join('')}
            </ul>
          </div>
        </div>
      </div>
    `;

    // Animate results
    resultsContainer.classList.add('animate-slide-up');
    
    // Show success notification
    this.showNotification('Document analysis completed successfully!', 'success');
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
  }

  handleScroll() {
    const navbar = document.querySelector('.glass-nav');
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

  initializeParticles() {
    const heroSection = document.querySelector('.hero');
    if (!heroSection) return;

    const particlesContainer = document.createElement('div');
    particlesContainer.className = 'particles-container';
    heroSection.appendChild(particlesContainer);

    // Create particles
    for (let i = 0; i < 15; i++) {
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
        <div class="notification-icon">
          <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        </div>
        <div class="notification-message">${message}</div>
        <button class="notification-close">
          <i class="fas fa-times"></i>
        </button>
      </div>
    `;

    // Add to page
    document.body.appendChild(notification);

    // Auto remove after 5 seconds
    setTimeout(() => {
      notification.classList.add('fade-out');
      setTimeout(() => notification.remove(), 300);
    }, 5000);

    // Close button
    notification.querySelector('.notification-close').addEventListener('click', () => {
      notification.classList.add('fade-out');
      setTimeout(() => notification.remove(), 300);
    });
  }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
  new ClauseCareApp();
});