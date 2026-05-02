// ═══════════════════════════════════════════
// Cos Photography Portfolio - Main JS
// ═══════════════════════════════════════════

document.addEventListener("DOMContentLoaded", () => {
    initNavbar();
    initFadeIn();
    initLightbox();
    initMobileNav();
});

// ── Navbar scroll effect ──
function initNavbar() {
    const navbar = document.getElementById("navbar");
    if (!navbar) return;
    window.addEventListener("scroll", () => {
        navbar.classList.toggle("scrolled", window.scrollY > 50);
    });
}

// ── Mobile nav toggle ──
function initMobileNav() {
    const toggle = document.getElementById("navToggle");
    const links = document.querySelector(".nav-links");
    if (!toggle || !links) return;
    toggle.addEventListener("click", () => {
        toggle.classList.toggle("open");
        links.classList.toggle("open");
    });
    // Close on link click
    links.querySelectorAll("a").forEach(a => {
        a.addEventListener("click", () => {
            toggle.classList.remove("open");
            links.classList.remove("open");
        });
    });
}

// ── Scroll fade-in animation ──
function initFadeIn() {
    const items = document.querySelectorAll(".fade-in");
    if (!items.length) return;
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add("visible");
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.15, rootMargin: "0px 0px -30px 0px" });
    items.forEach(el => observer.observe(el));
}

// ── Lightbox ──
function initLightbox() {
    const items = document.querySelectorAll("#lightboxGallery .masonry-item");
    if (!items.length) return;

    const lightbox = document.getElementById("lightbox");
    const img = document.getElementById("lightboxImg");
    const close = document.getElementById("lightboxClose");
    const prev = document.getElementById("lightboxPrev");
    const next = document.getElementById("lightboxNext");

    if (!lightbox || !img) return;

    let currentIndex = 0;
    const sources = [];

    items.forEach((item, i) => {
        const src = item.dataset.src;
        sources.push(src);
        item.addEventListener("click", () => {
            currentIndex = i;
            showImage();
            lightbox.classList.add("open");
            document.body.style.overflow = "hidden";
        });
    });

    function showImage() {
        img.src = sources[currentIndex];
    }

    function closeLightbox() {
        lightbox.classList.remove("open");
        document.body.style.overflow = "";
    }

    close?.addEventListener("click", closeLightbox);
    lightbox.addEventListener("click", (e) => {
        if (e.target === lightbox) closeLightbox();
    });

    prev?.addEventListener("click", (e) => {
        e.stopPropagation();
        currentIndex = (currentIndex - 1 + sources.length) % sources.length;
        showImage();
    });

    next?.addEventListener("click", (e) => {
        e.stopPropagation();
        currentIndex = (currentIndex + 1) % sources.length;
        showImage();
    });

    document.addEventListener("keydown", (e) => {
        if (!lightbox.classList.contains("open")) return;
        if (e.key === "Escape") closeLightbox();
        if (e.key === "ArrowLeft") {
            currentIndex = (currentIndex - 1 + sources.length) % sources.length;
            showImage();
        }
        if (e.key === "ArrowRight") {
            currentIndex = (currentIndex + 1) % sources.length;
            showImage();
        }
    });
}
