const fullLecture = document.getElementById("full-video");
const lectureVideo = fullLecture.querySelector("video");
let lastChapter = 0;

fullLecture.querySelector(".mk-chapters").addEventListener("click", (event) => {
  const chapter = event.target.closest("button[data-start]");
  if (!chapter) return;
  lastChapter = Number(chapter.dataset.start);
  if (lectureVideo.readyState) {
    lectureVideo.currentTime = lastChapter;
  }
  lectureVideo.play().catch(() => {});
  lectureVideo.scrollIntoView({ block: "nearest" });
});

lectureVideo.addEventListener("loadedmetadata", () => {
  if (lastChapter) lectureVideo.currentTime = lastChapter;
});
