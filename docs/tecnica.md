# CipherMorph — Documentación Técnica

Autor: (complete aquí)
Fecha: (complete aquí)

## Concepto

CipherMorph es un encriptador metamórfico visual con dos métodos criptográficos propios y reversibles, diseñados para cadenas cortas (1–10) que contengan únicamente letras minúsculas, mayúsculas y dígitos. Incorpora un modo educativo que expone cada paso del proceso para fines pedagógicos.

## Reglas de entrada

- Longitud: 1 a 10 caracteres
- Alfabeto permitido (base62): `a–z`, `A–Z`, `0–9`
- Sin espacios ni símbolos

## Semilla

- Semilla temporal (predeterminada): basada en milisegundos, cambia en cada ejecución
- Semilla manual: entera (opcional). Si no se indica ni se usa la temporal, se usa `0`.
- La semilla queda codificada en la cabecera del texto cifrado, permitiendo la recuperación en el proceso de desencriptación sin pedirla al usuario.

---

## Método A — Híbrido Caótico‑Visual

Capas:

1) Generador caótico (logistic map)

- `x_{n+1} = r · x_n · (1 − x_n)` con `r ∈ (3.86, 4.0)` derivado de la semilla.
- A partir de `x` se forma un flujo pseudoaleatorio `k_i ∈ [0, 61]`.

2) Rotación posicional

- Convertir cada símbolo a índice `p` en base62.
- Para la posición `i`: `f(i) = i^2 + 3i + 7 (mod 62)`.
- Símbolo rotado: `r = (p + f(i) + k_i) mod 62`.

3) Morfograma visual (ofuscación alfanumérica)

- Cada `r` se mapea de forma biyectiva a un par `(m1, m2)` usando dos transformaciones lineales diferentes:
  - `m1 = (11·r + 7) mod 62`
  - `m2 = (17·r + 13) mod 62`
- En el cifrado se emiten las letras base62 de `m1` y `m2` para cada carácter de entrada. Este patrón genera bloques visuales regulares, 100% reversibles.

Cabecera del cifrado A

- Prefijo `"A"` + `seed` codificada en base62 (8 chars) + longitud del claro (1 char base62).

Reversibilidad

- El receptor lee cabecera → reconstruye semilla → recalcula `k_i` y `f(i)` → invierte el morfograma para obtener `r` → deriva `p = (r − f(i) − k_i) mod 62`.

Complejidad y originalidad

- La mezcla de un mapa caótico, una rotación posicional cuadrática y un morfograma alfanumérico produce una estructura inédita pensada para docencia y demostración de conceptos.

---

## Método B — Afin‑Helicoidal

1) Transformación afín por posición

- Parámetros derivados de la semilla: `a` (coprimo con 62) y `b0`.
- Para la posición `i`: `b_i = (b0 + i(i+1)/2) mod 62`.
- `y = (a·x + b_i) mod 62`, donde `x` es el índice base62 del carácter.

2) Empaquetado helicoidal en triples

- Se toman de a pares `(y1, y2)` y se empaquetan en un valor `z = (y1·62 + y2 + offset) mod 62^2`, donde `offset = seed mod 62^2`.
- `z` se codifica como 3 caracteres base62, generando un relieve “helicoidal” y compacto.

Cabecera del cifrado B

- Prefijo `"B"` + `seed` base62 (6 chars) + longitud del claro (1 char base62) + `a` (2 chars base62).

Reversibilidad

- Se leen bloques de 3 → se resta el `offset` → se recuperan `y1, y2` → con `a^{-1} mod 62` y `b_i` se obtiene `x` y luego la letra.

---

## Flujo general (ambos métodos)

- Validación → Normalización de semilla → Cifrado/Descifrado carácter a carácter → Cabecera/Parsers → Visualización opcional.

## Diagramas de flujo (textuales)

Encriptar (A)

1. Leer texto y semilla
2. Para i=0..n−1: p=idx(text[i])
3. k_i ← PRNG_caótico(seed)
4. r = (p + f(i) + k_i) mod 62
5. (m1,m2) ← morfograma(r)
6. Emitir m1,m2
7. Anteponer cabecera A+seed+len

Desencriptar (A)

1. Parsear cabecera → seed,len
2. Para i=0..len−1: (m1,m2) ← leer
3. r ← inv_morfograma(m1,m2)
4. k_i ← PRNG_caótico(seed)
5. p = (r − f(i) − k_i) mod 62
6. Emitir símbolo base62(p)

---

## Validación y manejo de errores

- Longitud fuera de rango: error claro
- Caracter inválido: error claro
- Cabecera desconocida o payload inconsistente: error

## Limitaciones y trabajo futuro

- Orientado a cadenas de hasta 10 símbolos
- No pretende reemplazar criptografía formal; es un entorno educativo y de demostración
- Futuro: soporte de archivos, más métodos, firmas/verificación

## Ejemplos

- Plano: `Hola123` → Método A con semilla temporal → Cifrado: `Axxxxxxxxn...` (varía por semilla)
- El descifrado reproduce exactamente el original, carácter por carácter

