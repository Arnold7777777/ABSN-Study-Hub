(() => {
  const platform = navigator.userAgentData?.platform || navigator.platform;
  if (!platform?.startsWith('Win')) return;

  const script = new URL(document.currentScript.src);
  const root = new URL('../../', script);
  const directory = new URL('playlists/', root);
  const cue = document.createElement('link');
  cue.rel = 'stylesheet';
  cue.href = new URL('open-playlist.css', script);
  document.head.append(cue);

  const grouped = new WeakMap();
  for (const download of document.querySelectorAll('a[href]')) {
    const url = new URL(download.href, document.baseURI);
    if (url.origin !== directory.origin || !url.pathname.startsWith(directory.pathname)) continue;

    const file = url.pathname.slice(directory.pathname.length);
    if (!/^[a-z0-9][a-z0-9_-]{0,140}\.(m3u8?|xspf)$/i.test(file)) continue;

    const group = download.closest('.playlist-actions, .acts, .actions, .download-row') || download.parentElement;
    const family = file.replace(/(?:-drive|-local)?\.(?:m3u8?|xspf)$/i, '');
    if (!grouped.has(group)) grouped.set(group, new Set());
    if (grouped.get(group).has(family)) continue;
    grouped.get(group).add(family);

    const launch = document.createElement('a');
    launch.className = 'study-hub-vlc-launch';
    launch.href = `absn-study-vlc://play/${file}`;
    launch.textContent = 'Open in VLC';
    launch.title = 'Open the synced playlist at normal speed with speech leveling on this Windows computer';
    download.before(launch);
  }
})();
