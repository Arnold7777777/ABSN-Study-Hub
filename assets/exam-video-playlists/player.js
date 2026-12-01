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
