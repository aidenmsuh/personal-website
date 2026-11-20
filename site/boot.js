// Runs before the page is drawn: picks the language and prepares the entrance.
(() => {
  const root = document.documentElement;
  let lang = null;
  try { lang = localStorage.getItem("lang"); } catch {}
  root.lang = lang || (navigator.language.startsWith("ko") ? "ko" : "en");
  // Korean fonts: main.js starts them for everyone (English visitors: just after the page has loaded),
  // so switching language never changes a letter. Korean visitors need them at once, so they start here.
  // It resolves once the Korean fonts are downloaded, so a switch can wait for them.
  if (root.lang === "ko") for (const file of ["kr-sans-800.9987315a.woff2", "galmuri11-bold.d8d72147.woff2"]) {
    const link = document.createElement("link");
    Object.assign(link, { rel: "preload", as: "font", type: "font/woff2", crossOrigin: "", href: "fonts/" + file });
    document.head.append(link);
  }
  let ready;
  window.loadKorean = () => ready ||= Promise.all(["400 1em KR Sans", "800 1em KR Sans", "1em Galmuri"]
    .map((font) => document.fonts.load(font, "가"))).catch(() => {});
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) {
    root.classList.add("is-booting", "has-cover", "is-held");
    setTimeout(() => root.classList.remove("is-booting", "has-cover", "is-held"), 6000);
  }
})();
