# Unidad 6 · Normativa y protección de datos

> **Módulo:** CMO-314 · Ciberseguridad · **RA6** · **Duración:** 8 h · **Peso:** 10 % · **Herramienta:** Docker Compose (2 laboratorios)

La técnica ya la conoces: cifrado y hash (UT1), registros y detección (UT2), filtrado (UT3). Esta última unidad responde a otra pregunta: **¿lo que haces es legal?** La seguridad técnica no basta si no cumple la ley. El RGPD, la LSSI-CE y normativas como el ENS o NIS2 marcan qué puedes hacer con datos personales y cómo debes protegerlos. En los laboratorios harás lo que hace una empresa cuando se pone en regla: **descubrir** dónde hay datos personales y **protegerlos** de forma demostrable.

!!! reto "El reto de la unidad"
    **Inventaría los datos personales de un sistema y déjalos protegidos:** seudonimizados, minimizados y con plazo de conservación, y demuéstralo.

```mermaid
flowchart TB
    A["RGPD: principios,<br/>bases y derechos"] --> B["Qué es un dato personal<br/>y cómo se localiza"]
    B --> L1["LAB 1<br/>Descubrir datos personales"]
    A --> C["Técnicas de protección:<br/>minimizar, seudonimizar, anonimizar"]
    C --> D["Plazos de<br/>conservación"]
    D --> L2["LAB 2<br/>Seudonimizar, anonimizar y conservar"]
    A --> N["LSSI-CE, ENS, NIS2"]
    style L1 fill:#d1fae5,color:#065f46,stroke:#10b981,stroke-width:3px
    style L2 fill:#d1fae5,color:#065f46,stroke:#10b981,stroke-width:3px
    style A fill:#dbeafe,color:#1e3a8a,stroke:#3b82f6,stroke-width:2px
```

**Qué sabrás hacer al terminar:** explicar los principios del RGPD, sus bases de licitud y los derechos de las personas · localizar datos personales en ficheros · diferenciar enmascarado, seudonimización y anonimización y aplicar cada una · aplicar un plazo de conservación · situar la LSSI-CE, el ENS y NIS2 en el mapa normativo.

**Cómo se trabaja (aula invertida):** lees la sección antes de clase → en clase haces el lab en parejas y resuelves sus ejercicios.

---

## 1. RGPD: principios, bases de licitud y derechos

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

| Base | Ejemplo |
|---|---|
| **Consentimiento** | Suscribirte a un boletín |
| **Contrato** | Guardar tu dirección para enviarte un pedido |
| **Obligación legal** | Conservar facturas para Hacienda |
| **Interés vital** | Dar datos médicos a un hospital en una emergencia |
| **Interés público** | Una administración tramitando una ayuda |
| **Interés legítimo** | Antifraude, siempre ponderado frente a los derechos de la persona |

!!! reto "Para pensar"
    Una tienda online guarda el email para enviarte la factura de tu compra (necesario para el contrato) **y también** para mandarte publicidad sin que lo hayas pedido. ¿Necesita la misma base de licitud para ambos usos? ¿Cuál falta para el segundo?

**Derechos de las personas:** acceso, rectificación, supresión («derecho al olvido»), oposición, limitación del tratamiento y portabilidad. Para atenderlos hay que **saber dónde están los datos**: de ahí el Lab 1.

---

## 2. Qué es un dato personal y cómo se localiza

**Dato personal** es cualquier información sobre una persona identificada o identificable.

| Tipo | Ejemplos |
|---|---|
| **Identificadores directos** | Nombre, DNI, email personal, teléfono |
| **Identificadores indirectos** | Dirección IP, matrícula, combinación de edad + código postal + profesión |
| **Categorías especiales** (art. 9) | Salud, religión, ideología, orientación sexual, datos biométricos — protección reforzada |
| **Datos financieros** | IBAN, tarjeta |

Muchos de estos datos tienen **un formato reconocible**, lo que permite buscarlos automáticamente en ficheros:

| Dato | Forma |
|---|---|
| DNI | 8 dígitos + letra (la letra se calcula con el resto de dividir el número entre 23) |
| Email | `usuario@dominio.tld` |
| Teléfono móvil | 9 dígitos que empiezan por 6, 7, 8 o 9 |
| IBAN español | `ES` + 22 dígitos |

!!! warning "Lo que un buscador no ve"
    Un patrón encuentra formatos, **no significados**: un nombre propio en un texto libre («llamó Mateo Ruiz») no tiene formato y se escapa. Los textos libres (notas de soporte, correos, comentarios) son donde más datos personales se cuelan sin que nadie lo sepa.

El resultado de localizar los datos es el **inventario** y, formalizado, el **registro de actividades de tratamiento (RAT)**: para cada tratamiento, finalidad, base de licitud, categorías de datos, plazo y medidas de seguridad.

> **Lo harás en el Lab 1:** buscar DNI, correos, teléfonos e IBAN en ficheros con datos sintéticos y analizar qué sobra.

---

## 3. Técnicas de protección

| Técnica | Qué hace | ¿Sigue siendo dato personal? |
|---|---|---|
| **Minimización** | No recoger / descartar lo innecesario | — (lo que no existe no se puede filtrar) |
| **Enmascarado** | Ocultar parte: `maria@x.com` → `m***@x.com` | Sí, si se puede reconstruir o combinar |
| **Seudonimización** | Sustituir el identificador por un código (por ejemplo, un hash con clave) | **Sí**: sigue bajo el RGPD |
| **Anonimización** | Hacer imposible, de forma irreversible, identificar a la persona | **No**: sale del ámbito del RGPD |

### 3.1 Seudonimización bien hecha

Un hash simple del DNI (`SHA-256`) **no basta**: los DNI son pocos y de formato fijo, así que un atacante calcula el hash de todos los posibles y compara (ataque por diccionario). La solución es **mezclar una clave secreta** («sal» secreta, con `HMAC`):

- Mismo DNI → mismo seudónimo (se pueden cruzar tablas).
- Sin la clave, no se puede recalcular ni revertir.
- Usar una clave distinta por sistema y por finalidad, para que no se puedan cruzar entre ellos.

### 3.2 Seudonimizar ≠ anonimizar

Si quien tiene el seudónimo **puede** (con la clave o cruzando otros datos) llegar a la persona, es seudonimización y el RGPD sigue aplicando. Anonimizar de verdad es difícil: no basta con quitar el nombre, porque la combinación de datos indirectos (edad, código postal, profesión) puede identificar igual. Por eso, ante la duda, se trata como dato personal.

> **Lo harás en el Lab 2:** seudonimizar, enmascarar y redactar, y comprobar con el buscador que no queda nada… y debatir qué riesgo sí queda.

---

## 4. Plazos de conservación

El principio de **limitación del plazo** impide guardar datos indefinidamente: cuando cumplen su finalidad, se **suprimen**. Matices:

| Situación | Qué se hace |
|---|---|
| La finalidad terminó y no hay obligación legal | **Suprimir** |
| Hay una obligación legal de conservar (facturas, por ejemplo) | **Bloquear**: conservar sin uso ordinario, solo a disposición de autoridades, y suprimir al terminar el plazo legal |
| Quieres seguir analizando datos agregados | **Anonimizar** antes de conservar |

Los plazos los fijan la finalidad y la ley, no la comodidad técnica. «Por si acaso» no es un plazo.

> **Lo harás en el Lab 2:** aplicar un plazo y ver cuántos registros se conservan.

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

!!! reto "Para pensar"
    Una empresa española envía comunicaciones comerciales por email sin que el destinatario lo haya solicitado. ¿Qué normativa española, además del RGPD, entra en juego?

---

## 6. Errores frecuentes (ten esto a mano)

| Error | Causa | Solución |
|---|---|---|
| Confundir seudonimización con anonimización | Pensar que el hash ya es «anónimo» | La seudonimización **sigue** bajo el RGPD; solo la anonimización real queda fuera |
| Hash del DNI sin clave | Pocos valores posibles → se calculan todos | `HMAC` con clave secreta |
| Reutilizar la misma clave entre sistemas | Facilita la re-identificación cruzada | Clave distinta y secreta por sistema y finalidad |
| Dar por «limpio» lo que solo pasó un buscador | Un patrón no reconoce nombres ni contexto | Revisar el texto libre y valorar el riesgo residual |
| Guardar datos «por si acaso» | Viola la limitación del plazo | Definir plazo, y suprimir o bloquear al vencer |
| Tratar datos sin base de licitud clara | «Si está registrado, vale para todo» | Cada finalidad distinta necesita su propia base |
| Practicar con datos reales de clientes o alumnos | Comodidad | Datos sintéticos siempre; otro uso ya es un tratamiento |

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

**Paso 3 · Analiza con criterio.** Para `clientes.csv` responde (secciones 1 y 2):

- ¿Cuál es la **base de licitud** de cada dato? ¿Hace falta el IBAN para enviar un boletín?
- ¿Qué campos incumplen la **minimización**?
- ¿Por qué `notas_soporte.txt` es un riesgo mayor que la tabla ordenada?

**Entregable:** `inventario-datos.md` con *fichero · tipo de dato · cantidad · base de licitud · riesgo*.

```bash
docker compose down -v
```

#### ✏️ Ejercicios del Lab 1

1. 🟢 **Principio violado.** Una empresa guarda el IBAN de una persona que solo se suscribió a un boletín. ¿Qué principio del RGPD incumple?
2. 🟢 **¿Dato personal?** Clasifica: nombre · dirección IP · DNI · «cliente VIP» (sin nombre) · diagnóstico médico. ¿Cuáles son categorías especiales?
3. 🟡 **Base de licitud por columna.** Para cada columna de `clientes.csv` indica la base de licitud que la justificaría y si la **minimizarías** (¿hace falta el IBAN para enviar un boletín?).
4. 🟡 **El texto libre.** Explica por qué `notas_soporte.txt` es un riesgo mayor que la tabla ordenada, aunque tenga muchos menos datos.
5. 🟠 **Derecho de supresión.** Una persona pide que borren sus datos. ¿Qué te dice el inventario del lab sobre dónde buscar? ¿Qué te faltaría para cumplir con garantías?
6. 🔴 **Amplía el buscador y rellena el RAT.** Añade un patrón nuevo a `PATRONES` (matrícula, o tarjeta de crédito validando el algoritmo de Luhn) sin falsos positivos con los datos del lab. Después escribe una fila del registro de actividades de tratamiento para `clientes.csv`: finalidad, base, categorías, plazo y medidas.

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

**Paso 5 · Seudonimizar ≠ anonimizar.** Si el atacante conoce un DNI y la sal, ¿puede localizar a la persona? ¿Y si solo tiene el seudónimo? Conecta la respuesta con la sección 3.2.

**Paso 6 · Plazo de conservación**

```bash
python scripts/conservacion.py salida/clientes_seudonimizado.csv 1825
```

Muestra cuántos registros superan **5 años** y escribe `clientes_vigentes.csv` con los que se conservan. ¿Qué diferencia hay entre *borrar* y *bloquear* cuando hay obligaciones legales de conservación?

**Entregable:** salida del buscador antes y después, y 5 líneas explicando qué riesgo queda.

```bash
docker compose down -v
```

#### ✏️ Ejercicios del Lab 2

1. 🟢 **Con sal o sin sal.** Explica por qué `SHA-256(dni)` sin clave es peor que `HMAC` con sal secreta, aunque ambos sean hashes. ¿Cuántos DNI posibles hay y qué implica?
2. 🟡 **Columna a columna.** Para cada columna de `clientes.csv`, decide qué medida aplica `anonimizar.py` (conservar, seudonimizar, enmascarar o descartar) y si estás de acuerdo.
3. 🟡 **«Limpio» no es «anonimizado».** El buscador dice «sin datos personales» sobre `salida/`. ¿Significa que los datos están anonimizados? Razona con la sección 3.2.
4. 🟠 **El nombre que queda.** Compara `notas_soporte.txt` con su versión redactada: ¿sigue el nombre «Mateo Ruiz»? ¿Qué harías para cubrir nombres propios y qué riesgo seguiría existiendo?
5. 🟠 **Plazos.** Ejecuta `conservacion.py` con 365, 1825 y 3650 días. Anota cuántos registros se conservan en cada caso y decide qué plazo defenderías para una base de clientes, justificándolo.
6. 🔴 **Política por tipo de dato.** Modifica `conservacion.py` para leer de un JSON un plazo distinto por tipo de dato (por ejemplo, 5 años para facturas y 1 año para currículums) y rechazar plazos inválidos con una excepción propia. Después escribe qué haría falta en producción para *bloquear* en vez de borrar.

---

## Autoevaluación rápida (conceptos)

<details><summary>1. ¿Qué exige el principio de minimización de datos?</summary>Recoger solo los datos estrictamente necesarios para la finalidad declarada.</details>
<details><summary>2. ¿Cuántas bases de licitud reconoce el RGPD?</summary>Seis: consentimiento, contrato, obligación legal, interés vital, interés público, interés legítimo.</details>
<details><summary>3. ¿Sigue bajo el RGPD un dato seudonimizado?</summary>Sí; solo la anonimización real queda fuera de su ámbito.</details>
<details><summary>4. ¿Por qué se usa HMAC con clave y no un hash simple para seudonimizar un DNI?</summary>Porque hay pocos DNI posibles y un atacante podría calcular el hash de todos; sin la clave no puede.</details>
<details><summary>5. ¿Qué datos se le escapan a un buscador por patrones?</summary>Los que no tienen formato fijo, como los nombres propios en un texto libre.</details>
<details><summary>6. ¿Qué diferencia hay entre suprimir y bloquear?</summary>Suprimir elimina; bloquear conserva sin uso ordinario mientras haya obligación legal.</details>
<details><summary>7. ¿Qué regula la LSSI-CE?</summary>El comercio electrónico y las comunicaciones comerciales por vía electrónica en España.</details>

## Glosario

| Término | Definición |
|---|---|
| **RGPD** | Reglamento General de Protección de Datos (UE). |
| **Base de licitud** | Fundamento legal que exige el RGPD para tratar datos personales. |
| **Categorías especiales** | Datos de salud, religión, ideología, biométricos…, con protección reforzada. |
| **RAT** | Registro de actividades de tratamiento: finalidad, base, datos, plazo y medidas. |
| **Seudonimización** | Sustituir un identificador por otro; sigue bajo el RGPD. |
| **Anonimización** | Eliminar toda posibilidad de identificación; queda fuera del RGPD. |
| **HMAC** | Hash con clave secreta; permite seudonimizar de forma estable e irreversible sin la clave. |
| **Bloqueo** | Conservar datos sin uso ordinario mientras dura una obligación legal. |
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
