document.addEventListener("DOMContentLoaded", () => {
  const now = new Date();

  // Développer ou réduire la Sidebar
  const sidebar = document.querySelector(".app-sidebar");
  const sidebarReduced = document.querySelector(".app-sidebar.reduced");
  const btnToggleReduceSidebar = document.getElementById(
    "btnToggleReduceSidebar",
  );
  const btnToggleShowSidebar = document.getElementById("btnToggleShowSidebar");

  const showSidebar = () => {
    if (sidebar.classList.contains("d-none")) {
      sidebar.classList.remove("d-none");
      sidebarReduced.classList.add("d-none");
    }
  };

  const reduceSidebar = () => {
    if (sidebarReduced.classList.contains("d-none")) {
      sidebarReduced.classList.remove("d-none");
      sidebar.classList.add("d-none");
    }
  };

  btnToggleReduceSidebar?.addEventListener("click", reduceSidebar);
  btnToggleShowSidebar?.addEventListener("click", showSidebar);

  // Copie de le presse-papier
  const btnsCopy = document.querySelectorAll("#btnCopy");
  btnsCopy.forEach((btn) => {
    btn.addEventListener("click", () => {
      const toCopy = document.querySelectorAll("#toCopy");
      toCopy.forEach((id) => {
        navigator.clipboard
          .writeText(id.textContent || id.value)
          .then(() => {
            const copyIcon = btn.querySelector(".fa-copy");
            if (copyIcon) {
              copyIcon.remove();
            }

            const oldIcon = btn.querySelector(".fa-check");
            if (oldIcon) {
              oldIcon.remove();
            }

            const icon = document.createElement("i");
            icon.className = "fa-solid fa-check";
            btn.appendChild(icon);
          })
          .catch((e) => {
            console.error("Erreur lors de la copie : ", e);
          });
      });
    });
  });

  // Afficher le bouton de retour vers la route "/"
  const sidebarBrand = document.getElementById("sidebarBrand");
  const appBrand = sidebarBrand?.querySelector("#appBrand");
  const backButton = sidebarBrand?.querySelector("#backButton");

  sidebarBrand?.addEventListener("mouseenter", () => {
    appBrand.style.transform = "translateY(-50px)";
    backButton.style.transform = "translateY(-50px)";
  });

  sidebarBrand?.addEventListener("mouseleave", () => {
    appBrand.style.transform = "translateY(0)";
    backButton.style.transform = "translateY(0)";
  });

  // Greeting Label
  const greetingLabel = document.querySelector("#greetingLabel");
  const currentHour = now.getUTCHours();
  if (currentHour >= 18 && currentHour <= 23) {
    greetingLabel.textContent = "Bonsoir";
  } else {
    greetingLabel.textContent = "Bonjour";
  }

  // Année actuelle
  const currentYear = document.querySelector("#currentYear");
  currentYear.textContent = now.getUTCFullYear();
});
