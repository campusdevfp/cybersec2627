# Unidad 6 · Normativa y protección de datos

> **Módulo:** CMO-314 · Ciberseguridad · **RA6** · **Duración:** 8 h · **Peso:** 10 % · **Herramienta:** Python 3 (tipado) + `hashlib` / `re` · Docker Compose (labs)

La técnica ya la dominas: hash (UT1) y expresiones regulares (UT2). Esta última unidad las reutiliza para un problema distinto: **la seguridad técnica no basta si no cumple la ley**. El RGPD, la LSSI-CE y normativas como el ENS o NIS2 marcan qué puedes hacer con datos personales y cómo debes protegerlos. Vas a construir una herramienta que evalúa si un tratamiento de datos cumple, y que **anonimiza** información sensible — la misma técnica que usan las empresas para trabajar con datos reales sin exponer identidades.

!!! reto "El reto de la unidad"
    **Comprueba si un tratamiento de datos cumple el RGPD, y anonimiza lo que no debería ser identificable.** Todo lo de abajo es tu entrenamiento.

```mermaid
flowchart TB
    A["RGPD: principios<br/>y bases de licitud"] --> B["LSSI-CE, ENS, NIS2"]
    A --> C["Seudonimización<br/>con hashlib"]
    C --> D["Anonimización<br/>con re"]
    B --> P["RETO<br/>Verificador de cumplimiento"]
    D --> P
    style P fill:#d1fae5,color:#065f46,stroke:#10b981,stroke-width:3px
    style A fill:#dbeafe,color:#1e3a8a,stroke:#3b82f6,stroke-width:2px
```

**Qué sabrás hacer al terminar:** explicar los principios del RGPD y sus bases de licitud · diferenciar seudonimización de anonimización · seudonimizar un identificador con `hashlib` de forma estable e irreversible · anonimizar texto libre con `re` (DNI, emails) · situar la LSSI-CE, el ENS y NIS2 · construir un verificador de cumplimiento y anonimizador, tipado y probado.

**Cómo se trabaja (aula invertida):** lees la sección y ejecutas los ejemplos antes de clase → en clase resuelves las actividades y avanzas el reto en parejas.

---

## 1. RGPD: principios y bases de licitud

El **RGPD** (Reglamento General de Protección de Datos) regula cómo se tratan datos personales en la UE. Se apoya en principios y en la exigencia de que **todo** tratamiento tenga una base legal.

| Principio | Qué exige |
|---|---|
| **Licitud, lealtad y transparencia** | Tratar datos con base legal, informando claramente |
| **Limitación de la finalidad** | Solo para el fin declarado, no para cualquier otro |
| **Minimización de datos** | Recoger solo lo estrictamente necesario |
| **Exactitud** | Mantener los datos correctos y actualizados |
| **Limitación del plazo** | No conservar más tiempo del necesario |
| **Integridad y confidencialidad** | Protegerlos técnicamente (aquí entra todo lo que ya sabes) |

**Seis bases de licitud** — un tratamiento necesita **al menos una**:

```python title="base_licitud.py"
BASES_VALIDAS = {
    "consentimiento", "contrato", "obligacion_legal",
    "interes_vital", "interes_publico", "interes_legitimo",
}

def base_valida(base: str) -> bool:
    return base.strip().lower() in BASES_VALIDAS

print(base_valida("Consentimiento"))
print(base_valida("porque_nos_apetece"))
```

```text title="Salida"
True
False
```

!!! reto "Reto rápido 1"
    Una tienda online guarda el email para enviarte la factura de tu compra (necesario para el contrato) **y también** para mandarte publicidad sin que lo hayas pedido. ¿Necesita la misma base de licitud para ambos usos? ¿Cuál falta para el segundo?

---

## 2. Seudonimización con `hashlib`

**Seudonimizar** sustituye un identificador (DNI, email) por otro valor que no permite identificar a la persona **sin información adicional** — pero sigue siendo la misma técnica de hash que aprendiste en la UT1.

```python title="seudonimo.py"
import hashlib

def seudonimo(dni: str, sal: str = "cmo314") -> str:
    """Determinista: el mismo DNI siempre da el mismo seudónimo (permite análisis
    estadístico sin exponer la identidad). Irreversible: no se puede volver al DNI."""
    return hashlib.sha256((sal + dni.upper()).encode()).hexdigest()[:12]

a = seudonimo("12345678Z")
b = seudonimo("12345678Z")
print(a)
print(a == b)     # mismo DNI -> mismo seudónimo, siempre
```

```text title="Salida"
1026effd234a
True
```

!!! analogia "Analogía"
    Es exactamente el mismo principio que el hash de un fichero en la UT1: **determinista** (mismo DNI, mismo resultado) y **unidireccional** (no puedes recuperar el DNI desde el seudónimo). La diferencia es el propósito: allí verificabas integridad, aquí ocultas identidad conservando la posibilidad de agrupar registros del mismo individuo.

### 2.1 Seudonimización ≠ anonimización

| | **Seudonimización** | **Anonimización** |
|---|---|---|
| ¿Reversible? | No directamente, pero **con la sal/clave** podrías re-identificar en teoría | No, de ningún modo |
| ¿Sigue siendo dato personal (RGPD)? | **Sí** — sigue protegido por el reglamento | No, queda fuera del RGPD |
| Para qué sirve | Análisis que necesita agrupar por persona sin ver quién es | Publicar o compartir datos sin ningún riesgo de identificación |

!!! warning "Atención"
    Si reutilizas la **misma sal** para seudonimizar el mismo DNI en dos sistemas distintos, alguien que cruce ambos podría re-identificar a la persona por coincidencia de seudónimos. La sal debe protegerse como un secreto, igual que en la UT1.

---

## 3. Anonimización de texto libre con `re`

A diferencia de un campo estructurado (un DNI en su propia columna), un texto libre —un ticket de soporte, un email— puede contener datos personales **mezclados** con el resto. Aquí reutilizas `re` de la UT2.

```python title="enmascarar_email.py"
def enmascarar_email(email: str) -> str:
    usuario, _, dominio = email.partition("@")
    if len(usuario) <= 2:
        return usuario[0] + "*@" + dominio
    return usuario[0] + "*" * (len(usuario) - 2) + usuario[-1] + "@" + dominio

print(enmascarar_email("ana.perez@iesx.es"))
```

```text title="Salida"
a*******z@iesx.es
```

### 3.1 Anonimizar un texto completo

```python title="anonimizar_texto.py"
import re

PATRON_DNI = re.compile(r"\b\d{8}[A-Za-z]\b")
PATRON_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")

def anonimizar_texto(texto: str) -> str:
    texto = PATRON_DNI.sub("[DNI]", texto)
    texto = PATRON_EMAIL.sub("[EMAIL]", texto)
    return texto

ticket = "El usuario con DNI 12345678Z (contacto: ana.perez@iesx.es) reporta un fallo de login."
print(anonimizar_texto(ticket))
```

```text title="Salida"
El usuario con DNI [DNI] (contacto: [EMAIL]) reporta un fallo de login.
```

!!! reto "Reto rápido 2"
    Un ticket de soporte también podría contener un **teléfono** (`\b\d{9}\b` en España, simplificando). Añade un tercer patrón a `anonimizar_texto` para sustituirlo por `[TEL]`.

---

## 4. Plazos de conservación y validación

El principio de "limitación del plazo" exige que los datos no se guarden indefinidamente. En código, esto es **validar** un número, exactamente como en la UT4.

```python title="plazo_conservacion.py"
def plazo_ok(meses: int) -> bool:
    """Un plazo de conservación razonable: entre 1 y 60 meses (5 años)."""
    if meses < 0:
        raise ValueError(f"el plazo no puede ser negativo: {meses}")
    return 1 <= meses <= 60

print(plazo_ok(12))     # un año, razonable
print(plazo_ok(120))    # 10 años, fuera del rango típico sin justificación
try:
    plazo_ok(-5)
except ValueError as e:
    print("Rechazado:", e)
```

```text title="Salida"
True
False
Rechazado: el plazo no puede ser negativo: -5
```

---

## 5. LSSI-CE, ENS y NIS2: el resto del mapa normativo

| Normativa | Ámbito |
|---|---|
| **RGPD** | Protección de datos personales (toda la UE) |
| **LSSI-CE** | Comercio electrónico y comunicaciones comerciales por vía electrónica en España |
| **ENS** (Esquema Nacional de Seguridad) | Seguridad de sistemas del sector público español |
| **ISO/IEC 27000** | Familia de normas internacionales de gestión de la seguridad de la información |
| **NIS2** | Ciberseguridad de infraestructuras y servicios esenciales/importantes en la UE |

```mermaid
flowchart LR
    RGPD["RGPD<br/>datos personales"] --- LSSI["LSSI-CE<br/>comercio electrónico"]
    ENS["ENS<br/>sector público ES"] --- ISO["ISO 27000<br/>gestión SI"]
    NIS2["NIS2<br/>infraestructuras críticas"]
```

!!! reto "Reto rápido 3"
    Una empresa española envía comunicaciones comerciales por email sin que el destinatario lo haya solicitado. ¿Qué normativa española, además del RGPD, entra en juego?

---

## 6. Errores frecuentes (ten esto a mano)

| Error | Causa | Solución |
|---|---|---|
| Confundir seudonimización con anonimización | Pensar que el hash ya es "anónimo" y deja de ser dato personal | La seudonimización **sigue** bajo el RGPD; solo la anonimización real queda fuera |
| Reutilizar la misma sal entre sistemas | Facilita la re-identificación cruzada | Sal distinta y secreta por sistema/propósito |
| Regex de DNI que captura de más | Patrón demasiado laxo (`\d+` sin límites) | Ancla la longitud exacta y usa `\b` (límites de palabra) |
| Guardar datos "por si acaso" sin plazo | Viola el principio de limitación del plazo | Define y valida un plazo de conservación |
| Tratar datos sin base de licitud clara | Se asume que "si el usuario está registrado, vale para todo" | Cada finalidad distinta necesita su propia base |

---

## 7. Actividades: de lo más sencillo a preguntas tipo examen

> Librerías reales: `hashlib`, `re`, `csv`, `json`.

**1 · 🟢 ¿Base de licitud válida?** — `base_valida(base: str) -> bool`.
<details class="sol"><summary>Solución</summary>

```python
BASES = {"consentimiento", "contrato", "obligacion_legal", "interes_vital", "interes_publico", "interes_legitimo"}
def base_valida(base: str) -> bool:
    return base.strip().lower() in BASES
```
</details>

**2 · 🟢 Seudonimizar un DNI** — `seudonimo(dni: str, sal: str = "cmo314") -> str`.
<details class="sol"><summary>Solución</summary>

```python
import hashlib
def seudonimo(dni: str, sal: str = "cmo314") -> str:
    return hashlib.sha256((sal + dni.upper()).encode()).hexdigest()[:12]
```
</details>

**3 · 🟢 Enmascarar un email** — `enmascarar_email(email: str) -> str`.
<details class="sol"><summary>Solución</summary>

```python
def enmascarar_email(email: str) -> str:
    u, _, d = email.partition("@")
    if len(u) <= 2:
        return u[0] + "*@" + d
    return u[0] + "*"*(len(u)-2) + u[-1] + "@" + d
```
</details>

**4 · 🟢 ¿Plazo razonable?** — `plazo_ok(meses: int) -> bool`, lanza `ValueError` si es negativo.
<details class="sol"><summary>Solución</summary>

```python
def plazo_ok(meses: int) -> bool:
    if meses < 0:
        raise ValueError("plazo negativo")
    return 1 <= meses <= 60
```
</details>

**5 · 🟡 Detectar un DNI en texto** — `contiene_dni(texto: str) -> bool` con `re`.
<details class="sol"><summary>Solución</summary>

```python
import re
def contiene_dni(texto: str) -> bool:
    return bool(re.search(r"\b\d{8}[A-Za-z]\b", texto))
```
</details>

**6 · 🟡 Anonimizar DNIs de un texto** — `anonimizar_dni(texto: str) -> str`.
<details class="sol"><summary>Solución</summary>

```python
import re
def anonimizar_dni(texto: str) -> str:
    return re.sub(r"\b\d{8}[A-Za-z]\b", "[DNI]", texto)
```
</details>

**7 · 🟡 Anonimizar emails de un texto** — `anonimizar_email(texto: str) -> str`.
<details class="sol"><summary>Solución</summary>

```python
import re
def anonimizar_email(texto: str) -> str:
    return re.sub(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", "[EMAIL]", texto)
```
</details>

**8 · 🟡 Anonimización completa** — `anonimizar_texto(texto: str) -> str`, DNI y email a la vez.
<details class="sol"><summary>Solución</summary>

```python
import re
def anonimizar_texto(texto: str) -> str:
    texto = re.sub(r"\b\d{8}[A-Za-z]\b", "[DNI]", texto)
    texto = re.sub(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", "[EMAIL]", texto)
    return texto
```
</details>

**9 · 🟠 Evaluar un tratamiento** — `evaluar_tratamiento(t: dict) -> list[str]`: lista de incumplimientos (base inválida, plazo fuera de rango, sin finalidad declarada).
<details class="sol"><summary>Solución</summary>

```python
def evaluar_tratamiento(t: dict) -> list[str]:
    fallos = []
    if not base_valida(t.get("base", "")):
        fallos.append("base de licitud no válida")
    if not t.get("finalidad", "").strip():
        fallos.append("sin finalidad declarada")
    plazo = t.get("plazo_meses", -1)
    if plazo < 0 or plazo > 60:
        fallos.append("plazo de conservación fuera de rango")
    return fallos
```
</details>

**10 · 🟠 ¿Cumple?** — `cumple(t: dict) -> bool` (usa el ejercicio 9).
<details class="sol"><summary>Solución</summary>

```python
def cumple(t: dict) -> bool:
    return not evaluar_tratamiento(t)
```
</details>

**11 · 🟠 Seudonimizar un lote** — `seudonimizar_lote(dnis: list[str], sal: str) -> dict[str,str]`: DNI original → seudónimo.
<details class="sol"><summary>Solución</summary>

```python
def seudonimizar_lote(dnis: list[str], sal: str) -> dict[str, str]:
    return {dni: seudonimo(dni, sal) for dni in dnis}
```
</details>

**12 · 🔴 Detectar re-identificación por sal repetida** — `sal_reutilizada(mapa1: dict[str,str], mapa2: dict[str,str]) -> list[str]`: seudónimos que coinciden entre dos sistemas (indicio de sal compartida).
<details class="sol"><summary>Solución</summary>

```python
def sal_reutilizada(mapa1: dict[str, str], mapa2: dict[str, str]) -> list[str]:
    return sorted(set(mapa1.values()) & set(mapa2.values()))
```
</details>

**13 · 🔴 Anonimizar un CSV completo** — `anonimizar_csv(texto_csv: str, columnas: list[str]) -> str`: sustituye el valor de esas columnas por `seudonimo(valor)`, conservando el resto (usa `csv.DictReader`/`DictWriter`).
<details class="sol"><summary>Solución</summary>

```python
import csv, io
def anonimizar_csv(texto_csv: str, columnas: list[str]) -> str:
    lector = csv.DictReader(io.StringIO(texto_csv))
    filas = []
    for fila in lector:
        for col in columnas:
            if col in fila:
                fila[col] = seudonimo(fila[col])
        filas.append(fila)
    salida = io.StringIO()
    escritor = csv.DictWriter(salida, fieldnames=lector.fieldnames or [])
    escritor.writeheader()
    escritor.writerows(filas)
    return salida.getvalue()
```
</details>

**14 · 🔴 Auditoría de un lote de tratamientos** — `auditar_tratamientos(tratamientos: list[dict]) -> dict[str, list[str]]`: nombre del tratamiento → sus incumplimientos.
<details class="sol"><summary>Solución</summary>

```python
def auditar_tratamientos(tratamientos: list[dict]) -> dict[str, list[str]]:
    return {t["nombre"]: evaluar_tratamiento(t) for t in tratamientos}
```
</details>

**15 · 🔴 Informe final** — `informe_cumplimiento(tratamientos: list[dict]) -> list[str]`: una línea por tratamiento, `"OK"` o los fallos, ordenado con los incumplidos primero.
<details class="sol"><summary>Solución</summary>

```python
def informe_cumplimiento(tratamientos: list[dict]) -> list[str]:
    aud = auditar_tratamientos(tratamientos)
    lineas = [f"{n}: {'OK' if not f else ', '.join(f)}" for n, f in aud.items()]
    return sorted(lineas, key=lambda l: ": OK" in l)
```
</details>

---

## 8. Reto resuelto, paso a paso — Verificador de cumplimiento y anonimizador

Un cliente te pasa su inventario de tratamientos de datos y un lote de tickets de soporte con datos personales sin anonimizar. Te piden dos cosas: un informe de cumplimiento, y los tickets anonimizados listos para compartir con un equipo externo.

```mermaid
flowchart LR
    T["tratamientos.json"] --> Ev["evaluar cada uno"]
    Ev --> Inf["informe de<br/>cumplimiento"]
    Tk["tickets.txt"] --> An["anonimizar"]
    An --> Sal["tickets_anon.txt"]
```

**Paso 1 — Bases de licitud y validación de un tratamiento.**

```python title="cumplimiento.py"
BASES_VALIDAS = {
    "consentimiento", "contrato", "obligacion_legal",
    "interes_vital", "interes_publico", "interes_legitimo",
}

def base_valida(base: str) -> bool:
    return base.strip().lower() in BASES_VALIDAS

def evaluar_tratamiento(t: dict) -> list[str]:
    fallos = []
    if not base_valida(t.get("base", "")):
        fallos.append("base de licitud no válida")
    if not t.get("finalidad", "").strip():
        fallos.append("sin finalidad declarada")
    plazo = t.get("plazo_meses", -1)
    if plazo < 0 or plazo > 60:
        fallos.append("plazo de conservación fuera de rango")
    return fallos
```

**Paso 2 — Informe de cumplimiento para todo el inventario.**

```python title="cumplimiento.py (continúa)"
def informe_cumplimiento(tratamientos: list[dict]) -> list[str]:
    lineas = []
    for t in tratamientos:
        fallos = evaluar_tratamiento(t)
        estado = "OK" if not fallos else "; ".join(fallos)
        lineas.append(f"{t['nombre']}: {estado}")
    return sorted(lineas, key=lambda l: ": OK" in l)
```

**Paso 3 — Seudonimización y anonimización de texto.**

```python title="cumplimiento.py (continúa)"
import hashlib, re

def seudonimo(dni: str, sal: str = "cmo314") -> str:
    return hashlib.sha256((sal + dni.upper()).encode()).hexdigest()[:12]

PATRON_DNI = re.compile(r"\b\d{8}[A-Za-z]\b")
PATRON_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")

def anonimizar_texto(texto: str) -> str:
    texto = PATRON_DNI.sub("[DNI]", texto)
    texto = PATRON_EMAIL.sub("[EMAIL]", texto)
    return texto
```

**Paso 4 — Anonimizar un fichero de tickets, línea a línea.**

```python title="cumplimiento.py (continúa)"
def anonimizar_fichero(texto: str) -> str:
    return "\n".join(anonimizar_texto(linea) for linea in texto.splitlines())
```

**Paso 5 — CLI con `argparse`.**

```python title="cumplimiento.py (continúa)"
import argparse, json
from pathlib import Path

def main() -> None:
    ap = argparse.ArgumentParser(prog="cumplimiento", description="Verificador RGPD y anonimizador")
    sub = ap.add_subparsers(dest="accion", required=True)

    p1 = sub.add_parser("auditar", help="evalúa un inventario de tratamientos")
    p1.add_argument("tratamientos", type=Path)

    p2 = sub.add_parser("anonimizar", help="anonimiza un fichero de texto")
    p2.add_argument("entrada", type=Path)
    p2.add_argument("salida", type=Path)

    args = ap.parse_args()
    if args.accion == "auditar":
        tratamientos = json.loads(args.tratamientos.read_text(encoding="utf-8"))
        for linea in informe_cumplimiento(tratamientos):
            print(linea)
    else:
        anonimizado = anonimizar_fichero(args.entrada.read_text(encoding="utf-8"))
        args.salida.write_text(anonimizado, encoding="utf-8")
        print(f"Anonimizado en {args.salida}")

if __name__ == "__main__":
    main()
```

**Paso 6 — Pruébalo con Docker, sin `sudo`.**

```yaml title="docker-compose.yml"
services:
  demo:
    image: python:3.12-alpine
    volumes: ["./cumplimiento.py:/cumplimiento.py"]
    working_dir: /app
    command: >
      sh -c "mkdir -p /app; cd /app;
      echo '[{\"nombre\":\"Newsletter\",\"base\":\"consentimiento\",\"finalidad\":\"marketing\",\"plazo_meses\":24},{\"nombre\":\"Logs acceso\",\"base\":\"porque_si\",\"finalidad\":\"\",\"plazo_meses\":-1}]' > tratamientos.json;
      echo 'Usuario 12345678Z (ana.perez@iesx.es) reporta un fallo' > tickets.txt;
      echo '--- auditoria ---'; python /cumplimiento.py auditar tratamientos.json;
      echo '--- anonimizar ---'; python /cumplimiento.py anonimizar tickets.txt tickets_anon.txt;
      cat tickets_anon.txt"
```

```bash title="Ejecutar"
docker compose run --rm demo
```

```text title="Salida esperada"
--- auditoria ---
Logs acceso: base de licitud no válida; sin finalidad declarada; plazo de conservación fuera de rango
Newsletter: OK
--- anonimizar ---
Anonimizado en tickets_anon.txt
Usuario [DNI] ([EMAIL]) reporta un fallo
```

<details class="sol"><summary>📄 cumplimiento.py completo</summary>

```python
import argparse, hashlib, json, re
from pathlib import Path

BASES_VALIDAS = {
    "consentimiento", "contrato", "obligacion_legal",
    "interes_vital", "interes_publico", "interes_legitimo",
}

def base_valida(base: str) -> bool:
    return base.strip().lower() in BASES_VALIDAS

def evaluar_tratamiento(t: dict) -> list[str]:
    fallos = []
    if not base_valida(t.get("base", "")):
        fallos.append("base de licitud no válida")
    if not t.get("finalidad", "").strip():
        fallos.append("sin finalidad declarada")
    plazo = t.get("plazo_meses", -1)
    if plazo < 0 or plazo > 60:
        fallos.append("plazo de conservación fuera de rango")
    return fallos

def informe_cumplimiento(tratamientos: list[dict]) -> list[str]:
    lineas = []
    for t in tratamientos:
        fallos = evaluar_tratamiento(t)
        lineas.append(f"{t['nombre']}: {'OK' if not fallos else '; '.join(fallos)}")
    return sorted(lineas, key=lambda l: ": OK" in l)

def seudonimo(dni: str, sal: str = "cmo314") -> str:
    return hashlib.sha256((sal + dni.upper()).encode()).hexdigest()[:12]

PATRON_DNI = re.compile(r"\b\d{8}[A-Za-z]\b")
PATRON_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")

def anonimizar_texto(texto: str) -> str:
    texto = PATRON_DNI.sub("[DNI]", texto)
    texto = PATRON_EMAIL.sub("[EMAIL]", texto)
    return texto

def anonimizar_fichero(texto: str) -> str:
    return "\n".join(anonimizar_texto(linea) for linea in texto.splitlines())

def main() -> None:
    ap = argparse.ArgumentParser(prog="cumplimiento", description="Verificador RGPD y anonimizador")
    sub = ap.add_subparsers(dest="accion", required=True)
    p1 = sub.add_parser("auditar")
    p1.add_argument("tratamientos", type=Path)
    p2 = sub.add_parser("anonimizar")
    p2.add_argument("entrada", type=Path)
    p2.add_argument("salida", type=Path)
    args = ap.parse_args()
    if args.accion == "auditar":
        tratamientos = json.loads(args.tratamientos.read_text(encoding="utf-8"))
        for linea in informe_cumplimiento(tratamientos):
            print(linea)
    else:
        anonimizado = anonimizar_fichero(args.entrada.read_text(encoding="utf-8"))
        args.salida.write_text(anonimizado, encoding="utf-8")
        print(f"Anonimizado en {args.salida}")

if __name__ == "__main__":
    main()
```
</details>

---

## 9. Reto para ti (propuesto, sin solución)

### 📋 Registro de actividades de tratamiento (RAT) exportable

El RGPD exige que muchas organizaciones mantengan un **Registro de Actividades de Tratamiento** (RAT). Vas a construir la herramienta que lo genera y lo mantiene al día.

```mermaid
flowchart LR
    N["nuevo tratamiento<br/>(CLI)"] --> R["añadir al<br/>registro (JSON)"]
    R --> V["validar con<br/>evaluar_tratamiento"]
    V -->|falla| Re["rechazar,<br/>no se añade"]
    V -->|ok| G["guardar"]
    G --> Ex["exportar informe<br/>(CSV o texto)"]
```

**Objetivo.** Una CLI que permita **añadir** tratamientos a un registro persistente (un fichero JSON que actúa de base de datos), **rechazando** los que no cumplan (reutilizando `evaluar_tratamiento`), y **exportar** el registro completo a CSV para auditoría externa.

**Requisitos**

- `python rat.py anadir --nombre "..." --base consentimiento --finalidad "..." --plazo 12 registro.json`
- `python rat.py exportar registro.json informe.csv`
- Si el tratamiento no cumple, `anadir` debe **rechazarlo** (no se guarda) y mostrar por qué, con un código de salida distinto de 0 (`sys.exit(1)`).
- El registro es una lista JSON que se lee, se modifica y se vuelve a guardar (como el manifiesto de la UT1, pero para tratamientos).
- Código tipado, `mypy` limpio.
- Demuéstralo con Docker.

**Criterios de aceptación**

1. Añadir un tratamiento válido lo persiste en el JSON y una segunda ejecución de `exportar` lo incluye.
2. Añadir un tratamiento inválido **no** modifica el fichero de registro.
3. `exportar` genera un CSV válido (compruébalo con `csv.DictReader` sobre tu propia salida).

**Pistas** (no solución): reutiliza `evaluar_tratamiento` tal cual · para el registro persistente, el patrón es idéntico al manifiesto de la UT1: cargar JSON (o lista vacía si no existe el fichero), modificar en memoria, volver a guardar · `csv.DictWriter` para exportar.

**Si te sobra tiempo:** añade `rat.py listar registro.json` que muestre solo los tratamientos que **no** cumplen · añade una fecha de alta a cada tratamiento (`datetime.now().isoformat()`) para poder auditar antigüedad.

> Esto es justo el tipo de reto que resolverás en el **test práctico**.

---

## 🧪 Laboratorios en Docker (RA6)

La normativa también se **practica**. Los dos laboratorios usan **datos 100 % inventados** (personas ficticias, correos `@example.com`) y ninguna red: aprendes sobre un fichero lo que harías sobre una base de datos real. Son **dos laboratorios de 1,5 h** (3 h de las 8 h de la unidad), en orden: **descubrir → proteger**.

| Lab | Qué haces | Duración | Red |
|---|---|---|---|
| **1 · Descubrir datos personales** | Localizas DNI, correos, teléfonos e IBAN en ficheros y los cuentas | ~1,5 h | `172.20.21.0/24` |
| **2 · Seudonimizar, anonimizar y conservar** | Proteges esos datos, compruebas que no quedan y aplicas un plazo de conservación | ~1,5 h | `172.20.22.0/24` |

!!! warning "Datos sintéticos"
    Todos los datos los genera `generar_datos.py` con una semilla fija. **Nunca** practiques con datos personales reales de clientes, alumnos o compañeros: es un tratamiento sujeto al RGPD.

---

### 🧪 Lab 1 · Descubrir dónde hay datos personales

**Objetivo:** responder a la pregunta que abre cualquier proyecto de cumplimiento: **¿dónde tenemos datos personales?** (sin saberlo no puedes proteger, limitar ni borrar).

**Paso 1 · Levanta y genera los datos**

```bash title="Terminal (dentro de labs/lab1/)"
docker compose up -d
docker compose exec auditor bash
```

```bash title="Dentro del contenedor"
python scripts/generar_datos.py
ls datos/
```

**Paso 2 · Busca datos personales**

```bash
python scripts/buscar_pii.py datos
```

Verás cuántos DNI, correos, teléfonos e IBAN hay en cada fichero. El programa termina con código `1` si encuentra algo, para poder usarlo en una tarea automática.

**Paso 3 · Analiza con criterio.** Para `clientes.csv` responde (sección 1 del tema):

- ¿Cuál es la **base de licitud** de cada dato? ¿Hace falta el IBAN para enviar un boletín?
- ¿Qué campos incumplen la **minimización**?
- ¿Por qué `notas_soporte.txt` es un riesgo mayor que la tabla ordenada?

!!! reto "Reto"
    Añade un patrón nuevo a `PATRONES` (por ejemplo, matrícula de coche o tarjeta de crédito con el algoritmo de Luhn) y comprueba que no da falsos positivos con los datos del lab.

**Entregable:** `inventario-datos.md` con *fichero · tipo de dato · cantidad · base de licitud · riesgo*.

```bash
docker compose down -v
```

---

### 🧪 Lab 2 · Seudonimizar, anonimizar y conservar

**Objetivo:** aplicar tres medidas a los datos del lab 1 y **demostrar** con el buscador que han funcionado.

**Paso 1 · Levanta y prepara**

```bash title="Terminal (dentro de labs/lab2/)"
docker compose up -d
docker compose exec tratamiento bash
```

```bash title="Dentro del contenedor"
python scripts/generar_datos.py
```

**Paso 2 · Protege**

```bash
python scripts/anonimizar.py datos salida
```

El script hace tres cosas distintas:

| Medida | Qué hace | Se puede revertir |
|---|---|---|
| **Seudonimización** | DNI → HMAC-SHA256 con una **sal secreta** (`SAL_SEUDONIMOS`) | Solo quien tenga la sal |
| **Enmascarado** | `maria@x.com` → `m***@x.com` | No |
| **Minimización y redacción** | Se descartan nombre, teléfono e IBAN; en el texto libre se sustituyen por `[DNI]`, `[EMAIL]`… | No |

**Paso 3 · Demuéstralo**

```bash
python scripts/buscar_pii.py salida     # debe decir: sin datos personales
```

**Paso 4 · Pregúntate qué NO ha hecho.** Abre `datos/notas_soporte.txt` y compáralo con `salida/notas_soporte_redactado.txt`: ¿el nombre «Mateo Ruiz» sigue ahí? Una expresión regular no reconoce nombres propios, así que **el texto libre sigue siendo un riesgo**. ¿Qué harías para cubrirlo?

**Paso 5 · Seudonimizar ≠ anonimizar.** Si el atacante conoce un DNI y la sal, ¿puede localizar a la persona? ¿Y si solo tiene el seudónimo? Conecta la respuesta con la sección 2.1.

**Paso 6 · Plazo de conservación**

```bash
python scripts/conservacion.py salida/clientes_seudonimizado.csv 1825
```

Muestra cuántos registros superan **5 años** y escribe `clientes_vigentes.csv` con los que se conservan. ¿Qué diferencia hay entre *borrar* y *bloquear* cuando hay obligaciones legales de conservación?

!!! reto "Reto"
    Cambia `conservacion.py` para que acepte un **plazo distinto por tipo de dato** (por ejemplo, 5 años para facturas y 1 año para currículums) leyéndolo de un fichero JSON y validando la política con excepciones propias, como en la UT4.

**Entregable:** salida del buscador antes y después, y 5 líneas explicando qué riesgo queda.

```bash
docker compose down -v
```

---

### Actividades de los laboratorios

1. 🟢 **Lab 1.** ¿Qué principio del RGPD se incumple si guardas el IBAN de alguien que solo se suscribió a un boletín?
2. 🟡 **Lab 2.** Explica por qué usar `sha256(dni)` **sin sal** es peor que `HMAC` con sal secreta, aunque ambos sean hashes.
3. 🟡 **Lab 2.** El buscador dice «sin datos personales» en `salida/`. ¿Es lo mismo que decir que los datos están **anonimizados**? Razona.
4. 🔴 **Integrador.** Redacta, para este tratamiento, una fila del **registro de actividades de tratamiento**: finalidad, base de licitud, categorías de datos, plazo y medidas de seguridad.

---

## Autoevaluación rápida (conceptos)

<details><summary>1. ¿Qué exige el principio de minimización de datos?</summary>Recoger solo los datos estrictamente necesarios para la finalidad declarada.</details>
<details><summary>2. ¿Cuántas bases de licitud reconoce el RGPD?</summary>Seis: consentimiento, contrato, obligación legal, interés vital, interés público, interés legítimo.</details>
<details><summary>3. ¿Sigue bajo el RGPD un dato seudonimizado?</summary>Sí; solo la anonimización real queda fuera de su ámbito.</details>
<details><summary>4. ¿Qué regula la LSSI-CE?</summary>El comercio electrónico y las comunicaciones comerciales por vía electrónica en España.</details>
<details><summary>5. ¿Por qué la sal de la seudonimización debe protegerse?</summary>Porque reutilizarla o filtrarla facilita la re-identificación por cruce de datos.</details>

## Glosario

| Término | Definición |
|---|---|
| **RGPD** | Reglamento General de Protección de Datos (UE). |
| **Base de licitud** | Fundamento legal que exige el RGPD para tratar datos personales. |
| **Seudonimización** | Sustituir un identificador por otro; sigue bajo el RGPD. |
| **Anonimización** | Eliminar toda posibilidad de identificación; queda fuera del RGPD. |
| **LSSI-CE** | Ley española de comercio electrónico y comunicaciones comerciales. |
| **ENS** | Esquema Nacional de Seguridad (sector público español). |
| **NIS2** | Directiva UE de ciberseguridad para infraestructuras esenciales. |

## Cómo se evalúa esta unidad (RA6)

El instrumento principal es un **test práctico**: resuelves en Python un reto parecido al de esta unidad y se corrige **solo con su batería de tests** (queda abierto, como complemento, algún ejercicio práctico).

!!! reto "La nota, sin sorpresas"
    **Nota = (tests superados ÷ total) × 10.** Se aprueba con 5. Esta unidad además incluye la nota de **FFE** (Formación y Fomento del Emprendimiento), que aporta un 10 % adicional al módulo completo — ver [Cómo se evalúa el módulo](../el-curso.md).

El informe además te marca, **sin puntuar**, tres buenas prácticas: usar la técnica del RA (aquí, `hashlib`/`re`), pasar `mypy` y documentar el código.

---

## Simulacro de examen tipo test

> 15 preguntas de opción múltiple. Cada una trae su propio código.

**1.** ¿Qué imprime este código?

```python
BASES = {"consentimiento", "contrato", "obligacion_legal",
         "interes_vital", "interes_publico", "interes_legitimo"}

def base_valida(b: str) -> bool:
    return b.strip().lower() in BASES

print(base_valida("  Contrato "))
print(base_valida("interes_comercial"))
```

A) `True True`
B) `True False`
C) `False True`
D) `False False`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>.strip().lower()</code> normaliza <code>"  Contrato "</code> a <code>"contrato"</code>, que sí está en el conjunto. <code>"interes_comercial"</code> no es ninguna de las seis bases válidas.</details>

**2.** ¿Qué imprime este código?

```python
import hashlib

def seudonimo(dni: str, sal: str = "cmo314") -> str:
    return hashlib.sha256((sal + dni.upper()).encode()).hexdigest()[:12]

print(seudonimo("11111111h") == seudonimo("11111111H"))
```

A) `True`
B) `False`
C) Lanza una excepción, los DNIs deben ir en mayúsculas
D) Depende del sistema operativo

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> La función aplica <code>.upper()</code> al DNI antes de hashear, así que <code>"11111111h"</code> y <code>"11111111H"</code> producen el mismo seudónimo.</details>

**3.** ¿Qué imprime este código?

```python
import hashlib

def seudonimo(dni: str, sal: str = "cmo314") -> str:
    return hashlib.sha256((sal + dni.upper()).encode()).hexdigest()[:12]

print(seudonimo("11111111H", "salA") == seudonimo("11111111H", "salB"))
```

A) `True`, porque el DNI es el mismo
B) `False`, porque la sal forma parte de lo que se hashea
C) Lanza una excepción, la sal debe ser siempre la misma
D) `True` solo si las dos sales tienen la misma longitud

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> La sal se concatena con el DNI antes de hashear; sales distintas producen seudónimos distintos para el mismo DNI. Por eso reutilizar la misma sal entre sistemas es lo que permite cruzarlos.</details>

**4.** ¿Qué imprime este código?

```python
def enmascarar_email(email: str) -> str:
    u, _, d = email.partition("@")
    if len(u) <= 2:
        return u[0] + "*@" + d
    return u[0] + "*" * (len(u) - 2) + u[-1] + "@" + d

print(enmascarar_email("laura.gomez@iesx.es"))
```

A) `l**********z@iesx.es`
B) `l*********z@iesx.es`
C) `**@iesx.es`
D) `laura.gomez@iesx.es` sin cambios

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> El usuario <code>"laura.gomez"</code> tiene 11 caracteres; se conserva el primero y el último, y los 9 del medio se sustituyen por asteriscos.</details>

**5.** ¿Qué imprime este código?

```python
import re

PATRON_DNI = re.compile(r"\b\d{8}[A-Za-z]\b")
PATRON_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")

def anonimizar_texto(t: str) -> str:
    t = PATRON_DNI.sub("[DNI]", t)
    t = PATRON_EMAIL.sub("[EMAIL]", t)
    return t

print(anonimizar_texto("Cliente 87654321X, tel 699123456, email laura@x.com"))
```

A) `Cliente [DNI], tel [TEL], email [EMAIL]`
B) `Cliente [DNI], tel 699123456, email [EMAIL]`
C) `Cliente 87654321X, tel 699123456, email [EMAIL]`
D) `[DNI], [DNI], [EMAIL]` — el teléfono también encaja con el patrón de DNI

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> El DNI y el email encajan con sus patrones y se sustituyen. El teléfono (9 dígitos, sin letra final) no encaja con <code>PATRON_DNI</code> (que exige una letra al final) ni existe un patrón de teléfono en esta versión de la función, así que queda expuesto.</details>

**6.** ¿Qué imprime este código?

```python
def plazo_ok(meses: int) -> bool:
    if meses < 0:
        raise ValueError(f"negativo: {meses}")
    return 1 <= meses <= 60

print(plazo_ok(0))
print(plazo_ok(36))
```

A) `True True`
B) `False True`
C) `True False`
D) `False False`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>0</code> no cumple <code>1 &lt;= meses</code> (el rango empieza en 1) → <code>False</code>. <code>36</code> sí está dentro de <code>[1,60]</code> → <code>True</code>.</details>

**7.** ¿Qué imprime este código?

```python
BASES = {"consentimiento", "contrato", "obligacion_legal", "interes_vital", "interes_publico", "interes_legitimo"}
def base_valida(b): return b.strip().lower() in BASES

def evaluar_tratamiento(t: dict) -> list[str]:
    fallos = []
    if not base_valida(t.get("base", "")):
        fallos.append("base_invalida")
    if not t.get("finalidad", "").strip():
        fallos.append("sin_finalidad")
    plazo = t.get("plazo_meses", -1)
    if plazo < 0 or plazo > 60:
        fallos.append("plazo_fuera_rango")
    return fallos

t = {"base": "consentimiento", "finalidad": "envío de newsletter", "plazo_meses": -3}
print(evaluar_tratamiento(t))
```

A) `[]`
B) `['plazo_fuera_rango']`
C) Lanza `ValueError`, porque el plazo es negativo
D) `['base_invalida', 'plazo_fuera_rango']`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> La base es válida y la finalidad no está vacía, pero el plazo es negativo. A diferencia de <code>plazo_ok</code>, aquí la comparación es directa (<code>plazo &lt; 0</code>) para poder acumular el fallo en la lista sin interrumpir la función con una excepción.</details>

**8.** ¿Qué imprime este código?

```python
def evaluar_tratamiento(t: dict) -> list[str]:
    # (misma función de la pregunta anterior)
    ...

def cumple(t: dict) -> bool:
    return not evaluar_tratamiento(t)

t = {"base": "consentimiento", "finalidad": "newsletter", "plazo_meses": 12}
print(cumple(t))
```

A) `True`
B) `False`
C) `[]`
D) `None`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> Con base válida, finalidad declarada y plazo dentro de rango, <code>evaluar_tratamiento</code> devuelve una lista vacía; <code>not []</code> es <code>True</code>.</details>

**9.** ¿Qué imprime este código?

```python
import hashlib

def seudonimo(dni, sal="cmo314"):
    return hashlib.sha256((sal + dni.upper()).encode()).hexdigest()[:12]

def seudonimizar_lote(dnis: list[str], sal: str) -> dict[str, str]:
    return {d: seudonimo(d, sal) for d in dnis}

lote = seudonimizar_lote(["11111111H", "22222222J"], "salX")
print(len(lote), all(len(v) == 12 for v in lote.values()))
```

A) `2 True`
B) `1 True`
C) `2 False`
D) `12 True`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> El diccionario tiene una entrada por cada DNI (2), y cada seudónimo generado tiene exactamente 12 caracteres (por el <code>[:12]</code> del hexdigest).</details>

**10.** Dos sistemas seudonimizan el mismo DNI con la **misma** sal, por error de configuración compartida:

```python
def sal_reutilizada(mapa1: dict, mapa2: dict) -> list[str]:
    return sorted(set(mapa1.values()) & set(mapa2.values()))

mapaA = {"11111111H": seudonimo("11111111H", "comun")}
mapaB = {"11111111H": seudonimo("11111111H", "comun")}
print(len(sal_reutilizada(mapaA, mapaB)) > 0)
```

A) `True`, se detecta la coincidencia
B) `False`, los diccionarios son distintos así que nunca coinciden
C) Lanza una excepción, no se pueden comparar sets de hashes
D) Depende del orden de las claves en cada diccionario

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> Como ambos sistemas usan la misma sal para el mismo DNI, generan el <b>mismo</b> seudónimo; la intersección de conjuntos lo detecta — es la señal de alarma de re-identificación cruzada.</details>

**11.** ¿Qué le ocurre a la columna `"nombre"` al ejecutar esto?

```python
import csv, io

def anonimizar_csv(texto_csv: str, columnas: list[str]) -> str:
    lector = csv.DictReader(io.StringIO(texto_csv))
    filas = []
    for fila in lector:
        for col in columnas:
            if col in fila:
                fila[col] = seudonimo(fila[col])
        filas.append(fila)
    salida = io.StringIO()
    escritor = csv.DictWriter(salida, fieldnames=lector.fieldnames or [])
    escritor.writeheader()
    escritor.writerows(filas)
    return salida.getvalue()

resultado = anonimizar_csv("nombre,dni\nAna,11111111H\n", columnas=["dni"])
print("11111111H" in resultado, "Ana" in resultado)
```

A) `False True`
B) `True False`
C) `False False`
D) `True True`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> Solo se seudonimizan las columnas indicadas en <code>columnas</code> (aquí, solo <code>"dni"</code>); <code>"nombre"</code> se copia tal cual, así que <code>"Ana"</code> sigue en el resultado y el DNI original ya no.</details>

**12.** ¿Qué imprime este código?

```python
def informe_cumplimiento(tratamientos: list[dict]) -> list[str]:
    lineas = []
    for t in tratamientos:
        f = evaluar_tratamiento(t)
        lineas.append(f"{t['nombre']}: {'OK' if not f else ','.join(f)}")
    return sorted(lineas, key=lambda l: ": OK" in l)

tratamientos = [
    {"nombre": "X", "base": "contrato", "finalidad": "a", "plazo_meses": 10},
    {"nombre": "Y", "base": "mala", "finalidad": "", "plazo_meses": -1},
]
print(informe_cumplimiento(tratamientos))
```

A) `['X: OK', 'Y: base_invalida,sin_finalidad,plazo_fuera_rango']`
B) `['Y: base_invalida,sin_finalidad,plazo_fuera_rango', 'X: OK']`
C) Están en el mismo orden que la lista original
D) Solo aparece `Y`, porque `X` se omite al cumplir

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> El <code>sorted(..., key=lambda l: ": OK" in l)</code> pone <code>False</code> antes que <code>True</code>: las líneas que <b>no</b> terminan en <code>": OK"</code> (los incumplimientos) van primero.</details>

**13.** *(Sobre el reto de la unidad)* ¿Qué imprime este código?

```python
import re

PATRON_DNI = re.compile(r"\b\d{8}[A-Za-z]\b")
PATRON_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")

def anonimizar_texto(t):
    t = PATRON_DNI.sub("[DNI]", t)
    t = PATRON_EMAIL.sub("[EMAIL]", t)
    return t

def anonimizar_fichero(texto: str) -> str:
    return "\n".join(anonimizar_texto(l) for l in texto.splitlines())

texto = "Cliente 12345678Z solicita baja\nContacto: ana@empresa.com"
print(anonimizar_fichero(texto))
```

A) `Cliente [DNI] solicita baja` / `Contacto: [EMAIL]` (dos líneas)
B) `Cliente 12345678Z solicita baja` / `Contacto: ana@empresa.com` (sin cambios)
C) Todo el texto en una sola línea, sin el salto
D) Lanza una excepción porque hay dos líneas

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> <code>anonimizar_fichero</code> aplica <code>anonimizar_texto</code> línea a línea y las vuelve a unir con <code>"\n"</code>, conservando la estructura del fichero original.</details>

**14.** *(Sobre el reto de la unidad)* ¿Qué imprime este código?

```python
def evaluar_tratamiento(t: dict) -> list[str]:
    # (misma función de las preguntas anteriores)
    ...

t = {"base": "obligacion_legal", "finalidad": "cumplimiento fiscal", "plazo_meses": 60}
print(evaluar_tratamiento(t))
```

A) `[]`
B) `['plazo_fuera_rango']`, porque 60 es el límite exacto
C) `['base_invalida']`
D) Lanza una excepción, 60 meses son demasiados años

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> <code>"obligacion_legal"</code> es una base válida, la finalidad no está vacía, y <code>60</code> cumple <code>plazo &lt;= 60</code> (el límite es inclusive) — no hay ningún fallo.</details>

**15.** *(Sobre el reto de la unidad)* Este tratamiento **no incluye la clave** `"plazo_meses"` en absoluto:

```python
def evaluar_tratamiento(t: dict) -> list[str]:
    fallos = []
    if not base_valida(t.get("base", "")):
        fallos.append("base_invalida")
    if not t.get("finalidad", "").strip():
        fallos.append("sin_finalidad")
    plazo = t.get("plazo_meses", -1)
    if plazo < 0 or plazo > 60:
        fallos.append("plazo_fuera_rango")
    return fallos

t = {"base": "contrato", "finalidad": "factura"}
print(evaluar_tratamiento(t))
```

A) `[]`, porque no se puede validar lo que no existe
B) `['plazo_fuera_rango']`
C) Lanza `KeyError`, falta la clave `"plazo_meses"`
D) `['sin_finalidad', 'plazo_fuera_rango']`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>t.get("plazo_meses", -1)</code> no lanza <code>KeyError</code>: como la clave no existe, devuelve el valor por defecto <code>-1</code>, que es negativo y por tanto incumple.</details>
