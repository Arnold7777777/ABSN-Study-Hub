const fullLecture = document.getElementById("full-video");
const lectureVideo = fullLecture.querySelector("video");
const chapterList = fullLecture.querySelector(".mk-chapters");
const chapterButtons = chapterList.querySelectorAll("button");
let videoUrl;

fullLecture.querySelector("input[type=file]").addEventListener("change", (event) => {
  const [file] = event.target.files;
  if (!file) return;
  if (videoUrl) URL.revokeObjectURL(videoUrl);
  videoUrl = URL.createObjectURL(file);
  lectureVideo.src = videoUrl;
  lectureVideo.hidden = false;
  chapterButtons.forEach((button) => { button.disabled = true; });
});

lectureVideo.addEventListener("loadedmetadata", () => {
  chapterButtons.forEach((button) => {
    button.disabled = Number(button.dataset.start) >= lectureVideo.duration;
  });
});

chapterList.addEventListener("click", (event) => {
  const chapter = event.target.closest("button[data-start]");
  if (!chapter || chapter.disabled) return;
  lectureVideo.currentTime = Number(chapter.dataset.start);
  lectureVideo.play().catch(() => {});
  lectureVideo.scrollIntoView({ block: "nearest" });
});
