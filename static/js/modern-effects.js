// Advanced Modern Effects and Interactions for ClauseCare
class ModernEffects {
    constructor() {
        this.init();
        this.setupParticleCanvas();
        this.setupTiltEffects();
        this.setupMorphingText();
        this.setupAnimatedCounters();
        this.setupMagneticButtons();
        this.setupScrollAnimations();
        this.setupCursorEffects();
    }

    init() {
        // Wait for DOM to be ready
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => this.initEffects());
        } else {
            this.initEffects();
        }
    }

    initEffects() {
        console.log('🚀 ClauseCare Modern Effects Initialized');
        this.setupInteractiveElements();
    }

    // Particle Canvas Background
    setupParticleCanvas() {
        const canvas = document.getElementById('particleCanvas');
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        let particles = [];
        let mouse = { x: 0, y: 0 };

        // Resize canvas
        const resizeCanvas = () => {
            canvas.width = window.innerWidth;
            canvas.height = window.innerHeight;
        };

        resizeCanvas();
        window.addEventListener('resize', resizeCanvas);

        // Particle class
        class Particle {
            constructor() {
                this.x = Math.random() * canvas.width;
                this.y = Math.random() * canvas.height;
                this.vx = (Math.random() - 0.5) * 0.5;
                this.vy = (Math.random() - 0.5) * 0.5;
                this.size = Math.random() * 2 + 1;
                this.opacity = Math.random() * 0.5 + 0.2;
                this.life = Math.random() * 100 + 50;
                this.maxLife = this.life;
            }

            update() {
                this.x += this.vx;
                this.y += this.vy;
                this.life--;

                // Mouse interaction
                const dx = mouse.x - this.x;
                const dy = mouse.y - this.y;
                const distance = Math.sqrt(dx * dx + dy * dy);

                if (distance < 100) {
                    const force = (100 - distance) / 100;
                    this.vx += dx * force * 0.001;
                    this.vy += dy * force * 0.001;
                }

                // Boundaries
                if (this.x < 0 || this.x > canvas.width) this.vx *= -1;
                if (this.y < 0 || this.y > canvas.height) this.vy *= -1;

                // Fade out
                this.opacity = (this.life / this.maxLife) * 0.5;
            }

            draw() {
                ctx.save();
                ctx.globalAlpha = this.opacity;
                ctx.fillStyle = '#6366f1';
                ctx.beginPath();
                ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
                ctx.fill();
                ctx.restore();
            }
        }

        // Create particles
        for (let i = 0; i < 50; i++) {
            particles.push(new Particle());
        }

        // Mouse tracking
        document.addEventListener('mousemove', (e) => {
            mouse.x = e.clientX;
            mouse.y = e.clientY;
        });

        // Animation loop
        const animate = () => {
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            particles.forEach((particle, index) => {
                particle.update();
                particle.draw();

                if (particle.life <= 0) {
                    particles[index] = new Particle();
                }
            });

            // Draw connections
            particles.forEach((particle, i) => {
                particles.slice(i + 1).forEach(otherParticle => {
                    const dx = particle.x - otherParticle.x;
                    const dy = particle.y - otherParticle.y;
                    const distance = Math.sqrt(dx * dx + dy * dy);

                    if (distance < 120) {
                        ctx.save();
                        ctx.globalAlpha = (120 - distance) / 120 * 0.3;
                        ctx.strokeStyle = '#8b5cf6';
                        ctx.lineWidth = 1;
                        ctx.beginPath();
                        ctx.moveTo(particle.x, particle.y);
                        ctx.lineTo(otherParticle.x, otherParticle.y);
                        ctx.stroke();
                        ctx.restore();
                    }
                });
            });

            requestAnimationFrame(animate);
        };

        animate();
    }

    // 3D Tilt Effects
    setupTiltEffects() {
        const tiltElements = document.querySelectorAll('[data-tilt]');
        
        tiltElements.forEach(element => {
            const maxTilt = parseFloat(element.dataset.tiltMax) || 15;
            
            element.addEventListener('mouseenter', () => {
                element.style.transition = 'transform 0.3s ease-out';
            });
            
            element.addEventListener('mousemove', (e) => {
                const rect = element.getBoundingClientRect();
                const centerX = rect.left + rect.width / 2;
                const centerY = rect.top + rect.height / 2;
                
                const deltaX = (e.clientX - centerX) / (rect.width / 2);
                const deltaY = (e.clientY - centerY) / (rect.height / 2);
                
                const tiltX = deltaY * maxTilt;
                const tiltY = deltaX * -maxTilt;
                
                element.style.transform = `perspective(1000px) rotateX(${tiltX}deg) rotateY(${tiltY}deg) translateZ(10px)`;
            });
            
            element.addEventListener('mouseleave', () => {
                element.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translateZ(0px)';
            });
        });
    }

    // Morphing Text Effect
    setupMorphingText() {
        const morphingElements = document.querySelectorAll('.morphing-text');
        
        morphingElements.forEach(element => {
            const words = element.dataset.words ? JSON.parse(element.dataset.words) : ['AI Magic', 'Smart Tech', 'Innovation'];
            let currentIndex = 0;
            
            const morphText = () => {
                const currentWord = words[currentIndex];
                const nextWord = words[(currentIndex + 1) % words.length];
                
                // Morphing animation
                element.style.animation = 'textMorphOut 0.5s ease-in forwards';
                
                setTimeout(() => {
                    element.textContent = nextWord;
                    element.style.animation = 'textMorphIn 0.5s ease-out forwards';
                    currentIndex = (currentIndex + 1) % words.length;
                }, 500);
            };
            
            setInterval(morphText, 3000);
        });
    }

    // Enhanced Animated Counters
    setupAnimatedCounters() {
        const counters = document.querySelectorAll('.animated-counter');
        
        const animateCounter = (counter) => {
            const target = parseInt(counter.dataset.target);
            const duration = 2000;
            const start = performance.now();
            
            const updateCounter = (currentTime) => {
                const elapsed = currentTime - start;
                const progress = Math.min(elapsed / duration, 1);
                
                // Easing function for smooth animation
                const easeOutQuart = 1 - Math.pow(1 - progress, 4);
                const current = Math.floor(target * easeOutQuart);
                
                counter.textContent = current.toLocaleString();
                
                if (progress < 1) {
                    requestAnimationFrame(updateCounter);
                } else {
                    counter.textContent = target.toLocaleString();
                }
            };
            
            requestAnimationFrame(updateCounter);
        };
        
        // Intersection Observer for triggering animations
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    animateCounter(entry.target);
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.5 });
        
        counters.forEach(counter => observer.observe(counter));
    }

    // Magnetic Button Effects
    setupMagneticButtons() {
        const magneticButtons = document.querySelectorAll('.btn-magnetic');
        
        magneticButtons.forEach(button => {
            button.addEventListener('mousemove', (e) => {
                const rect = button.getBoundingClientRect();
                const centerX = rect.left + rect.width / 2;
                const centerY = rect.top + rect.height / 2;
                
                const deltaX = (e.clientX - centerX) * 0.15;
                const deltaY = (e.clientY - centerY) * 0.15;
                
                button.style.transform = `translate(${deltaX}px, ${deltaY}px)`;
            });
            
            button.addEventListener('mouseleave', () => {
                button.style.transform = 'translate(0px, 0px)';
            });
            
            // Ripple effect on click
            button.addEventListener('click', (e) => {
                const ripple = document.createElement('div');
                const rect = button.getBoundingClientRect();
                const size = Math.max(rect.width, rect.height);
                
                ripple.style.width = ripple.style.height = size + 'px';
                ripple.style.left = (e.clientX - rect.left - size / 2) + 'px';
                ripple.style.top = (e.clientY - rect.top - size / 2) + 'px';
                ripple.classList.add('ripple-effect');
                
                button.appendChild(ripple);
                
                setTimeout(() => {
                    ripple.remove();
                }, 600);
            });
        });
    }

    // Advanced Scroll Animations
    setupScrollAnimations() {
        // Parallax effect for background elements
        const parallaxElements = document.querySelectorAll('.orb, .neural-node, .shape');
        
        window.addEventListener('scroll', () => {
            const scrolled = window.pageYOffset;
            const rate = scrolled * -0.5;
            
            parallaxElements.forEach((element, index) => {
                const speed = (index + 1) * 0.1;
                element.style.transform = `translateY(${rate * speed}px)`;
            });
        });

        // Reveal animations
        const revealElements = document.querySelectorAll('.reveal-text, .morphing');
        
        const revealObserver = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.animation = 'revealIn 0.8s ease-out forwards';
                    revealObserver.unobserve(entry.target);
                }
            });
        }, { threshold: 0.3 });
        
        revealElements.forEach(element => revealObserver.observe(element));
    }

    // Custom Cursor Effects
    setupCursorEffects() {
        const cursor = document.createElement('div');
        cursor.classList.add('custom-cursor');
        document.body.appendChild(cursor);
        
        const cursorFollower = document.createElement('div');
        cursorFollower.classList.add('cursor-follower');
        document.body.appendChild(cursorFollower);
        
        let mouseX = 0, mouseY = 0;
        let followerX = 0, followerY = 0;
        
        document.addEventListener('mousemove', (e) => {
            mouseX = e.clientX;
            mouseY = e.clientY;
            
            cursor.style.left = mouseX + 'px';
            cursor.style.top = mouseY + 'px';
        });
        
        // Smooth follower animation
        const animateFollower = () => {
            followerX += (mouseX - followerX) * 0.1;
            followerY += (mouseY - followerY) * 0.1;
            
            cursorFollower.style.left = followerX + 'px';
            cursorFollower.style.top = followerY + 'px';
            
            requestAnimationFrame(animateFollower);
        };
        
        animateFollower();
        
        // Interactive elements
        const interactiveElements = document.querySelectorAll('button, a, .glass-card, .result-item');
        
        interactiveElements.forEach(element => {
            element.addEventListener('mouseenter', () => {
                cursor.classList.add('cursor-hover');
                cursorFollower.classList.add('cursor-hover');
            });
            
            element.addEventListener('mouseleave', () => {
                cursor.classList.remove('cursor-hover');
                cursorFollower.classList.remove('cursor-hover');
            });
        });
    }

    // Interactive Elements Setup
    setupInteractiveElements() {
        // Demo interface interactions
        this.setupDemoInterface();
        
        // Feature card interactions
        this.setupFeatureCards();
        
        // Button interactions
        this.setupButtonInteractions();
    }

    setupDemoInterface() {
        const demoInterface = document.querySelector('.demo-interface');
        if (!demoInterface) return;
        
        // Simulate AI processing
        const simulateProcessing = () => {
            const processingText = document.querySelector('.typing-animation');
            const scanningLine = document.querySelector('.scanning-line');
            const resultItems = document.querySelectorAll('.result-item');
            
            if (processingText) {
                const messages = [
                    'Analyzing document structure...',
                    'Extracting legal clauses...',
                    'Assessing risk factors...',
                    'Generating insights...',
                    'Analysis complete!'
                ];
                
                let messageIndex = 0;
                
                const updateMessage = () => {
                    if (messageIndex < messages.length) {
                        processingText.textContent = messages[messageIndex];
                        messageIndex++;
                        setTimeout(updateMessage, 1500);
                    }
                };
                
                updateMessage();
            }
            
            // Animate result items
            resultItems.forEach((item, index) => {
                setTimeout(() => {
                    item.style.animation = `morphIn 0.6s ease-out forwards`;
                }, (index + 1) * 1000);
            });
        };
        
        // Start simulation after a delay
        setTimeout(simulateProcessing, 2000);
    }

    setupFeatureCards() {
        const featureCards = document.querySelectorAll('.feature-card');
        
        featureCards.forEach(card => {
            card.addEventListener('mouseenter', () => {
                card.style.transform = 'translateY(-10px) scale(1.02)';
                card.style.boxShadow = '0 20px 40px rgba(99, 102, 241, 0.2)';
            });
            
            card.addEventListener('mouseleave', () => {
                card.style.transform = 'translateY(0) scale(1)';
                card.style.boxShadow = 'var(--shadow-lg)';
            });
        });
    }

    setupButtonInteractions() {
        const buttons = document.querySelectorAll('.btn');
        
        buttons.forEach(button => {
            button.addEventListener('click', (e) => {
                // Create success ripple effect
                const ripple = document.createElement('div');
                const rect = button.getBoundingClientRect();
                
                ripple.style.position = 'absolute';
                ripple.style.borderRadius = '50%';
                ripple.style.background = 'rgba(255, 255, 255, 0.6)';
                ripple.style.transform = 'scale(0)';
                ripple.style.animation = 'ripple 0.6s linear';
                ripple.style.left = (e.clientX - rect.left) + 'px';
                ripple.style.top = (e.clientY - rect.top) + 'px';
                ripple.style.width = ripple.style.height = '20px';
                ripple.style.marginLeft = ripple.style.marginTop = '-10px';
                
                button.appendChild(ripple);
                
                setTimeout(() => {
                    ripple.remove();
                }, 600);
            });
        });
    }
}

// CSS for cursor effects and additional animations
const additionalStyles = `
.custom-cursor {
    position: fixed;
    width: 8px;
    height: 8px;
    background: #6366f1;
    border-radius: 50%;
    pointer-events: none;
    z-index: 9999;
    transition: transform 0.1s ease;
}

.cursor-follower {
    position: fixed;
    width: 30px;
    height: 30px;
    border: 2px solid rgba(99, 102, 241, 0.5);
    border-radius: 50%;
    pointer-events: none;
    z-index: 9998;
    transition: transform 0.2s ease;
}

.cursor-hover {
    transform: scale(1.5);
}

.cursor-follower.cursor-hover {
    transform: scale(1.2);
    border-color: rgba(99, 102, 241, 0.8);
}

.ripple-effect {
    position: absolute;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.6);
    animation: ripple 0.6s linear;
    pointer-events: none;
}

@keyframes ripple {
    0% {
        transform: scale(0);
        opacity: 1;
    }
    100% {
        transform: scale(4);
        opacity: 0;
    }
}

@keyframes revealIn {
    0% {
        opacity: 0;
        transform: translateY(30px);
    }
    100% {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes textMorphOut {
    0% {
        opacity: 1;
        transform: scale(1);
    }
    100% {
        opacity: 0;
        transform: scale(0.8);
    }
}

@keyframes textMorphIn {
    0% {
        opacity: 0;
        transform: scale(1.2);
    }
    100% {
        opacity: 1;
        transform: scale(1);
    }
}

/* Hide default cursor on interactive elements */
button, a, .glass-card, .result-item {
    cursor: none;
}

/* Performance optimizations */
.orb, .neural-node, .shape {
    will-change: transform;
}

.floating-3d, .orbiting {
    will-change: transform;
}

/* Accessibility */
@media (prefers-reduced-motion: reduce) {
    .custom-cursor,
    .cursor-follower {
        display: none;
    }
    
    * {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
    }
}
`;

// Inject additional styles
const styleSheet = document.createElement('style');
styleSheet.textContent = additionalStyles;
document.head.appendChild(styleSheet);

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new ModernEffects();
});

// Export for potential module usage
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ModernEffects;
}