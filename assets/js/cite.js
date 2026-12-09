// Copy a paper's BibTeX from its open "cite" panel.
document.addEventListener("click", function (e) {
  var btn = e.target.closest && e.target.closest(".cite .copy");
  if (!btn) return;
  var pre = btn.parentNode.querySelector("pre");
  if (!pre || !navigator.clipboard) return;
  navigator.clipboard.writeText(pre.textContent).then(function () {
    btn.textContent = "Copied";
    setTimeout(function () { btn.textContent = "Copy"; }, 1500);
  });
});
