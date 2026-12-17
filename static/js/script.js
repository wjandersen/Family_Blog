function addFileInput() {
  const container = document.getElementById("file-container");
  const input = document.createElement("input");
  input.type = "file";
  input.name = "files";
  input.multiple = true;
  input.accept = "image/*,video/*";
  container.appendChild(input);
  container.appendChild(document.createElement("br"));
}
