function showMessage() {
  const message = decodeURIComponent(location.hash.slice(1));
  const box = document.getElementById("message");
  box.innerHTML = "<b>" + message + "</b>";
}

window.addEventListener("hashchange", showMessage);
