(() => {
  const video = document.getElementById("commercial-video");
  const chapterBtns = Array.from(document.querySelectorAll(".chapter-btn"));
  const speedBtns = Array.from(document.querySelectorAll(".speed-btn"));
  const loopBtn = document.getElementById("btn-loop");
  const timeDisplay = document.getElementById("video-time-display");

  const chapters = chapterBtns.map((btn) => ({
    btn,
    start: parseFloat(btn.dataset.start || "0"),
    end: parseFloat(btn.dataset.end || "15"),
  }));

  function formatSec(s) {
    const clamped = Math.max(0, s || 0);
    const secs = Math.floor(clamped);
    const tenths = Math.floor((clamped - secs) * 10);
    return `00:${String(secs).padStart(2, "0")}.${tenths}`;
  }

  function syncActiveChapter() {
    if (!video) return;
    const t = video.currentTime;
    const dur = Number.isFinite(video.duration) ? video.duration : 14.8;
    if (timeDisplay) {
      timeDisplay.textContent = `${formatSec(t)} / ${formatSec(dur)}`;
    }
    let activeIdx = 0;
    for (let i = 0; i < chapters.length; i++) {
      if (t >= chapters[i].start - 0.05) {
        activeIdx = i;
      }
    }
    chapters.forEach((c, idx) => {
      c.btn.classList.toggle("is-active", idx === activeIdx);
    });
  }

  chapters.forEach((ch) => {
    ch.btn.addEventListener("click", () => {
      if (!video) return;
      video.currentTime = ch.start;
      video.play().catch(() => {});
      syncActiveChapter();
    });
  });

  speedBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      if (!video) return;
      const rate = parseFloat(btn.dataset.speed || "1");
      video.playbackRate = rate;
      speedBtns.forEach((b) => b.classList.toggle("is-active", b === btn));
    });
  });

  if (loopBtn && video) {
    loopBtn.addEventListener("click", () => {
      video.loop = !video.loop;
      loopBtn.classList.toggle("is-active", video.loop);
      loopBtn.textContent = video.loop ? "Loop: On" : "Loop: Off";
    });
  }

  if (video) {
    video.addEventListener("timeupdate", syncActiveChapter);
    video.addEventListener("loadedmetadata", syncActiveChapter);
  }

  // 7-Camera Cinematography Explorer
  const angleItems = Array.from(document.querySelectorAll(".angle-item"));
  const stageImg = document.getElementById("angle-stage-img");
  const stageTitle = document.getElementById("angle-stage-title");
  const stageDesc = document.getElementById("angle-stage-desc");
  const stageCam = document.getElementById("angle-stage-cam");
  const stageTrigger = document.getElementById("angle-stage-trigger");

  function selectAngle(item) {
    angleItems.forEach((el) => el.classList.toggle("is-active", el === item));
    if (stageImg) {
      stageImg.src = item.dataset.src;
      stageImg.alt = item.dataset.title;
    }
    if (stageTitle) stageTitle.textContent = item.dataset.title;
    if (stageDesc) stageDesc.textContent = item.dataset.desc;
    if (stageCam) stageCam.textContent = item.dataset.cam;
    if (stageTrigger) {
      stageTrigger.dataset.lightboxSrc = item.dataset.src;
      stageTrigger.dataset.lightboxCaption = `${item.dataset.cam} — ${item.dataset.title}: ${item.dataset.desc}`;
    }
  }

  angleItems.forEach((item) => {
    item.addEventListener("click", () => selectAngle(item));
  });

  // Keyboard-Navigable Lightbox for all stills, storyboard, and camera angles
  const lightbox = document.getElementById("lightbox");
  const lbImg = document.getElementById("lightbox-img");
  const lbCap = document.getElementById("lightbox-caption");
  const lbClose = document.getElementById("lightbox-close");
  const lbPrev = document.getElementById("lightbox-prev");
  const lbNext = document.getElementById("lightbox-next");

  const galleryTriggers = Array.from(document.querySelectorAll("[data-lightbox-src]"));
  let currentLbIndex = 0;

  function openLightbox(index) {
    const items = Array.from(document.querySelectorAll("[data-lightbox-src]"));
    if (!items.length || !lightbox || !lbImg || !lbCap) return;
    currentLbIndex = (index + items.length) % items.length;
    const el = items[currentLbIndex];
    lbImg.src = el.dataset.lightboxSrc;
    lbImg.alt = el.dataset.lightboxCaption || "";
    lbCap.textContent = el.dataset.lightboxCaption || "";
    lightbox.classList.add("is-open");
    document.body.style.overflow = "hidden";
  }

  function closeLightbox() {
    if (!lightbox) return;
    lightbox.classList.remove("is-open");
    document.body.style.overflow = "";
  }

  galleryTriggers.forEach((el, idx) => {
    el.addEventListener("click", () => openLightbox(idx));
  });

  if (lbClose) lbClose.addEventListener("click", closeLightbox);
  if (lbPrev) lbPrev.addEventListener("click", () => openLightbox(currentLbIndex - 1));
  if (lbNext) lbNext.addEventListener("click", () => openLightbox(currentLbIndex + 1));

  if (lightbox) {
    lightbox.addEventListener("click", (e) => {
      if (e.target === lightbox) closeLightbox();
    });
  }

  document.addEventListener("keydown", (e) => {
    if (!lightbox || !lightbox.classList.contains("is-open")) return;
    if (e.key === "Escape") closeLightbox();
    if (e.key === "ArrowLeft") openLightbox(currentLbIndex - 1);
    if (e.key === "ArrowRight") openLightbox(currentLbIndex + 1);
  });

  // Copy local rebuild commands button
  const copyBtn = document.getElementById("btn-copy-cmd");
  const cmdBlock = document.getElementById("rebuild-commands");
  if (copyBtn && cmdBlock) {
    copyBtn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(cmdBlock.textContent.trim());
        copyBtn.textContent = "Copied";
        setTimeout(() => {
          copyBtn.textContent = "Copy commands";
        }, 1800);
      } catch {
        copyBtn.textContent = "Copy failed";
      }
    });
  }
})();
