#!/usr/bin/env python3
"""Separa de data/content.json lo que no debe publicarse y lo cifra.

La pagina de evidencias es privada, pero ponerle una contrasena en
JavaScript no la hace privada: en un sitio estatico el navegador
descarga el fichero igualmente y la comprobacion se salta mirando el
codigo. Peor aun, el material sensible vivia dentro de content.json,
que es publico porque lo carga la portada, de modo que bastaba abrir
/data/content.json para leerlo entero sin pasar por evidencias.

Aqui ese material se saca a un fichero aparte y se cifra con
AES-GCM de 256 bits, con la clave derivada de la contrasena por
PBKDF2-SHA256. Sin la contrasena el fichero publicado es ruido: no
hay comprobacion que saltarse porque no hay nada legible que ocultar.

  python3 scripts/privado.py separar   # saca los bloques a data/privado.json
  python3 scripts/privado.py cifrar    # pide la contrasena y escribe data/privado.enc

La contrasena se teclea y no se guarda en ningun sitio.
"""
import base64
import collections
import getpass
import hashlib
import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CONTENT = RAIZ / "data/content.json"
CLARO = RAIZ / "data/privado.json"
CIFRADO = RAIZ / "data/privado.enc"

# Bloques enteros que solo usa evidencias.html.
BLOQUES = ["estimate", "paperwork", "aneca_picks", "self_report", "appointments"]
# Y campos sueltos de un bloque que si es publico: el merito se
# ensena, pero no la nota de con quien hay que hablar para probarlo.
CAMPOS = {"degree_design": ["how_to_prove", "certificate"]}

ITER = 310_000


def carga(p):
    return json.loads(p.read_text(encoding="utf-8"),
                      object_pairs_hook=collections.OrderedDict)


def guarda(p, o):
    p.write_text(json.dumps(o, ensure_ascii=False, indent=1) + "\n",
                 encoding="utf-8")


def separar():
    c = carga(CONTENT)
    fuera = carga(CLARO) if CLARO.exists() else collections.OrderedDict()
    fuera["_readme"] = (
        "Lo que no se publica: el pronostico de puntuacion, el estado del "
        "papeleo, que se elige para cada cupo, el autoinforme y los "
        "nombramientos. Vivia en content.json, que es publico, asi que "
        "cualquiera podia leerlo sin pasar por evidencias.html. Este fichero "
        "esta en .gitignore y no se sube nunca; lo que se publica es su "
        "version cifrada, data/privado.enc, que genera scripts/privado.py.")
    movidos = []
    for k in BLOQUES:
        if k in c:
            fuera[k] = c.pop(k)
            movidos.append(k)
    for k, campos in CAMPOS.items():
        if k not in c:
            continue
        guardados = collections.OrderedDict()
        for item in (c[k].get("items") or []):
            for campo in campos:
                if campo in item:
                    guardados.setdefault(campo, []).append(item.pop(campo))
        if guardados:
            fuera[k + "_extra"] = guardados
            movidos.append(f"{k} ({', '.join(campos)})")
    guarda(CONTENT, c)
    guarda(CLARO, fuera)
    print(f"fuera de content.json: {', '.join(movidos) or 'nada'}")
    print(f"escrito {CLARO.relative_to(RAIZ)} (no se sube: esta en .gitignore)")


def cifrar():
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError:
        sys.exit("falta la biblioteca cryptography: pip3 install cryptography")
    if not CLARO.exists():
        sys.exit(f"no existe {CLARO}: ejecuta antes 'separar'")
    clave_txt = getpass.getpass("Contrasena para evidencias: ")
    if len(clave_txt) < 8:
        sys.exit("demasiado corta: ocho caracteres como minimo")
    if clave_txt != getpass.getpass("Reptela: "):
        sys.exit("no coinciden")
    sal = os.urandom(16)
    iv = os.urandom(12)
    clave = hashlib.pbkdf2_hmac("sha256", clave_txt.encode(), sal, ITER, 32)
    datos = CLARO.read_text(encoding="utf-8").encode()
    cripto = AESGCM(clave).encrypt(iv, datos, None)
    CIFRADO.write_text(json.dumps({
        "_readme": ("Cifrado con AES-GCM de 256 bits; la clave sale de la "
                    "contrasena por PBKDF2-SHA256. Sin ella esto es ruido."),
        "kdf": "PBKDF2-SHA256", "iter": ITER,
        "salt": base64.b64encode(sal).decode(),
        "iv": base64.b64encode(iv).decode(),
        "data": base64.b64encode(cripto).decode(),
    }, indent=1) + "\n", encoding="utf-8")
    print(f"escrito {CIFRADO.relative_to(RAIZ)} · "
          f"{len(datos)} bytes en claro -> {len(cripto)} cifrados")


if __name__ == "__main__":
    accion = sys.argv[1] if len(sys.argv) > 1 else ""
    if accion == "separar":
        separar()
    elif accion == "cifrar":
        cifrar()
    else:
        sys.exit(__doc__)
