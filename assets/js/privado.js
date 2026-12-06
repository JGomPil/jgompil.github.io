/* Lo privado de la pagina de evidencias.
 *
 * Una "contrasena" comprobada en JavaScript no protege nada en un
 * sitio estatico: el navegador ya se ha descargado la pagina y la
 * comprobacion se salta mirando el codigo. Asi que aqui no se
 * comprueba ninguna contrasena. Lo que hay publicado es un bloque
 * cifrado con AES-GCM, y la contrasena es lo unico con lo que se
 * puede descifrar: si es la que no es, no sale un "acceso denegado",
 * sale que el descifrado falla, porque no hay texto que leer.
 *
 * En local, sirviendo el repo con el fichero en claro al lado, se
 * usa ese y no se pide nada: es la copia de trabajo.
 */
(function (global) {
  "use strict";

  const B64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));

  async function descifra(sobre, clave) {
    const enc = new TextEncoder();
    const base = await crypto.subtle.importKey(
      "raw", enc.encode(clave), "PBKDF2", false, ["deriveKey"]);
    const k = await crypto.subtle.deriveKey(
      { name: "PBKDF2", salt: B64(sobre.salt),
        iterations: sobre.iter, hash: "SHA-256" },
      base, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
    const claro = await crypto.subtle.decrypt(
      { name: "AES-GCM", iv: B64(sobre.iv) }, k, B64(sobre.data));
    return JSON.parse(new TextDecoder().decode(claro));
  }

  /* La primera version de esto escribia el formulario en
     document.body.innerHTML, y con ello se llevaba por delante los
     contenedores de la pagina -#b1, #b8, #b9- que evidencias.js
     rellena despues: la contrasena se aceptaba, los datos se
     descifraban y no aparecia nada, porque ya no habia donde
     pintarlos. Ahora el formulario es una capa encima que se quita
     al abrir, y la pagina de debajo queda intacta. */
  function capa() {
    let c = document.getElementById("pw-capa");
    if (c) return c;
    c = document.createElement("div");
    c.id = "pw-capa";
    c.className = "pw";
    document.body.appendChild(c);
    return c;
  }

  function pide(sobre, intento) {
    return new Promise((resolve) => {
      const c = capa();
      c.innerHTML = `
        <form class="pw-box" id="pw-f">
          <h1>Evidencias</h1>
          <p>Esta página es privada. Su contenido está cifrado:
             sin la contraseña no hay nada que leer.</p>
          ${intento ? `<p class="pw-no">Esa no es. Inténtalo otra vez.</p>` : ""}
          <label for="pw-i">Contraseña</label>
          <input id="pw-i" type="password" autocomplete="current-password"
                 required>
          <button type="submit">Abrir</button>
        </form>`;
      const campo = c.querySelector("#pw-i");
      campo.focus();
      c.querySelector("#pw-f").addEventListener("submit", (e) => {
        e.preventDefault();
        resolve(campo.value);
      });
    });
  }

  function quita() {
    const c = document.getElementById("pw-capa");
    if (c) c.remove();
  }

  /* Devuelve los datos privados, o null si la pagina se abre sin
     ellos. Nunca guarda la contrasena: al recargar se vuelve a pedir,
     que es lo que se espera de algo privado en un ordenador prestado. */
  global.cargaPrivado = async function () {
    const claro = await fetch("data/privado.json").then(
      (r) => (r.ok ? r.json() : null)).catch(() => null);
    if (claro) return claro;

    const sobre = await fetch("data/privado.enc").then(
      (r) => (r.ok ? r.json() : null)).catch(() => null);
    if (!sobre) return null;

    for (let i = 0; ; i++) {
      const clave = await pide(sobre, i > 0);
      try {
        const datos = await descifra(sobre, clave);
        quita();
        return datos;
      } catch (_) { /* clave mala: se vuelve a preguntar */ }
    }
  };
}(window));
