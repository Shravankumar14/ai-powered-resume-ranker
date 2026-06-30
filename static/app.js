const fileInput = document.querySelector("#resumes");

if (fileInput) {
  fileInput.addEventListener("change", () => {
    const count = fileInput.files.length;
    fileInput.title = count ? `${count} resume file${count > 1 ? "s" : ""} selected` : "";
  });
}

