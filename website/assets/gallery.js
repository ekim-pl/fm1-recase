const gallery = document.querySelector(".gallery-grid");
const preview = document.querySelector(".gallery-preview");

if (typeof preview.showModal === "function") {
  const image = preview.querySelector("img");
  const title = preview.querySelector("h2");
  let trigger;

  gallery.addEventListener("click", (event) => {
    const link = event.target.closest("a");
    if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

    event.preventDefault();
    trigger = link;
    image.src = link.href;
    image.alt = link.querySelector("img").alt;
    title.textContent = link.querySelector("span").textContent;
    preview.showModal();
  });

  preview.addEventListener("click", (event) => {
    if (event.target === preview) preview.close();
  });

  preview.addEventListener("close", () => trigger.focus());
}
