// Simple UX improvements: search filter + loading overlay
document.addEventListener("DOMContentLoaded", () => {
  const searchInput = document.querySelector("#searchTitle");
  const select = document.querySelector("select[name='title']");
  const form = document.querySelector("form");
  const overlay = document.querySelector("#overlay");

  // Filter dropdown options by search
  if (searchInput && select) {
    const allOptions = Array.from(select.options).map(o => ({ value: o.value, text: o.text }));
    searchInput.addEventListener("input", () => {
      const q = searchInput.value.toLowerCase().trim();
      select.innerHTML = "";
      allOptions
        .filter(o => o.text.toLowerCase().includes(q))
        .forEach(o => {
          const opt = document.createElement("option");
          opt.value = o.value;
          opt.textContent = o.text;
          select.appendChild(opt);
        });
    });
  }

  // Show loading overlay on submit
  if (form && overlay) {
    form.addEventListener("submit", () => {
      overlay.style.display = "flex";
    });
  }
});