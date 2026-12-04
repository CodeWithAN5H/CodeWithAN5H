/**
 * CodeWithAN5H — Custom JavaScript
 * Lightweight enhancements for the Chirpy theme
 */

(() => {
  'use strict';

  // ============================================================
  // Theme Toggle Enhancement
  // ============================================================
  function initThemeToggle() {
    const toggle = document.getElementById('theme-toggle');
    if (!toggle) return;

    // Sync with Chirpy's theme system
    const updateToggle = () => {
      const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
      toggle.setAttribute('aria-label', isDark ? 'Switch to light mode' : 'Switch to dark mode');
      toggle.innerHTML = isDark
        ? '<i class="fas fa-sun"></i>'
        : '<i class="fas fa-moon"></i>';
    };

    // Initial sync
    updateToggle();

    // Listen for theme changes
    const observer = new MutationObserver(updateToggle);
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['data-theme']
    });

    // Also listen for storage changes (cross-tab)
    window.addEventListener('storage', (e) => {
      if (e.key === 'theme') updateToggle();
    });
  }

  // ============================================================
  // Smooth Scroll for Anchor Links
  // ============================================================
  function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
      anchor.addEventListener('click', (e) => {
        const targetId = anchor.getAttribute('href');
        if (targetId === '#') return;

        const target = document.querySelector(targetId);
        if (target) {
          e.preventDefault();
          const navbarHeight = document.querySelector('.navbar')?.offsetHeight || 0;
          const targetPosition = target.getBoundingClientRect().top + window.scrollY - navbarHeight - 20;

          window.scrollTo({
            top: targetPosition,
            behavior: 'smooth'
          });

          // Update URL without scrolling
          history.pushState(null, '', targetId);
        }
      });
    });
  }

  // ============================================================
  // Copy Code Blocks
  // ============================================================
  function initCodeCopy() {
    document.querySelectorAll('pre code').forEach(block => {
      const pre = block.parentElement;
      if (pre.querySelector('.copy-btn')) return; // Already added

      const btn = document.createElement('button');
      btn.className = 'copy-btn';
      btn.innerHTML = '<i class="fas fa-copy"></i>';
      btn.setAttribute('aria-label', 'Copy code');
      btn.style.cssText = `
        position: absolute;
        top: 0.5rem;
        right: 0.5rem;
        padding: 0.375rem;
        background: var(--bg-tertiary);
        border: 1px solid var(--border-color);
        border-radius: var(--radius-sm);
        color: var(--text-secondary);
        cursor: pointer;
        opacity: 0;
        transition: all var(--transition-fast);
        z-index: 1;
      `;

      pre.style.position = 'relative';
      pre.appendChild(btn);

      pre.addEventListener('mouseenter', () => btn.style.opacity = '1');
      pre.addEventListener('mouseleave', () => btn.style.opacity = '0');

      btn.addEventListener('click', async () => {
        try {
          await navigator.clipboard.writeText(block.textContent);
          btn.innerHTML = '<i class="fas fa-check"></i>';
          btn.style.color = 'var(--accent-green)';
          setTimeout(() => {
            btn.innerHTML = '<i class="fas fa-copy"></i>';
            btn.style.color = '';
          }, 2000);
        } catch (err) {
          btn.innerHTML = '<i class="fas fa-times"></i>';
          btn.style.color = 'var(--accent-red)';
          setTimeout(() => {
            btn.innerHTML = '<i class="fas fa-copy"></i>';
            btn.style.color = '';
          }, 2000);
        }
      });
    });
  }

  // ============================================================
  // Intersection Observer for Scroll Animations
  // ============================================================
  function initScrollAnimations() {
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReducedMotion) return;

    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('animate-in');
          observer.unobserve(entry.target);
        }
      });
    }, {
      threshold: 0.1,
      rootMargin: '0px 0px -50px 0px'
    });

    // Observe elements with animation classes
    document.querySelectorAll('.project-card, .skill-group, .cta-card, .stat-card, .roadmap-item, .philosophy-card, .avail-card, .contact-card').forEach((el, i) => {
      el.style.opacity = '0';
      el.style.transform = 'translateY(20px)';
      el.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
      el.style.transitionDelay = `${Math.min(i * 50, 300)}ms`;
      observer.observe(el);
    });

    // Add animate-in class styles dynamically
    const style = document.createElement('style');
    style.textContent = `
      .animate-in {
        opacity: 1 !important;
        transform: translateY(0) !important;
      }
    `;
    document.head.appendChild(style);
  }

  // ============================================================
  // Keyboard Navigation for Project Cards
  // ============================================================
  function initCardKeyboardNav() {
    document.querySelectorAll('.project-card').forEach(card => {
      card.setAttribute('tabindex', '0');
      card.setAttribute('role', 'article');

      card.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          const link = card.querySelector('.project-title a, .project-overlay a');
          if (link) link.click();
        }
      });
    });
  }

  // ============================================================
  // Lazy Load Images with Blur Placeholder
  // ============================================================
  function initLazyImages() {
    if ('loading' in HTMLImageElement.prototype) return; // Native lazy loading works

    const images = document.querySelectorAll('img[loading="lazy"]');
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const img = entry.target;
          img.src = img.dataset.src || img.src;
          img.removeAttribute('loading');
          observer.unobserve(img);
        }
      });
    }, { rootMargin: '100px' });

    images.forEach(img => observer.observe(img));
  }

  // ============================================================
  // Active Nav Link Highlighting
  // ============================================================
  function initActiveNav() {
    const currentPath = window.location.pathname;
    document.querySelectorAll('.nav-link').forEach(link => {
      const href = link.getAttribute('href');
      if (href && currentPath.startsWith(href) && href !== '/') {
        link.classList.add('active');
      } else if (href === '/' && currentPath === '/') {
        link.classList.add('active');
      }
    });
  }

  // ============================================================
  // Initialize All
  // ============================================================
  document.addEventListener('DOMContentLoaded', () => {
    initThemeToggle();
    initSmoothScroll();
    initCodeCopy();
    initScrollAnimations();
    initCardKeyboardNav();
    initLazyImages();
    initActiveNav();
  });

  // Re-initialize on page transitions (Turbo/InstantClick)
  document.addEventListener('turbo:load', () => {
    initCodeCopy();
    initScrollAnimations();
    initCardKeyboardNav();
    initLazyImages();
    initActiveNav();
  });

})();