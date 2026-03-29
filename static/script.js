/* ============================================================
   script.js — AI Job Recommender
   ============================================================ */

// ── HOME PAGE FORM ──────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const profileForm = document.getElementById('profileForm');
  if (!profileForm) return;

  profileForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const submitBtn = document.getElementById('submitBtn');
    const loader    = document.getElementById('loader');
    const btnText   = submitBtn.querySelector('.btn-text');

    // Animate button → loading
    submitBtn.disabled = true;
    submitBtn.style.opacity = '0.7';
    btnText.textContent = '⏳ Analyzing…';
    loader.classList.add('active');

    const payload = {
      name:       document.getElementById('name').value.trim(),
      email:      document.getElementById('email').value.trim(),
      skills:     document.getElementById('skills').value.trim(),
      experience: parseInt(document.getElementById('experience').value),
    };

    try {
      // 1. Create / update user
      const userRes = await fetch('/users', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify(payload),
      });
      if (!userRes.ok) throw new Error('Failed to save profile');
      const user = await userRes.json();

      // 2. Trigger recommendation computation
      const recRes = await fetch('/recommend', {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ user_id: user.id }),
      });
      if (!recRes.ok) throw new Error('Recommendation error');

      // 3. Redirect to results
      window.location.href = `/results?user_id=${user.id}`;
    } catch (err) {
      console.error(err);
      showError('Something went wrong — please try again.');
      submitBtn.disabled = false;
      submitBtn.style.opacity = '1';
      btnText.textContent = '🔍 Find Matching Jobs';
      loader.classList.remove('active');
    }
  });
});

// ── RESULTS PAGE ─────────────────────────────────────────────
async function fetchRecommendations(userId) {
  const container = document.getElementById('resultsContainer');
  const loader    = document.getElementById('loader');
  const statsBar  = document.getElementById('statsBar');

  try {
    const res  = await fetch(`/recommend/${userId}`);
    if (!res.ok) throw new Error('Could not fetch recommendations');
    const data = await res.json();

    loader.classList.remove('active');

    if (!data.recommendations?.length) {
      container.innerHTML = `
        <div class="empty-state">
          <div class="icon">🤔</div>
          <h3>No Matches Found</h3>
          <p>Try adding more diverse skills to improve your recommendations.</p>
        </div>`;
      return;
    }

    const recs = data.recommendations;
    const top  = recs[0]?.match_percentage ?? 0;
    const avg  = (recs.reduce((s, r) => s + r.match_percentage, 0) / recs.length).toFixed(1);
    const gaps = recs.reduce((s, r) => s + r.missing_skills.length, 0);

    // Stats bar
    if (statsBar) {
      statsBar.innerHTML = `
        <div class="stat-pill">🏆 Best Match <span class="val">${top}%</span></div>
        <div class="stat-pill">📊 Avg Score <span class="val">${avg}%</span></div>
        <div class="stat-pill">🎯 Roles Found <span class="val">${recs.length}</span></div>
        <div class="stat-pill">📚 Skill Gaps <span class="val">${gaps}</span></div>`;
    }

    // Render cards with staggered delay
    container.innerHTML = recs.map((rec, i) => buildCard(rec, i)).join('');

    // Stagger card animations
    document.querySelectorAll('.job-card').forEach((card, i) => {
      card.style.animationDelay = `${i * 0.1}s`;
    });

    // Animate progress bars after a tick
    requestAnimationFrame(() => {
      document.querySelectorAll('.progress-fill').forEach(bar => {
        const target = bar.dataset.width;
        bar.style.width = target + '%';
      });
    });

  } catch (err) {
    console.error(err);
    loader.classList.remove('active');
    container.innerHTML = `
      <div class="empty-state">
        <div class="icon">⚠️</div>
        <h3>Error Loading Results</h3>
        <p>${err.message}</p>
      </div>`;
  }
}

// ── CARD BUILDER ─────────────────────────────────────────────
function buildCard(rec, index) {
  const pct     = rec.match_percentage;
  const badgeCls = pct >= 70 ? 'high' : pct >= 40 ? 'mid' : 'low';
  const emoji   = pct >= 70 ? '🟢' : pct >= 40 ? '🟡' : '🔴';

  const skillTags = rec.skills_required
    .split(',')
    .filter(Boolean)
    .map(s => `<span class="tag tag-skill">${s.trim()}</span>`)
    .join('');

  const missingSection = rec.missing_skills?.length
    ? `<div class="skills-section">
         <div class="skills-label">📚 Skill Gap Analysis</div>
         <div class="tags-row">
           ${rec.missing_skills.map(s => `<span class="tag tag-missing">− ${s}</span>`).join('')}
         </div>
       </div>`
    : `<div class="all-good">✅ You have all the core skills for this role!</div>`;

  return `
    <div class="job-card" style="animation-delay:${index * 0.1}s">
      <span class="rank-badge"># ${index + 1}</span>

      <div class="job-header">
        <div class="job-title">${rec.job_title}</div>
      </div>

      <div class="match-badge ${badgeCls}" style="margin-bottom:0.8rem;">
        ${emoji} ${pct}% Match
      </div>

      <p class="job-desc">
        ${rec.description}
        <span class="exp-tag">⏳ ${rec.experience_required}+ yrs</span>
      </p>

      <div class="progress-section">
        <div class="progress-header">
          <span class="progress-label">Match Score</span>
          <span class="progress-pct">${pct}%</span>
        </div>
        <div class="progress-track">
          <div class="progress-fill" data-width="${pct}" style="width:0%"></div>
        </div>
      </div>

      <div class="divider"></div>

      <div class="skills-section">
        <div class="skills-label">🛠 Required Skills</div>
        <div class="tags-row">${skillTags}</div>
      </div>

      ${missingSection}
    </div>`;
}

// ── HELPERS ───────────────────────────────────────────────────
function showError(msg) {
  const toast = document.createElement('div');
  toast.textContent = msg;
  Object.assign(toast.style, {
    position: 'fixed', bottom: '2rem', left: '50%',
    transform: 'translateX(-50%)',
    background: 'rgba(239,68,68,0.15)',
    border: '1px solid rgba(239,68,68,0.4)',
    color: '#fca5a5', padding: '0.8rem 1.5rem',
    borderRadius: '10px', fontFamily: "'Space Grotesk', sans-serif",
    fontSize: '0.9rem', zIndex: 9999,
    backdropFilter: 'blur(10px)',
    animation: 'fadeSlideUp 0.3s ease',
  });
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 4000);
}
