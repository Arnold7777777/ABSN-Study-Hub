// Each chapter is a working Drive link, even before this script loads.
const fullLecture = document.getElementById("full-video");
const lectureVideo = fullLecture.querySelector("video");
const chapterList = fullLecture.querySelector(".mk-chapters");
const picker = fullLecture.querySelector("input[type=file]");
const reset = fullLecture.querySelector(".mk-reset");
const statusLine = fullLecture.querySelector(".mk-destination");
const driveHint = statusLine.textContent;
let videoUrl;

function useDrive(message) {
  lectureVideo.pause();
  lectureVideo.removeAttribute("src");
  lectureVideo.load();
  lectureVideo.hidden = reset.hidden = true;
  picker.value = "";
  URL.revokeObjectURL(videoUrl);
  videoUrl = null;
  statusLine.textContent = message + driveHint;
}

reset.addEventListener("click", () => {
  useDrive("");
  picker.focus();
});

picker.addEventListener("change", () => {
  const [file] = picker.files;
  if (!file) return;
  if (videoUrl) URL.revokeObjectURL(videoUrl);
  videoUrl = URL.createObjectURL(file);
  lectureVideo.src = videoUrl;
  lectureVideo.hidden = reset.hidden = false;
  statusLine.textContent = "Loading your MP4… Until it’s ready, chapters open in Drive.";
});

lectureVideo.addEventListener("error", () => {
  if (videoUrl && lectureVideo.error) useDrive("This video could not open. Try another MP4. ");
});

lectureVideo.addEventListener("loadedmetadata", () => {
  if (!videoUrl) return;
  const short = Array.from(chapterList.querySelectorAll("a")).some(
    link => Number(link.dataset.start) >= lectureVideo.duration
  );
  statusLine.textContent = short
    ? "This file is shorter than the chapter list. Later chapters open in Drive."
    : "Tap a time to play the chapter in your selected MP4.";
});

chapterList.addEventListener("click", (event) => {
  const link = event.target.closest("a[data-start]");
  if (!link || !videoUrl || !lectureVideo.readyState || event.ctrlKey || event.metaKey ||
      event.shiftKey || event.altKey || event.button !== 0) return;
  const start = Number(link.dataset.start);
  if (!(start < lectureVideo.duration)) return;
  event.preventDefault();
  const selected = videoUrl;
  fullLecture.querySelector(".mk-offline").open = true;
  lectureVideo.currentTime = start;
  lectureVideo.play().catch(error => {
    if (selected !== videoUrl || error.name === "AbortError") return;
    statusLine.textContent = "Press Play on the video, or switch back to Google Drive.";
  });
  lectureVideo.scrollIntoView({ block: "center", behavior: "instant" });
});
