# CipherMorph — Encriptador Metamórfico Visual

Aplicación de escritorio para Windows que cifra y descifra mensajes de 1 a 10 caracteres con dos métodos originales y reversibles. Incluye modo educativo con visualización paso a paso, icono personalizado y script de empaquetado a `.exe`.

**Archivos Clave**
- `dist/CipherMorph.exe` ejecutable listo para usar
- `build_exe.ps1` script para reconstruir el `.exe`
- `run_ciphermorph.py` lanzador para empaquetado
- `app/ciphermorph/app.py` interfaz principal
- `docs/tecnica.md` documento técnico
- `docs/triptico.html` tríptico imprimible

**Compatibilidad**
- Windows 10/11. No requiere instalación ni privilegios de administrador para ejecutar el `.exe`.

**Reglas De Entrada**
- Longitud: 1–10 caracteres
- Caracteres válidos: `a–z`, `A–Z`, `0–9`
- Sin espacios ni símbolos

**Menú Principal**
- Encriptar
- Desencriptar
- Salir

**Métodos Criptográficos**
- A — Híbrido Caótico‑Visual: keystream caótico (mapa logístico) + rotación posicional cuadrática + morfograma alfanumérico (pares). Cabecera: `A` + `seed` base62 (8) + longitud base62 (1).
- B — Afin‑Helicoidal: transformación afín por posición + empaquetado en triples base62 con offset. Cabecera: `B` + `seed` base62 (6) + longitud base62 (1) + `a` base62 (2).
- Ambos métodos son reversibles caracter por caracter y validados para el alfabeto base62.

**Semilla**
- Temporal (predeterminada): basada en milisegundos; el mismo texto nunca se cifra igual dos veces.
- Manual (opcional): ingresa un entero para reproducibilidad. La semilla usada va embebida en la cabecera.

**Modo Educativo**
- Muestra una tabla con los pasos y valores intermedios (índices, keystream/rotaciones/bloques) para comprender el algoritmo.

**Abrir El Ejecutable**
- Doble clic en `dist/CipherMorph.exe`.
- Si aparece SmartScreen: “Más información” → “Ejecutar de todas formas”.
- Verás un splash y luego la ventana con el menú principal.

**Guía De Uso Completa**
- Encriptar
  - Escribe el texto (1–10, solo alfanumérico).
  - Selecciona el método: `A` o `B`.
  - Elige “Semilla temporal” o ingresa una semilla manual.
  - Opcional: activa “Modo educativo”.
  - Clic en `Encriptar`. Copia el resultado con `Copiar`.
- Desencriptar
  - Pega el texto cifrado (debe comenzar con `A` o `B`).
  - Selecciona el método correspondiente.
  - Clic en `Desencriptar`. Debe reproducir exactamente el original.
- Salir
  - Clic en `Salir` o cierra la ventana.

**Validaciones Y Errores Comunes**
- “Ingrese un texto (1 a 10 caracteres)”: faltan datos o longitud inválida.
- “Solo se permiten letras y números, sin espacios”: hay símbolos o espacios.
- “Cabecera no coincide…” o “Carga útil no coincide…”: el texto cifrado está incompleto o no corresponde al método seleccionado.
- “Semilla inválida”: la semilla manual debe ser un número entero.

**Ejemplos Rápidos**
- Texto: `Hola123` → Método `A` con semilla manual `12345` → Cifrado tipo `A…` (si usas semilla temporal cambiará en cada ejecución).
- Texto: `Z9` → Método `B` → Cifrado tipo `B…`.
- Desencriptar: pega el `A…` o `B…` y obtienes el mismo texto original.

**Reconstruir El .exe (opcional)**
- Requisitos para construir: Python 3.10+ en Windows. El script instala `pyinstaller` y `pillow` automáticamente.
- Comandos:
  - `powershell -ExecutionPolicy Bypass -File build_exe.ps1 -Clean`
  - El ejecutable queda en `dist/CipherMorph.exe`.
- Si aparece “Acceso denegado” al compilar, cierra cualquier `CipherMorph.exe` abierto y repite el build.

**Ejecución Desde Código Fuente (opcional)**
- `python run_ciphermorph.py`
- o `python -m app.ciphermorph.app`

**Formato Del Texto Cifrado**
- Método A: `A` + `seed(8)` + `len(1)` + payload (2×N chars por morfograma).
- Método B: `B` + `seed(6)` + `len(1)` + `a(2)` + payload (3×bloques empaquetados).
- La cabecera permite identificar el método y recuperar la semilla usada.

**Contenido Para Tríptico (copiar/pegar)**
- Instalación: “Copie `CipherMorph.exe` a una carpeta y ábralo. No requiere internet ni instalación. Si Windows SmartScreen aparece: Más información → Ejecutar de todas formas.”
- Inicio: “Menú con Encriptar, Desencriptar y Salir. Incluye Modo Educativo.”
- Reglas: “1–10 caracteres, solo a–z A–Z 0–9, sin espacios.”
- Encriptar: “Escriba texto, elija método A o B, semilla temporal o manual, clic Encriptar; use Copiar.”
- Desencriptar: “Pegue A…/B…, elija método correcto, clic Desencriptar.”
- Problemas: “Verifique longitud/alfabeto; el cifrado debe iniciar por A o B; cierre el .exe para recompilar.”
- Créditos: “CipherMorph — Encriptador Metamórfico Visual. Autor: (tu nombre). Contacto: (tu email).”

**Checklist De Validación**
- Se abre sin errores en Windows limpio.
- Encripta y desencripta 1–10 caracteres alfanuméricos sin espacios.
- Dos métodos distintos y reversibles; semilla temporal opcional.
- Menú funcional y modo educativo operativo.
- Documentación técnica en `docs/tecnica.md` y tríptico en `docs/triptico.html`.

**Aviso**
- CipherMorph es un entorno educativo/demostrativo; no sustituye criptografía de propósito general en producción.

