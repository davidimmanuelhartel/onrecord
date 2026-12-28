function method() {
  if (!renderingPage) return goPage("methodology");
  show(document.getElementById("research-notes").innerHTML);
}
