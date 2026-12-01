(() => {
  for (const exam of document.querySelectorAll('.exam-video .exam-list')) {
    const tracks = [...exam.querySelectorAll('button[data-media]')];
    const start = exam.querySelector('[data-start]');
    const player = exam.querySelector('.player');
    if (!start || !player || !tracks.length) continue;
    const video = player.querySelector('video');
    const status = player.querySelector('[data-playing]');
    const fallback = player.querySelector('[data-drive]');
    let index = 0;

    function play(position, focus) {
      const track = tracks[position];
      index = position;
      player.hidden = false;
      for (const other of document.querySelectorAll('.exam-video .player video')) {
        if (other !== video) other.pause();
      }
      for (const item of tracks) item.removeAttribute('aria-current');
      track.setAttribute('aria-current', 'true');
      fallback.href = track.dataset.drive;
      status.textContent = `Now playing ${position + 1} of ${tracks.length} · ${track.textContent.trim()}`;
      video.src = track.dataset.media;
      video.defaultPlaybackRate = 1;
      video.playbackRate = 1;
      video.play().catch(() => {});
      if (focus) {
        player.focus({preventScroll: true});
        player.scrollIntoView({block: 'nearest'});
      }
    }

    start.addEventListener('click', () => play(0, true));
    tracks.forEach((track, i) => track.addEventListener('click', () => play(i, true)));
    video.addEventListener('ended', () => {
      if (index + 1 < tracks.length) play(index + 1, false);
    });
    video.addEventListener('error', () => {
      status.textContent = 'Open this video in Google Drive or use the offline VLC playlist.';
    });
  }
})();

/* Caroline, 1 Dec: open the playlists in VLC on Android and iPhone. Both buttons are always on the page (classmates
   use either phone); on a phone, the one that fits moves to the front and turns orange. */
(() => {
  const ua = navigator.userAgent || '';
  const android = /Android/i.test(ua);
  const ios = /iPad|iPhone|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  if (!android && !ios) return;
  for (const mine of document.querySelectorAll(android ? 'a.vlc-android' : 'a.vlc-ios')) {
    mine.classList.add('mine');
    mine.parentNode.insertBefore(mine, mine.parentNode.firstChild);
  }
})();
