const overview = document.getElementById("watch");
const playButton = overview.querySelector("[data-play-overview]");
const player = overview.querySelector("video");
const status = overview.querySelector("[data-overview-status]");

playButton.hidden = false;

function reportPlaybackError() {
  status.textContent = "The player couldn’t start. Tap Open MP4 directly to watch.";
  status.hidden = false;
}

playButton.addEventListener("click", () => {
  status.hidden = true;
  if (player.paused) {
    player.play().catch(reportPlaybackError);
  } else {
    player.pause();
  }
});

player.addEventListener("error", reportPlaybackError);

player.addEventListener("playing", () => {
  status.hidden = true;
  playButton.textContent = "Pause overview";
});

player.addEventListener("pause", () => {
  playButton.textContent = player.ended ? "▶ Replay overview" : "▶ Play overview";
});
