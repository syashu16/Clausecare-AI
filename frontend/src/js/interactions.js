/* =====================================================
   ClauseCare - Interactive Elements
   Enhanced user interactions and dynamic components
===================================================== */

class InteractiveElements {
  constructor() {
    this.init();
  }

  init() {
    this.setupGlassInteractions();
    this.setupCardInteractions();
    this.setupFormInteractions();
    this.setupDemoInteractions();
    this.setupAdvancedEffects();
    this.initializeTooltips();
    this.setupKeyboardNavigation();
  }

  setupGlassInteractions() {
    // Enhanced glass morphism effects
    document.querySelectorAll('.glass-card, .glass-nav, .glass-hero').forEach(element => {
      // Mouse move effect
      element.addEventListener('mousemove', (e) => {
        this.createGlassRipple(element, e);
      });

      // Enhanced hover effect
      element.addEventListener('mouseenter', () => {
        element.style.transform = 'translateY(-5px) scale(1.02)';
        element.style.boxShadow = `
          0 25px 50px rgba(0, 0, 0, 0.15),
          0 15px 35px rgba(138, 43, 226, 0.1),
          inset 0 1px 0 rgba(255, 255, 255, 0.3)
        `;
      });

      element.addEventListener('mouseleave', () => {
        element.style.transform = 'translateY(0) scale(1)';
        element.style.boxShadow = `
          0 15px 30px rgba(0, 0, 0, 0.1),
          0 5px 15px rgba(138, 43, 226, 0.05),
          inset 0 1px 0 rgba(255, 255, 255, 0.2)
        `;
      });
    });
  }

  createGlassRipple(element, event) {
    const rect = element.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;

    // Create ripple element
    const ripple = document.createElement('div');
    ripple.className = 'glass-ripple';
    ripple.style.cssText = `
      position: absolute;
      left: ${x}px;
      top: ${y}px;
      width: 0;
      height: 0;
      background: radial-gradient(circle, rgba(255, 255, 255, 0.3) 0%, transparent 70%);
      border-radius: 50%;
      pointer-events: none;
      z-index: 1000;
      animation: rippleEffect 0.6s ease-out forwards;
    `;

    element.style.position = 'relative';
    element.appendChild(ripple);

    // Remove ripple after animation
    setTimeout(() => {
      ripple.remove();
    }, 600);
  }

  setupCardInteractions() {
    // Feature card interactions
    document.querySelectorAll('.feature-card').forEach((card, index) => {
      // Tilt effect
      card.addEventListener('mousemove', (e) => {
        this.applyTiltEffect(card, e);
      });

      card.addEventListener('mouseleave', () => {
        this.resetTiltEffect(card);
      });

      // Click interaction
      card.addEventListener('click', () => {
        this.animateCardClick(card);
      });

      // Stagger animation delay
      card.style.animationDelay = `${index * 0.1}s`;
    });

    // Step card interactions
    document.querySelectorAll('.step-card').forEach((card, index) => {
      card.addEventListener('mouseenter', () => {
        this.highlightStep(card, index);
      });

      card.addEventListener('mouseleave', () => {
        this.resetStepHighlight(card);
      });
    });
  }

  applyTiltEffect(element, event) {
    const rect = element.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;
    
    const rotateX = (event.clientY - centerY) / 10;
    const rotateY = (centerX - event.clientX) / 10;

    element.style.transform = `
      perspective(1000px) 
      rotateX(${rotateX}deg) 
      rotateY(${rotateY}deg) 
      translateZ(10px)
    `;
  }

  resetTiltEffect(element) {
    element.style.transform = 'perspective(1000px) rotateX(0) rotateY(0) translateZ(0)';
  }

  animateCardClick(card) {
    card.style.transform = 'scale(0.95)';
    setTimeout(() => {
      card.style.transform = 'scale(1)';
    }, 150);
  }

  highlightStep(card, index) {
    // Add glow effect
    card.style.boxShadow = `
      0 0 30px rgba(138, 43, 226, 0.4),
      0 10px 20px rgba(0, 0, 0, 0.1)
    `;

    // Animate step number
    const stepNumber = card.querySelector('.step-number');
    if (stepNumber) {
      stepNumber.style.transform = 'scale(1.2) rotate(5deg)';
      stepNumber.style.background = 'linear-gradient(135deg, #8a2be2, #9966cc)';
    }

    // Show connecting line animation
    this.animateStepConnection(index);
  }

  resetStepHighlight(card) {
    card.style.boxShadow = '0 10px 30px rgba(0, 0, 0, 0.1)';

    const stepNumber = card.querySelector('.step-number');
    if (stepNumber) {
      stepNumber.style.transform = 'scale(1) rotate(0deg)';
      stepNumber.style.background = 'linear-gradient(135deg, #667eea, #764ba2)';
    }
  }

  animateStepConnection(index) {
    // This would animate connection lines between steps
    // Implementation depends on your specific design
    console.log(`Animating connection for step ${index + 1}`);
  }

  setupFormInteractions() {
    // Enhanced file upload interactions
    const uploadArea = document.getElementById('upload-area');
    if (uploadArea) {
      // Drag and drop with visual feedback
      uploadArea.addEventListener('dragenter', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-enter');
        this.showUploadPreview();
      });

      uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
      });

      uploadArea.addEventListener('dragleave', (e) => {
        e.preventDefault();
        if (!uploadArea.contains(e.relatedTarget)) {
          uploadArea.classList.remove('drag-enter', 'drag-over');
          this.hideUploadPreview();
        }
      });

      uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-enter', 'drag-over');
        this.handleFileDrop(e);
      });
    }

    // Language selector interactions
    this.setupLanguageSelector();

    // Search functionality
    this.setupSearchInteractions();
  }

  showUploadPreview() {
    const uploadArea = document.getElementById('upload-area');
    if (uploadArea) {
      uploadArea.innerHTML = `
        <div class="upload-preview">
          <div class="upload-icon animate-bounce">
            <i class="fas fa-cloud-upload-alt"></i>
          </div>
          <div class="upload-text">
            <h4>Drop your document here</h4>
            <p>PDF, DOC, DOCX files supported</p>
          </div>
        </div>
      `;
    }
  }

  hideUploadPreview() {
    const uploadArea = document.getElementById('upload-area');
    if (uploadArea && !uploadArea.querySelector('.upload-success')) {
      uploadArea.innerHTML = `
        <div class="upload-icon">
          <i class="fas fa-cloud-upload-alt"></i>
        </div>
        <div class="upload-text">
          <h4>Upload Legal Document</h4>
          <p>Drag & drop or click to browse</p>
          <small>PDF, DOC, DOCX • Max 10MB</small>
        </div>
      `;
    }
  }

  handleFileDrop(event) {
    const files = event.dataTransfer.files;
    this.processUploadedFiles(files);
  }

  processUploadedFiles(files) {
    if (files.length > 0) {
      const file = files[0];
      this.showFileUploadSuccess(file);
      this.enableAnalysisButton();
    }
  }

  showFileUploadSuccess(file) {
    const uploadArea = document.getElementById('upload-area');
    if (uploadArea) {
      uploadArea.innerHTML = `
        <div class="upload-success">
          <div class="upload-icon animate-checkmark">
            <i class="fas fa-check-circle"></i>
          </div>
          <div class="upload-text">
            <h4>${file.name}</h4>
            <p>Size: ${this.formatFileSize(file.size)}</p>
            <small class="success-text">Ready for analysis!</small>
          </div>
          <button class="remove-file-btn" onclick="this.clearUpload()">
            <i class="fas fa-times"></i>
          </button>
        </div>
      `;
    }
  }

  enableAnalysisButton() {
    const analyzeBtn = document.getElementById('analyze-btn');
    if (analyzeBtn) {
      analyzeBtn.disabled = false;
      analyzeBtn.classList.add('btn-enabled');
      analyzeBtn.innerHTML = `
        <i class="fas fa-brain"></i>
        Analyze Document
      `;
    }
  }

  setupLanguageSelector() {
    const languageBtn = document.getElementById('language-btn');
    if (languageBtn) {
      languageBtn.addEventListener('click', () => {
        this.toggleLanguageDropdown();
      });
    }

    // Create language dropdown
    this.createLanguageDropdown();
  }

  createLanguageDropdown() {
    const languages = [
      { code: 'en', name: 'English', native: 'English', flag: '🇺🇸' },
      { code: 'hi', name: 'Hindi', native: 'हिन्दी', flag: '🇮🇳' },
      { code: 'ta', name: 'Tamil', native: 'தமிழ்', flag: '🇮🇳' },
      { code: 'te', name: 'Telugu', native: 'తెలుగు', flag: '🇮🇳' },
      { code: 'bn', name: 'Bengali', native: 'বাংলা', flag: '🇮🇳' },
      { code: 'mr', name: 'Marathi', native: 'मराठी', flag: '🇮🇳' },
      { code: 'gu', name: 'Gujarati', native: 'ગુજરાતી', flag: '🇮🇳' },
      { code: 'kn', name: 'Kannada', native: 'ಕನ್ನಡ', flag: '🇮🇳' },
      { code: 'ml', name: 'Malayalam', native: 'മലയാളം', flag: '🇮🇳' }
    ];

    const dropdown = document.createElement('div');
    dropdown.className = 'language-dropdown';
    dropdown.id = 'language-dropdown';

    dropdown.innerHTML = `
      <div class="language-dropdown-content">
        ${languages.map(lang => `
          <div class="language-option" data-lang="${lang.code}">
            <span class="language-flag">${lang.flag}</span>
            <div class="language-names">
              <span class="language-name">${lang.name}</span>
              <span class="language-native">${lang.native}</span>
            </div>
          </div>
        `).join('')}
      </div>
    `;

    document.body.appendChild(dropdown);

    // Add event listeners to language options
    dropdown.querySelectorAll('.language-option').forEach(option => {
      option.addEventListener('click', () => {
        this.selectLanguage(option.dataset.lang);
      });
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', (e) => {
      if (!e.target.closest('#language-btn') && !e.target.closest('#language-dropdown')) {
        dropdown.classList.remove('show');
      }
    });
  }

  toggleLanguageDropdown() {
    const dropdown = document.getElementById('language-dropdown');
    if (dropdown) {
      dropdown.classList.toggle('show');
    }
  }

  selectLanguage(langCode) {
    // Update UI and close dropdown
    const dropdown = document.getElementById('language-dropdown');
    const languageBtn = document.getElementById('language-btn');

    if (dropdown) dropdown.classList.remove('show');

    // Here you would typically update the app language
    console.log(`Language selected: ${langCode}`);
    
    // Show notification
    this.showNotification(`Language changed to ${langCode.toUpperCase()}`, 'success');
  }

  setupSearchInteractions() {
    // Add search functionality if needed
    const searchInputs = document.querySelectorAll('input[type="search"], .search-input');
    
    searchInputs.forEach(input => {
      input.addEventListener('input', (e) => {
        this.handleSearch(e.target.value);
      });

      input.addEventListener('focus', () => {
        input.parentElement.classList.add('search-focused');
      });

      input.addEventListener('blur', () => {
        input.parentElement.classList.remove('search-focused');
      });
    });
  }

  handleSearch(query) {
    // Implement search functionality
    console.log(`Searching for: ${query}`);
  }

  setupDemoInteractions() {
    // Analysis demo interactions
    this.setupAnalysisDemo();
    
    // Feature demos
    this.setupFeatureDemos();
    
    // Interactive examples
    this.setupInteractiveExamples();
  }

  setupAnalysisDemo() {
    const analyzeBtn = document.getElementById('analyze-btn');
    if (analyzeBtn) {
      analyzeBtn.addEventListener('click', () => {
        this.startAnalysisDemo();
      });
    }
  }

  startAnalysisDemo() {
    const analyzeBtn = document.getElementById('analyze-btn');
    const resultsContainer = document.getElementById('analysis-results');

    if (analyzeBtn) {
      // Show loading state
      analyzeBtn.innerHTML = `
        <div class="loading-spinner"></div>
        Analyzing...
      `;
      analyzeBtn.disabled = true;

      // Simulate analysis steps
      this.simulateAnalysis(resultsContainer);
    }
  }

  simulateAnalysis(container) {
    const steps = [
      { text: 'Extracting text from document...', delay: 1000 },
      { text: 'Analyzing legal complexity...', delay: 2000 },
      { text: 'Identifying risk factors...', delay: 3000 },
      { text: 'Generating recommendations...', delay: 4000 },
      { text: 'Analysis complete!', delay: 5000 }
    ];

    let currentStep = 0;

    const showStep = () => {
      if (currentStep < steps.length) {
        this.showAnalysisStep(steps[currentStep].text, currentStep);
        currentStep++;
        setTimeout(showStep, 1000);
      } else {
        this.showAnalysisResults();
      }
    };

    setTimeout(showStep, 1000);
  }

  showAnalysisStep(text, step) {
    // Create or update progress indicator
    let progressContainer = document.getElementById('analysis-progress');
    if (!progressContainer) {
      progressContainer = document.createElement('div');
      progressContainer.id = 'analysis-progress';
      progressContainer.className = 'analysis-progress';
      document.getElementById('demo').appendChild(progressContainer);
    }

    progressContainer.innerHTML = `
      <div class="progress-step active">
        <div class="step-icon">
          <div class="loading-dots">
            <span></span>
            <span></span>
            <span></span>
          </div>
        </div>
        <div class="step-text">${text}</div>
      </div>
    `;
  }

  showAnalysisResults() {
    const progressContainer = document.getElementById('analysis-progress');
    const analyzeBtn = document.getElementById('analyze-btn');

    // Update button
    if (analyzeBtn) {
      analyzeBtn.innerHTML = `
        <i class="fas fa-check"></i>
        Analysis Complete
      `;
      analyzeBtn.classList.add('btn-success');
    }

    // Show results
    if (progressContainer) {
      progressContainer.innerHTML = `
        <div class="analysis-results-demo">
          <div class="result-card success">
            <div class="result-icon">
              <i class="fas fa-shield-alt"></i>
            </div>
            <div class="result-content">
              <h4>Risk Assessment</h4>
              <p>Low risk document with standard clauses</p>
              <div class="risk-score">Score: 7.8/10</div>
            </div>
          </div>
          
          <div class="result-card warning">
            <div class="result-icon">
              <i class="fas fa-exclamation-triangle"></i>
            </div>
            <div class="result-content">
              <h4>Key Issues Found</h4>
              <ul>
                <li>Ambiguous termination clause</li>
                <li>Missing liability limits</li>
              </ul>
            </div>
          </div>
          
          <div class="result-card info">
            <div class="result-icon">
              <i class="fas fa-lightbulb"></i>
            </div>
            <div class="result-content">
              <h4>Recommendations</h4>
              <p>Consider adding specific termination conditions and liability caps</p>
            </div>
          </div>
        </div>
      `;
    }

    // Show success notification
    this.showNotification('Document analysis completed successfully!', 'success');
  }

  setupFeatureDemos() {
    // Individual feature demonstrations
    document.querySelectorAll('.feature-demo-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        const feature = btn.dataset.feature;
        this.showFeatureDemo(feature);
      });
    });
  }

  showFeatureDemo(feature) {
    // Create modal or inline demo for specific features
    console.log(`Showing demo for feature: ${feature}`);
  }

  setupInteractiveExamples() {
    // Interactive code examples or live demos
    document.querySelectorAll('.interactive-example').forEach(example => {
      this.makeExampleInteractive(example);
    });
  }

  makeExampleInteractive(example) {
    // Add interactivity to examples
    example.addEventListener('click', () => {
      example.classList.toggle('expanded');
    });
  }

  setupAdvancedEffects() {
    // Particle effects on interactions
    this.setupParticleEffects();
    
    // Sound effects (optional)
    this.setupSoundEffects();
    
    // Advanced animations
    this.setupAdvancedAnimations();
  }

  setupParticleEffects() {
    document.querySelectorAll('.particle-trigger').forEach(element => {
      element.addEventListener('click', (e) => {
        this.createParticleExplosion(e.clientX, e.clientY);
      });
    });
  }

  createParticleExplosion(x, y) {
    for (let i = 0; i < 20; i++) {
      const particle = document.createElement('div');
      particle.className = 'explosion-particle';
      
      const angle = (Math.PI * 2 * i) / 20;
      const velocity = 100 + Math.random() * 50;
      
      particle.style.cssText = `
        position: fixed;
        left: ${x}px;
        top: ${y}px;
        width: 4px;
        height: 4px;
        background: var(--accent-color);
        border-radius: 50%;
        pointer-events: none;
        z-index: 10000;
      `;
      
      document.body.appendChild(particle);
      
      const animation = particle.animate([
        { 
          transform: 'translate(0, 0) scale(1)',
          opacity: 1 
        },
        { 
          transform: `translate(${Math.cos(angle) * velocity}px, ${Math.sin(angle) * velocity}px) scale(0)`,
          opacity: 0 
        }
      ], {
        duration: 1000,
        easing: 'ease-out'
      });
      
      animation.addEventListener('finish', () => {
        particle.remove();
      });
    }
  }

  setupSoundEffects() {
    // Optional: Add subtle sound effects for interactions
    // This would require audio files and user permission
  }

  setupAdvancedAnimations() {
    // Advanced CSS animations and transitions
    this.setupMorphingShapes();
    this.setupFloatingElements();
  }

  setupMorphingShapes() {
    document.querySelectorAll('.morphing-shape').forEach(shape => {
      setInterval(() => {
        shape.style.transform = `
          scale(${0.8 + Math.random() * 0.4})
          rotate(${Math.random() * 360}deg)
        `;
      }, 2000);
    });
  }

  setupFloatingElements() {
    document.querySelectorAll('.floating-element').forEach(element => {
      const amplitude = Math.random() * 20 + 10;
      const frequency = Math.random() * 0.02 + 0.01;
      
      const animate = () => {
        const time = Date.now() * frequency;
        const y = Math.sin(time) * amplitude;
        const x = Math.cos(time * 0.5) * (amplitude * 0.5);
        
        element.style.transform = `translate(${x}px, ${y}px)`;
        requestAnimationFrame(animate);
      };
      
      animate();
    });
  }

  initializeTooltips() {
    // Enhanced tooltip system
    document.querySelectorAll('[data-tooltip]').forEach(element => {
      this.addTooltip(element);
    });
  }

  addTooltip(element) {
    const tooltipText = element.dataset.tooltip;
    const tooltipPosition = element.dataset.tooltipPosition || 'top';
    
    element.addEventListener('mouseenter', () => {
      this.showTooltip(element, tooltipText, tooltipPosition);
    });
    
    element.addEventListener('mouseleave', () => {
      this.hideTooltip();
    });
  }

  showTooltip(element, text, position) {
    const tooltip = document.createElement('div');
    tooltip.className = `tooltip tooltip-${position}`;
    tooltip.textContent = text;
    
    document.body.appendChild(tooltip);
    
    const rect = element.getBoundingClientRect();
    const tooltipRect = tooltip.getBoundingClientRect();
    
    let left = rect.left + rect.width / 2 - tooltipRect.width / 2;
    let top;
    
    switch (position) {
      case 'top':
        top = rect.top - tooltipRect.height - 10;
        break;
      case 'bottom':
        top = rect.bottom + 10;
        break;
      case 'left':
        left = rect.left - tooltipRect.width - 10;
        top = rect.top + rect.height / 2 - tooltipRect.height / 2;
        break;
      case 'right':
        left = rect.right + 10;
        top = rect.top + rect.height / 2 - tooltipRect.height / 2;
        break;
    }
    
    tooltip.style.left = `${left}px`;
    tooltip.style.top = `${top}px`;
    
    this.currentTooltip = tooltip;
  }

  hideTooltip() {
    if (this.currentTooltip) {
      this.currentTooltip.remove();
      this.currentTooltip = null;
    }
  }

  setupKeyboardNavigation() {
    // Enhanced keyboard navigation
    document.addEventListener('keydown', (e) => {
      this.handleKeyboardNavigation(e);
    });
  }

  handleKeyboardNavigation(event) {
    switch (event.key) {
      case 'Escape':
        this.closeModals();
        break;
      case 'Tab':
        this.handleTabNavigation(event);
        break;
      case 'Enter':
        this.handleEnterKey(event);
        break;
    }
  }

  closeModals() {
    // Close any open modals or dropdowns
    document.querySelectorAll('.modal, .dropdown').forEach(element => {
      element.classList.remove('show', 'active');
    });
  }

  handleTabNavigation(event) {
    // Enhanced tab navigation for better accessibility
    const focusableElements = document.querySelectorAll(
      'a[href], button:not([disabled]), textarea:not([disabled]), input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])'
    );
    
    const firstElement = focusableElements[0];
    const lastElement = focusableElements[focusableElements.length - 1];
    
    if (event.shiftKey && document.activeElement === firstElement) {
      event.preventDefault();
      lastElement.focus();
    } else if (!event.shiftKey && document.activeElement === lastElement) {
      event.preventDefault();
      firstElement.focus();
    }
  }

  handleEnterKey(event) {
    // Handle enter key for custom interactive elements
    if (event.target.classList.contains('custom-button')) {
      event.target.click();
    }
  }

  // Utility methods
  formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  }

  showNotification(message, type = 'info', duration = 5000) {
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
    
    document.body.appendChild(notification);
    
    // Auto remove
    setTimeout(() => {
      notification.classList.add('fade-out');
      setTimeout(() => notification.remove(), 300);
    }, duration);
    
    // Close button
    notification.querySelector('.notification-close').addEventListener('click', () => {
      notification.classList.add('fade-out');
      setTimeout(() => notification.remove(), 300);
    });
  }

  clearUpload() {
    const uploadArea = document.getElementById('upload-area');
    const analyzeBtn = document.getElementById('analyze-btn');
    
    if (uploadArea) {
      this.hideUploadPreview();
    }
    
    if (analyzeBtn) {
      analyzeBtn.disabled = true;
      analyzeBtn.classList.remove('btn-enabled', 'btn-success');
      analyzeBtn.innerHTML = 'Upload Document First';
    }
    
    // Clear any analysis results
    const progressContainer = document.getElementById('analysis-progress');
    if (progressContainer) {
      progressContainer.remove();
    }
  }
}

// Initialize interactive elements
document.addEventListener('DOMContentLoaded', () => {
  window.interactiveElements = new InteractiveElements();
});

// Export for external use
window.InteractiveElements = InteractiveElements;