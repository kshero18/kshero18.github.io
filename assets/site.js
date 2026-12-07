const controls = document.querySelector("[data-filters]");

if (controls) {
  const buttons = [...controls.querySelectorAll("[data-filter]")];
  const projects = [...document.querySelectorAll("[data-project]")];
  const status = document.querySelector("[data-count]");

  controls.hidden = false;
  for (const button of buttons) {
    button.addEventListener("click", () => {
      const filter = button.dataset.filter;
      for (const option of buttons) {
        option.setAttribute("aria-pressed", String(option === button));
      }

      let visible = 0;
      for (const project of projects) {
        const matches = filter === "all" || project.dataset.categories.split(" ").includes(filter);
        project.hidden = !matches;
        visible += Number(matches);
      }
      status.textContent = `${visible} project${visible === 1 ? "" : "s"} shown`;
    });
  }
}
