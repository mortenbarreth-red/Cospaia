/* Felles menybygger for Business (verktøy) og Entertainment (spill og reiser).
   Hver oppføring har { tittel, beskrivelse, url }.
   Står url tom ("") vises oppføringen grået ut med «Lenke kommer». */

function byggMeny(listeElement, liste, tomTekst) {
  if (liste.length === 0) {
    const li = document.createElement("li");
    li.className = "menu-empty";
    li.textContent = tomTekst;
    listeElement.appendChild(li);
    return;
  }

  liste.forEach((o) => {
    const li = document.createElement("li");
    const harLenke = typeof o.url === "string" && o.url.trim() !== "";

    const rad = document.createElement(harLenke ? "a" : "div");
    rad.className = "menu-item" + (harLenke ? "" : " is-pending");
    if (harLenke) rad.href = o.url;

    const tekst = document.createElement("span");
    const tittel = document.createElement("span");
    tittel.className = "menu-title";
    tittel.textContent = o.tittel;
    tekst.appendChild(tittel);

    if (o.beskrivelse) {
      const beskrivelse = document.createElement("span");
      beskrivelse.className = "menu-desc";
      beskrivelse.textContent = o.beskrivelse;
      tekst.appendChild(beskrivelse);
    }

    const hale = document.createElement("span");
    if (harLenke) {
      hale.className = "menu-arrow";
      hale.setAttribute("aria-hidden", "true");
      hale.textContent = "→";
    } else {
      hale.className = "menu-pending-note";
      hale.textContent = "Lenke kommer";
    }

    rad.appendChild(tekst);
    rad.appendChild(hale);
    li.appendChild(rad);
    listeElement.appendChild(li);
  });
}
