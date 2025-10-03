/* =====================================================
   ClauseCare - Enhanced Animations
   Advanced animation controllers and effects
===================================================== */

class AnimationController {
  constructor() {
    this.animations = new Map();
    this.observers = new Map();
    this.init();
  }

  init() {
    this.setupIntersectionObserver();
    this.setupAnimationSequences();
    this.setupParallaxEffects();
    this.setupMorphingEffects();
    this.initializeCounterAnimations();
  }

  setupIntersectionObserver() {
    // Create observers for different animation types
    const observerOptions = {
      threshold: [0.1, 0.3, 0.5, 0.7, 0.9],
      rootMargin: '-10% 0px -10% 0px'
    };

    const animationObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          this.triggerAnimation(entry.target);
        }
      });
    }, observerOptions);

    // Observe all animatable elements
    document.querySelectorAll([
      '.animate-on-scroll',
      '.hero-visual',
      '.feature-card',
      '.step-card',
      '.stats-item',
      '.analysis-item'
    ].join(', ')).forEach(el => {
      animationObserver.observe(el);
    });

    this.observers.set('animation', animationObserver);
  }

  triggerAnimation(element) {
    const animationType = element.dataset.animation || 'fadeInUp';
    const delay = element.dataset.delay || 0;
    const duration = element.dataset.duration || 600;

    setTimeout(() => {
      element.classList.add('animate-in');
      this.applyAnimation(element, animationType, duration);
    }, delay);
  }

  applyAnimation(element, type, duration) {
    const animationClass = `animate-${type}`;
    element.classList.add(animationClass);
    element.style.animationDuration = `${duration}ms`;

    // Store animation reference
    this.animations.set(element, {
      type,
      duration,
      startTime: Date.now()
    });
  }

  setupAnimationSequences() {
    // Hero sequence
    this.createSequence('hero-sequence', [
      { selector: '.hero-badge', delay: 0, animation: 'fadeInDown' },
      { selector: '.hero-title', delay: 200, animation: 'fadeInLeft' },
      { selector: '.hero-description', delay: 400, animation: 'fadeInRight' },
      { selector: '.hero-stats', delay: 600, animation: 'fadeInUp' },
      { selector: '.hero-actions', delay: 800, animation: 'zoomIn' },
      { selector: '.hero-visual', delay: 1000, animation: 'slideInRight' }
    ]);

    // Features sequence
    this.createSequence('features-sequence', [
      { selector: '.section-header', delay: 0, animation: 'fadeInDown' },
      { selector: '.feature-card:nth-child(1)', delay: 100, animation: 'slideInLeft' },
      { selector: '.feature-card:nth-child(2)', delay: 200, animation: 'slideInUp' },
      { selector: '.feature-card:nth-child(3)', delay: 300, animation: 'slideInRight' },
      { selector: '.feature-card:nth-child(4)', delay: 400, animation: 'slideInLeft' },
      { selector: '.feature-card:nth-child(5)', delay: 500, animation: 'slideInUp' },
      { selector: '.feature-card:nth-child(6)', delay: 600, animation: 'slideInRight' }
    ]);

    // Process sequence
    this.createSequence('process-sequence', [
      { selector: '.section-header', delay: 0, animation: 'fadeInDown' },
      { selector: '.step-card:nth-child(1)', delay: 100, animation: 'bounceInLeft' },
      { selector: '.step-card:nth-child(2)', delay: 300, animation: 'bounceInUp' },
      { selector: '.step-card:nth-child(3)', delay: 500, animation: 'bounceInRight' },
      { selector: '.step-card:nth-child(4)', delay: 700, animation: 'bounceInDown' }
    ]);
  }

  createSequence(name, sequence) {
    const triggerElement = document.querySelector(`[data-sequence="${name}"]`) || 
                          document.querySelector(`.${name}`) ||
                          document.querySelector(`#${name}`);

    if (!triggerElement) return;

    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          this.executeSequence(sequence);
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.2 });

    observer.observe(triggerElement);
  }

  executeSequence(sequence) {
    sequence.forEach(item => {
      setTimeout(() => {
        const elements = document.querySelectorAll(item.selector);
        elements.forEach(el => {
          this.applyAnimation(el, item.animation, item.duration || 600);
        });
      }, item.delay);
    });
  }

  setupParallaxEffects() {
    const parallaxElements = document.querySelectorAll('.parallax-element');
    
    window.addEventListener('scroll', () => {
      const scrolled = window.pageYOffset;
      const rate = scrolled * -0.5;

      parallaxElements.forEach(element => {
        const speed = element.dataset.speed || 0.5;
        const yPos = -(scrolled * speed);
        element.style.transform = `translateY(${yPos}px)`;
      });
    });
  }

  setupMorphingEffects() {
    // Morphing cards on hover
    document.querySelectorAll('.morph-card').forEach(card => {
      card.addEventListener('mouseenter', () => {
        this.morphCard(card, 'expand');
      });

      card.addEventListener('mouseleave', () => {
        this.morphCard(card, 'contract');
      });
    });
  }

  morphCard(card, direction) {
    const scale = direction === 'expand' ? 1.05 : 1;
    const rotateY = direction === 'expand' ? 5 : 0;
    const translateZ = direction === 'expand' ? 20 : 0;

    card.style.transform = `scale(${scale}) rotateY(${rotateY}deg) translateZ(${translateZ}px)`;
  }

  initializeCounterAnimations() {
    const counters = document.querySelectorAll('.counter');
    
    const counterObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          this.animateCounter(entry.target);
          counterObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.5 });

    counters.forEach(counter => {
      counterObserver.observe(counter);
    });
  }

  animateCounter(counter) {
    const target = parseInt(counter.dataset.target || counter.textContent);
    const duration = parseInt(counter.dataset.duration || 2000);
    const startTime = Date.now();

    const updateCounter = () => {
      const elapsed = Date.now() - startTime;
      const progress = Math.min(elapsed / duration, 1);
      
      // Easing function
      const easeOutQuart = 1 - Math.pow(1 - progress, 4);
      const current = Math.floor(target * easeOutQuart);
      
      counter.textContent = current.toLocaleString();

      if (progress < 1) {
        requestAnimationFrame(updateCounter);
      } else {
        counter.textContent = target.toLocaleString();
      }
    };

    updateCounter();
  }

  // Text effects
  setupTextEffects() {
    // Typewriter effect
    this.setupTypewriter();
    
    // Text morphing
    this.setupTextMorphing();
    
    // Highlight effects
    this.setupHighlightEffects();
  }

  setupTypewriter() {
    const typewriterElements = document.querySelectorAll('.typewriter');
    
    typewriterElements.forEach(element => {
      const text = element.textContent;
      const speed = parseInt(element.dataset.speed || 50);
      
      element.textContent = '';
      element.style.borderRight = '2px solid var(--accent-color)';
      
      let i = 0;
      const typeInterval = setInterval(() => {
        element.textContent += text.charAt(i);
        i++;
        
        if (i > text.length) {
          clearInterval(typeInterval);
          setTimeout(() => {
            element.style.borderRight = 'none';
          }, 1000);
        }
      }, speed);
    });
  }

  setupTextMorphing() {
    const morphTexts = document.querySelectorAll('.morph-text');
    
    morphTexts.forEach(element => {
      const texts = element.dataset.texts.split(',');
      let currentIndex = 0;
      
      setInterval(() => {
        currentIndex = (currentIndex + 1) % texts.length;
        this.morphText(element, texts[currentIndex]);
      }, 3000);
    });
  }

  morphText(element, newText) {
    element.style.opacity = '0';
    element.style.transform = 'translateY(10px)';
    
    setTimeout(() => {
      element.textContent = newText;
      element.style.opacity = '1';
      element.style.transform = 'translateY(0)';
    }, 300);
  }

  setupHighlightEffects() {
    const highlightElements = document.querySelectorAll('.highlight-on-scroll');
    
    const highlightObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('highlighted');
        }
      });
    }, { threshold: 0.5 });

    highlightElements.forEach(element => {
      highlightObserver.observe(element);
    });
  }

  // Loading animations
  createLoadingAnimation(container, type = 'dots') {
    const loadingElement = document.createElement('div');
    loadingElement.className = `loading-animation loading-${type}`;

    switch (type) {
      case 'dots':
        loadingElement.innerHTML = `
          <div class="loading-dots">
            <span></span>
            <span></span>
            <span></span>
          </div>
        `;
        break;
      case 'spinner':
        loadingElement.innerHTML = `
          <div class="loading-spinner"></div>
        `;
        break;
      case 'pulse':
        loadingElement.innerHTML = `
          <div class="loading-pulse">
            <div class="pulse-ring"></div>
            <div class="pulse-ring"></div>
            <div class="pulse-ring"></div>
          </div>
        `;
        break;
    }

    container.appendChild(loadingElement);
    return loadingElement;
  }

  removeLoadingAnimation(container) {
    const loadingElement = container.querySelector('.loading-animation');
    if (loadingElement) {
      loadingElement.remove();
    }
  }

  // Particle effects
  createParticleEffect(container, options = {}) {
    const {
      count = 50,
      color = 'var(--accent-color)',
      size = 2,
      speed = 1,
      direction = 'up'
    } = options;

    for (let i = 0; i < count; i++) {
      setTimeout(() => {
        this.createParticle(container, { color, size, speed, direction });
      }, i * 50);
    }
  }

  createParticle(container, options) {
    const particle = document.createElement('div');
    particle.className = 'particle-effect';
    
    const { color, size, speed, direction } = options;
    const startX = Math.random() * container.offsetWidth;
    const startY = container.offsetHeight;
    
    particle.style.cssText = `
      position: absolute;
      width: ${size}px;
      height: ${size}px;
      background: ${color};
      border-radius: 50%;
      left: ${startX}px;
      top: ${startY}px;
      pointer-events: none;
      z-index: 1000;
    `;

    container.appendChild(particle);

    // Animate particle
    const animation = particle.animate([
      { 
        transform: 'translateY(0) scale(1)',
        opacity: 1 
      },
      { 
        transform: `translateY(-${container.offsetHeight + 100}px) scale(0)`,
        opacity: 0 
      }
    ], {
      duration: 3000 / speed,
      easing: 'ease-out'
    });

    animation.addEventListener('finish', () => {
      particle.remove();
    });
  }

  // Utility methods
  pause(element) {
    const animation = this.animations.get(element);
    if (animation) {
      element.style.animationPlayState = 'paused';
    }
  }

  resume(element) {
    const animation = this.animations.get(element);
    if (animation) {
      element.style.animationPlayState = 'running';
    }
  }

  reset(element) {
    const animation = this.animations.get(element);
    if (animation) {
      element.classList.remove(`animate-${animation.type}`);
      element.classList.remove('animate-in');
      this.animations.delete(element);
    }
  }

  destroy() {
    // Clean up observers
    this.observers.forEach(observer => {
      observer.disconnect();
    });
    this.observers.clear();
    this.animations.clear();
  }
}

// Enhanced scroll effects
class ScrollEffects {
  constructor() {
    this.init();
  }

  init() {
    this.setupScrollTriggers();
    this.setupScrollProgress();
    this.setupSmoothScrolling();
  }

  setupScrollTriggers() {
    const triggers = document.querySelectorAll('[data-scroll-trigger]');
    
    triggers.forEach(trigger => {
      const targetSelector = trigger.dataset.scrollTrigger;
      const target = document.querySelector(targetSelector);
      
      if (target) {
        trigger.addEventListener('click', (e) => {
          e.preventDefault();
          this.smoothScrollTo(target);
        });
      }
    });
  }

  setupScrollProgress() {
    const progressBar = document.createElement('div');
    progressBar.className = 'scroll-progress';
    progressBar.innerHTML = '<div class="scroll-progress-bar"></div>';
    document.body.appendChild(progressBar);

    const progressBarFill = progressBar.querySelector('.scroll-progress-bar');

    window.addEventListener('scroll', () => {
      const scrolled = (window.scrollY / (document.documentElement.scrollHeight - window.innerHeight)) * 100;
      progressBarFill.style.width = `${Math.min(scrolled, 100)}%`;
    });
  }

  setupSmoothScrolling() {
    // Enhanced smooth scrolling with easing
    this.scrollToElement = this.scrollToElement.bind(this);
  }

  smoothScrollTo(target, options = {}) {
    const {
      duration = 1000,
      easing = 'easeInOutCubic',
      offset = 0
    } = options;

    const targetPosition = target.getBoundingClientRect().top + window.pageYOffset - offset;
    const startPosition = window.pageYOffset;
    const distance = targetPosition - startPosition;
    let startTime = null;

    const animation = (currentTime) => {
      if (startTime === null) startTime = currentTime;
      const timeElapsed = currentTime - startTime;
      const run = this.ease(timeElapsed, startPosition, distance, duration, easing);
      
      window.scrollTo(0, run);
      
      if (timeElapsed < duration) {
        requestAnimationFrame(animation);
      }
    };

    requestAnimationFrame(animation);
  }

  ease(t, b, c, d, type) {
    switch (type) {
      case 'easeInOutCubic':
        t /= d / 2;
        if (t < 1) return c / 2 * t * t * t + b;
        t -= 2;
        return c / 2 * (t * t * t + 2) + b;
      case 'easeInOutQuart':
        t /= d / 2;
        if (t < 1) return c / 2 * t * t * t * t + b;
        t -= 2;
        return -c / 2 * (t * t * t * t - 2) + b;
      default:
        return c * t / d + b;
    }
  }

  scrollToElement(element, offset = 80) {
    this.smoothScrollTo(element, { offset });
  }
}

// Initialize animation controllers
document.addEventListener('DOMContentLoaded', () => {
  window.animationController = new AnimationController();
  window.scrollEffects = new ScrollEffects();
});

// Export for external use
window.AnimationController = AnimationController;
window.ScrollEffects = ScrollEffects;