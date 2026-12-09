(() => {
  // Mobile menu toggle
  const toggle = document.querySelector("[data-nav-toggle]");
  const navLinks = document.querySelector("[data-nav-links]");
  if (toggle && navLinks) {
    toggle.addEventListener("click", () => {
      const expanded = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!expanded));
      navLinks.classList.toggle("open");
    });
  }

  // Reading progress bar on article pages
  const progressBar = document.querySelector("[data-read-progress]");
  if (progressBar) {
    const updateProgress = () => {
      const doc = document.documentElement;
      const scrollable = doc.scrollHeight - doc.clientHeight;
      const pct = scrollable > 0 ? Math.min(100, (window.scrollY / scrollable) * 100) : 0;
      progressBar.style.width = `${pct.toFixed(1)}%`;
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    updateProgress();
  }

  // Universal Carousel Engine (Prev/Next + Progress Bar + Drag-to-Scroll + Dynamic Filter Sync)
  const carousels = new Map();

  const initCarousel = (wrap) => {
    const track = wrap.querySelector("[data-carousel-track]");
    if (!track) return;
    const prevBtn = wrap.querySelector("[data-carousel-prev]");
    const nextBtn = wrap.querySelector("[data-carousel-next]");
    const hint = wrap.querySelector("[data-carousel-status]");
    const bar = wrap.querySelector("[data-carousel-bar]");

    const visibleItems = () =>
      Array.from(track.children).filter((el) => el.style.display !== "none");

    const stepSize = () => {
      const items = visibleItems();
      if (!items.length) return track.clientWidth * 0.8;
      const style = window.getComputedStyle(track);
      const gap = parseFloat(style.columnGap || style.gap || "20") || 20;
      const cardW = items[0].getBoundingClientRect().width + gap;
      const perView = Math.max(1, Math.floor(track.clientWidth / cardW));
      return cardW * perView;
    };

    const update = () => {
      const items = visibleItems();
      const total = items.length;
      const maxScroll = Math.max(0, track.scrollWidth - track.clientWidth);
      const curr = track.scrollLeft;

      if (prevBtn) prevBtn.disabled = curr <= 4;
      if (nextBtn) nextBtn.disabled = maxScroll <= 4 || curr >= maxScroll - 4;

      if (bar) {
        if (maxScroll <= 4) {
          bar.style.width = "100%";
        } else {
          const ratio = track.clientWidth / track.scrollWidth;
          const pct = Math.min(100, Math.max(14, (ratio + (curr / maxScroll) * (1 - ratio)) * 100));
          bar.style.width = `${pct.toFixed(1)}%`;
        }
      }

      if (hint) {
        if (!total) {
          hint.textContent = "0 resultados";
        } else {
          const style = window.getComputedStyle(track);
          const gap = parseFloat(style.columnGap || style.gap || "20") || 20;
          const cardW = (items[0]?.getBoundingClientRect().width || 300) + gap;
          const firstIdx = Math.min(total, Math.floor((curr + 12) / cardW) + 1);
          const visibleCount = Math.max(1, Math.floor((track.clientWidth + gap) / cardW));
          const lastIdx = Math.min(total, firstIdx + visibleCount - 1);
          hint.textContent =
            firstIdx === lastIdx
              ? `Tarjeta ${firstIdx} de ${total}`
              : `Mostrando ${firstIdx}–${lastIdx} de ${total}`;
        }
      }
    };

    if (prevBtn) {
      prevBtn.addEventListener("click", () => {
        track.scrollBy({ left: -stepSize(), behavior: "smooth" });
      });
    }
    if (nextBtn) {
      nextBtn.addEventListener("click", () => {
        track.scrollBy({ left: stepSize(), behavior: "smooth" });
      });
    }

    track.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update, { passive: true });

    // Pointer drag-to-scroll (preserves normal link/button clicks)
    let isDown = false;
    let startX = 0;
    let startLeft = 0;
    let dragged = false;

    track.addEventListener("pointerdown", (e) => {
      if (e.button !== 0 || e.target.closest("a, button, input")) return;
      isDown = true;
      dragged = false;
      startX = e.clientX;
      startLeft = track.scrollLeft;
      track.classList.add("is-dragging");
      track.setPointerCapture?.(e.pointerId);
    });

    track.addEventListener("pointermove", (e) => {
      if (!isDown) return;
      const dx = e.clientX - startX;
      if (Math.abs(dx) > 5) dragged = true;
      track.scrollLeft = startLeft - dx;
    });

    const endDrag = () => {
      if (!isDown) return;
      isDown = false;
      track.classList.remove("is-dragging");
    };
    track.addEventListener("pointerup", endDrag);
    track.addEventListener("pointercancel", endDrag);
    track.addEventListener("click", (e) => {
      if (dragged) {
        e.preventDefault();
        dragged = false;
      }
    }, true);

    const api = {
      update,
      reset: () => {
        track.scrollTo({ left: 0, behavior: "smooth" });
        requestAnimationFrame(update);
        setTimeout(update, 120);
      },
    };
    carousels.set(track, api);
    update();
  };

  document.querySelectorAll("[data-carousel]").forEach(initCarousel);

  const syncCarouselOf = (el) => {
    const track = el?.closest?.("[data-carousel-track]") || el;
    carousels.get(track)?.reset();
  };

  // Book catalog filter tabs
  const bookFilterBtns = document.querySelectorAll("[data-book-filter]");
  const bookCards = document.querySelectorAll("[data-book-card]");
  if (bookFilterBtns.length && bookCards.length) {
    bookFilterBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-book-filter");
        bookFilterBtns.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        bookCards.forEach((card) => {
          const cat = card.getAttribute("data-category");
          card.style.display = target === "all" || cat === target ? "" : "none";
        });
        syncCarouselOf(bookCards[0]);
      });
    });
  }

  // Turing initiatives filter tabs
  const turingBtns = document.querySelectorAll("[data-turing-filter]");
  const turingCards = document.querySelectorAll("[data-turing-card]");
  if (turingBtns.length && turingCards.length) {
    turingBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-turing-filter");
        turingBtns.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        turingCards.forEach((card) => {
          const cat = card.getAttribute("data-turing-cat");
          card.style.display = target === "all" || cat === target ? "" : "none";
        });
        syncCarouselOf(turingCards[0]);
      });
    });
  }

  // 100-Article Blog interactive filter (Round + Cluster + Language + Search)
  const blogGrid = document.querySelector("[data-blog-grid]");
  if (blogGrid) {
    const cards = Array.from(blogGrid.querySelectorAll("[data-article-card]"));
    const roundBtns = document.querySelectorAll("[data-round-filter]");
    const clusterBtns = document.querySelectorAll("[data-cluster-filter]");
    const langBtns = document.querySelectorAll("[data-lang-filter]");
    const searchInput = document.querySelector("[data-blog-search]");
    const countLabel = document.querySelector("[data-blog-count]");

    const state = { round: "all", cluster: "all", lang: "all", q: "" };

    const renderFilter = () => {
      let visible = 0;
      const needle = state.q.trim().toLowerCase();
      cards.forEach((card) => {
        const r = card.getAttribute("data-round");
        const c = card.getAttribute("data-cluster");
        const l = card.getAttribute("data-lang");
        const hay = card.getAttribute("data-search") || "";

        const okRound = state.round === "all" || r === state.round;
        const okCluster = state.cluster === "all" || c === state.cluster;
        const okLang = state.lang === "all" || l === state.lang;
        const okSearch = !needle || hay.includes(needle);

        const match = okRound && okCluster && okLang && okSearch;
        card.style.display = match ? "" : "none";
        if (match) visible += 1;
      });
      if (countLabel) {
        countLabel.textContent = `${visible} de ${cards.length} artículos`;
      }
      syncCarouselOf(blogGrid);
    };

    roundBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        state.round = btn.getAttribute("data-round-filter");
        roundBtns.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        renderFilter();
      });
    });

    clusterBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        state.cluster = btn.getAttribute("data-cluster-filter");
        clusterBtns.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        renderFilter();
      });
    });

    langBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        state.lang = btn.getAttribute("data-lang-filter");
        langBtns.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        renderFilter();
      });
    });

    if (searchInput) {
      searchInput.addEventListener("input", (e) => {
        state.q = e.target.value;
        renderFilter();
      });
    }

    renderFilter();
  }

  // Lead magnet / Newsletter capture UX
  const leadForm = document.querySelector("[data-lead-form]");
  if (leadForm) {
    leadForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const emailInput = leadForm.querySelector("input[type='email']");
      const status = leadForm.querySelector("[data-form-status]");
      const email = emailInput ? emailInput.value.trim() : "";
      if (!email || !email.includes("@")) {
        if (status) {
          status.style.color = "#C42B1C";
          status.textContent = "Escribe un correo válido para recibir la guía y los simulacros gratis.";
        }
        return;
      }
      try {
        localStorage.setItem("gn_subscriber_email", email);
      } catch (_) {}
      if (status) {
        status.style.color = "#0F8A4B";
        status.innerHTML = 'Listo. Ya tienes acceso directo al simulador gratis en <a href="https://gabhack.github.io/cloudcert-lab/" target="_blank" rel="noopener" style="text-decoration:underline;font-weight:800">CloudCert Lab</a> y al catálogo completo en Amazon.';
      }
      if (emailInput) emailInput.value = "";
    });
  }
})();
