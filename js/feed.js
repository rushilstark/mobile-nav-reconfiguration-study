/**
 * Realistic Instagram-like Feed Interface Simulator
 * Provides organic social media interaction context (stories, posts, double-tap heart, captions)
 * so pointing tasks operate in authentic mobile contexts rather than artificial sterile test frames.
 */

export class FeedManager {
  constructor(containerElement) {
    this.container = containerElement;
    this.posts = [
      {
        id: 1,
        author: 'alex_wanderlust',
        authorAvatar: 'https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&w=120&q=80',
        location: 'Kyoto, Japan',
        imageUrl: 'https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?auto=format&fit=crop&w=700&q=80',
        caption: 'Golden hour wandering through bamboo paths. Pure tranquility. 🎋⛩️',
        likes: 1420,
        liked: false,
        timeAgo: '2h ago'
      },
      {
        id: 2,
        author: 'design_arch',
        authorAvatar: 'https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&w=120&q=80',
        location: 'Stockholm, Sweden',
        imageUrl: 'https://images.unsplash.com/photo-1513694203232-719a280e022f?auto=format&fit=crop&w=700&q=80',
        caption: 'Minimalist Nordic aesthetics in modern residential architecture. Form meets function.',
        likes: 894,
        liked: false,
        timeAgo: '4h ago'
      },
      {
        id: 3,
        author: 'culinary_crafts',
        authorAvatar: 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=120&q=80',
        location: 'San Francisco, CA',
        imageUrl: 'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=700&q=80',
        caption: 'Artisan sourdough with charred heirloom tomatoes and basil emulsion. 🍞🍅',
        likes: 2150,
        liked: false,
        timeAgo: '6h ago'
      },
      {
        id: 4,
        author: 'nature_odyssey',
        authorAvatar: 'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=120&q=80',
        location: 'Banff National Park, Canada',
        imageUrl: 'https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=700&q=80',
        caption: 'First light hitting the peaks across Moraine Lake. The reflection was like glass. 🏔️✨',
        likes: 3890,
        liked: false,
        timeAgo: '8h ago'
      }
    ];

    this.stories = [
      { name: 'Your Story', avatar: 'https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?auto=format&fit=crop&w=120&q=80', isUser: true, unread: false },
      { name: 'elena_v', avatar: 'https://images.unsplash.com/photo-1544005313-94ddf0286df2?auto=format&fit=crop&w=120&q=80', unread: true },
      { name: 'marcus_k', avatar: 'https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?auto=format&fit=crop&w=120&q=80', unread: true },
      { name: 'chloe.art', avatar: 'https://images.unsplash.com/photo-1517841905240-472988babdf9?auto=format&fit=crop&w=120&q=80', unread: true },
      { name: 'urban_lens', avatar: 'https://images.unsplash.com/photo-1522075469751-3a6694fb2f61?auto=format&fit=crop&w=120&q=80', unread: true },
      { name: 'dev_daily', avatar: 'https://images.unsplash.com/photo-1570295999919-56ceb5ecca61?auto=format&fit=crop&w=120&q=80', unread: false }
    ];

    this.lastTap = 0;
  }

  render() {
    if (!this.container) return;

    this.container.innerHTML = `
      <!-- Stories Bar -->
      <div class="stories-bar" id="stories-bar">
        ${this.stories.map(s => `
          <div class="story-item ${s.unread ? 'has-story' : ''}">
            <div class="story-ring">
              <img src="${s.avatar}" alt="${s.name}" class="story-avatar" />
              ${s.isUser ? '<span class="story-add-badge">+</span>' : ''}
            </div>
            <span class="story-label">${s.name}</span>
          </div>
        `).join('')}
      </div>

      <!-- Feed Posts Container -->
      <div class="feed-posts" id="feed-posts">
        ${this.posts.map(post => this.renderPostHTML(post)).join('')}
      </div>
    `;

    this.bindEvents();
  }

  renderPostHTML(post) {
    return `
      <article class="feed-card" data-post-id="${post.id}">
        <!-- Post Header -->
        <header class="card-header">
          <div class="header-author">
            <img src="${post.authorAvatar}" alt="${post.author}" class="card-avatar" />
            <div class="author-meta">
              <span class="author-name">${post.author}</span>
              <span class="post-location">${post.location}</span>
            </div>
          </div>
          <button class="more-options-btn" aria-label="More options">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="5" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="12" cy="19" r="2"/></svg>
          </button>
        </header>

        <!-- Post Media -->
        <div class="card-media-wrapper" data-post-media="${post.id}">
          <img src="${post.imageUrl}" alt="Post image" class="card-image" loading="lazy" />
          <div class="heart-animation-overlay">
            <svg viewBox="0 0 24 24" fill="#ff3040" width="80" height="80"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>
          </div>
        </div>

        <!-- Post Actions -->
        <div class="card-actions">
          <div class="left-actions">
            <button class="action-btn like-btn ${post.liked ? 'liked' : ''}" data-action="like">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="${post.liked ? '#ff3040' : 'none'}" stroke="${post.liked ? '#ff3040' : 'currentColor'}" stroke-width="2"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg>
            </button>
            <button class="action-btn comment-btn" data-action="comment">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>
            </button>
            <button class="action-btn share-btn" data-action="share">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>
            </button>
          </div>
          <button class="action-btn save-btn" data-action="save">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>
          </button>
        </div>

        <!-- Likes & Caption -->
        <div class="card-footer">
          <div class="likes-count">${post.likes.toLocaleString()} likes</div>
          <div class="caption-text">
            <strong>${post.author}</strong> ${post.caption}
          </div>
          <div class="post-time">${post.timeAgo}</div>
        </div>
      </article>
    `;
  }

  bindEvents() {
    // Double tap like on images
    this.container.querySelectorAll('.card-media-wrapper').forEach(wrapper => {
      wrapper.addEventListener('pointerup', (e) => {
        const currentTime = new Date().getTime();
        const tapLength = currentTime - this.lastTap;
        if (tapLength < 300 && tapLength > 0) {
          const postId = Number(wrapper.dataset.postMedia);
          this.triggerDoubleTapLike(wrapper, postId);
          e.preventDefault();
        }
        this.lastTap = currentTime;
      });
    });

    // Action button clicks
    this.container.querySelectorAll('.action-btn.like-btn').forEach(btn => {
      btn.addEventListener('click', (e) => {
        const card = e.target.closest('.feed-card');
        const postId = Number(card.dataset.postId);
        this.toggleLike(postId, card);
      });
    });
  }

  triggerDoubleTapLike(wrapper, postId) {
    const post = this.posts.find(p => p.id === postId);
    if (post && !post.liked) {
      post.liked = true;
      post.likes++;
    }

    const overlay = wrapper.querySelector('.heart-animation-overlay');
    if (overlay) {
      overlay.classList.add('animate-heart');
      setTimeout(() => overlay.classList.remove('animate-heart'), 800);
    }

    const card = wrapper.closest('.feed-card');
    const likeBtn = card.querySelector('.like-btn');
    if (likeBtn) likeBtn.classList.add('liked');
    const countEl = card.querySelector('.likes-count');
    if (countEl && post) countEl.textContent = `${post.likes.toLocaleString()} likes`;
  }

  toggleLike(postId, card) {
    const post = this.posts.find(p => p.id === postId);
    if (!post) return;

    post.liked = !post.liked;
    post.likes += post.liked ? 1 : -1;

    const likeBtn = card.querySelector('.like-btn');
    const countEl = card.querySelector('.likes-count');

    if (likeBtn) {
      likeBtn.classList.toggle('liked', post.liked);
      likeBtn.innerHTML = `
        <svg width="24" height="24" viewBox="0 0 24 24" fill="${post.liked ? '#ff3040' : 'none'}" stroke="${post.liked ? '#ff3040' : 'currentColor'}" stroke-width="2">
          <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>
        </svg>
      `;
    }
    if (countEl) countEl.textContent = `${post.likes.toLocaleString()} likes`;
  }
}
