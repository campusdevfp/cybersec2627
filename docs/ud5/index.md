# Unidad 5 · Hacking ético en laboratorio

> **Módulo:** CMO-314 · Ciberseguridad · **RA5** · **Duración:** 20 h · **Peso:** 25 % · **Herramienta:** Docker Compose (3 laboratorios) · `nmap`

Esta es la unidad de **síntesis**: reúne integridad (UT1), detección (UT2), filtrado (UT3) y riesgo (UT4) desde el otro lado — el de quien pone a prueba las defensas, **con permiso**, para encontrar el fallo antes que un atacante real. Harás un recorrido completo en un laboratorio cerrado: **reconocer** qué hay expuesto, **auditar** una aplicación web y **detectar** desde el equipo azul el escaneo que acabas de hacer. Es también, con diferencia, la unidad donde el uso ético importa más.

!!! danger "Esta unidad se trabaja EXCLUSIVAMENTE en el laboratorio"
    Todo lo que vas a hacer aquí — escaneo, auditoría — se ejecuta **solo** contra los contenedores de tu propio laboratorio o el laboratorio autorizado del centro. Hacerlo contra cualquier sistema que no sea tuyo, sin permiso explícito por escrito, es un delito (arts. 197 y 264 del Código Penal), aunque el escaneo en sí «no dañe nada». Ver [Uso ético y legal](../recursos/uso-etico.md).

!!! reto "El reto de la unidad"
    **Haz un ejercicio rojo-azul completo.** Descubre qué expone un objetivo, audita su web, y comprueba que desde el lado defensor se puede ver lo que hiciste.

```mermaid
flowchart TB
    A["Terminología y<br/>marco legal"] --> B["Fases del pentest"]
    B --> C["Reconocimiento<br/>y enumeración"]
    C --> L1["LAB 1<br/>Reconocimiento"]
    C --> D["Severidad<br/>e informe"]
    D --> W["Auditoría<br/>de una web"]
    W --> L2["LAB 2<br/>Auditoría web"]
    B --> E["Rojo, Azul, Púrpura<br/>y MITRE ATT&CK"]
    E --> L3["LAB 3<br/>Rojo contra Azul"]
    style L1 fill:#d1fae5,color:#065f46,stroke:#10b981,stroke-width:3px
    style L2 fill:#d1fae5,color:#065f46,stroke:#10b981,stroke-width:3px
    style L3 fill:#d1fae5,color:#065f46,stroke:#10b981,stroke-width:3px
    style A fill:#dbeafe,color:#1e3a8a,stroke:#3b82f6,stroke-width:2px
```

**Qué sabrás hacer al terminar:** distinguir hacking ético de delito informático y situar las fases de un pentest · descubrir equipos, puertos y servicios con `nmap` y clasificar lo hallado por severidad · redactar un hallazgo con evidencia y recomendación · auditar la configuración de una web · detectar un escaneo en los registros y relacionarlo con MITRE ATT&CK · explicar qué hace cada equipo (Rojo, Azul, Púrpura).

**Cómo se trabaja (aula invertida):** lees la sección antes de clase → en clase haces el lab en parejas, **siempre dentro del laboratorio**, con el profesorado supervisando, y resuelves sus ejercicios.

---

## 1. Hacking ético: terminología y marco legal

| Término | Qué significa |
|---|---|
| **Hacking ético / pentest** | Poner a prueba la seguridad de un sistema **con autorización explícita** |
| **Alcance (scope)** | Qué sistemas están autorizados a probarse, y cuáles no |
| **Reglas de enfrentamiento** | Cuándo, cómo y con qué límites se hace la prueba |
| **Black hat** | Ataca sin autorización, con intención maliciosa |
| **White hat** | Es lo que vas a practicar: autorizado, documentado, con permiso |
| **Grey hat** | Sin autorización pero sin intención maliciosa — **sigue siendo ilegal** |

```mermaid
flowchart LR
    P["Permiso por escrito"] --> Al["Alcance definido"]
    Al --> Pr["Pruebas dentro<br/>del alcance"]
    Pr --> Inf["Informe de<br/>vulnerabilidades"]
    Inf --> Rem["Remediación"]
```

!!! warning "Sin autorización por escrito, no hay pentest: hay delito"
    La diferencia entre un profesional de la ciberseguridad y un delincuente **no es la técnica** — es exactamente la misma. La diferencia es el **permiso**. Ni «solo estaba mirando» ni «no hice daño» son defensa legal.

---

## 2. Fases de un pentest

```mermaid
flowchart LR
    R["1 · Reconocimiento<br/>info pública, pasivo"] --> E["2 · Enumeración<br/>puertos, servicios"]
    E --> V["3 · Explotación<br/>vulnerabilidades"]
    V --> Pe["4 · Post-explotación<br/>alcance del acceso"]
    Pe --> I["5 · Informe<br/>hallazgos + remediación"]
```

En esta unidad trabajas las fases **1, 2 y 5** — reconocer, enumerar e informar — y la defensa que las detecta. La explotación queda fuera del curso: para entender el riesgo basta saber **qué está expuesto y por qué es peligroso**.

---

## 3. Reconocimiento y enumeración

- **Pasivo:** información pública, sin tocar el objetivo (buscadores, registros DNS, certificados).
- **Activo:** interactúas con el objetivo (lo escaneas) y **dejas rastro**.

Un servicio de red escucha en un **puerto** (`22` SSH, `80` HTTP, `443` HTTPS, `5432` PostgreSQL…). Al sondear un puerto TCP puede ocurrir:

| Estado | Qué ha pasado | Qué significa |
|---|---|---|
| **Abierto** | El servidor acepta la conexión | Hay un servicio escuchando |
| **Cerrado** | El servidor responde rechazando | Alcanzable, pero sin servicio |
| **Filtrado** | No hay respuesta | Un cortafuegos descarta el tráfico |

Dos técnicas que verás:

- **Escaneo de conexión completa:** se abre la conexión TCP entera. Es lo que hace el escáner del lab.
- **Banner grabbing:** leer lo que el servicio «dice» al conectar (nombre y versión) para identificarlo.

**`nmap`** es la navaja suiza: descubre equipos vivos (`-sn`), puertos abiertos y, con `-sV`, **la versión** de cada servicio. Un servicio con versión conocida se cruza con bases de vulnerabilidades (la NVD que viste en la UT2).

> **Lo harás en el Lab 1:** descubrir equipos y servicios con `nmap` y con el escáner del lab, y comprobar que el escáner **se niega** a salir del laboratorio.

---

## 4. Clasificar por severidad e informar

No todos los puertos abiertos preocupan igual. Criterios para puntuar un hallazgo:

| Criterio | Pregunta |
|---|---|
| **Exposición** | ¿Quién llega a él? (la red del lab, toda la empresa, Internet) |
| **Cifrado** | ¿El tráfico va en claro? (Telnet, FTP, HTTP) |
| **Autenticación** | ¿Pide credenciales? ¿Son por defecto? |
| **Versión** | ¿Está obsoleta o tiene vulnerabilidades conocidas? |
| **Valor del activo** | ¿Qué hay detrás? (una base de datos pesa más que una web estática) |

Referencia rápida:

| Severidad | Ejemplos |
|---|---|
| 🔴 **ALTA** | Telnet (23), FTP (21), bases de datos (3306, 5432) o RDP (3389) abiertos a toda la red |
| 🟠 **MEDIA** | SSH (22) con contraseña, HTTP (80) sin TLS |
| 🟢 **BAJA / INFO** | HTTPS (443) bien configurado |

Un buen **hallazgo** en el informe tiene siempre cuatro partes:

1. **Qué** (puerto, servicio, versión) y **dónde** (host).
2. **Evidencia:** la salida del comando que lo demuestra.
3. **Severidad** y por qué.
4. **Recomendación** concreta de remediación.

!!! reto "Para pensar"
    Un cliente tiene el puerto 3389 (escritorio remoto) abierto **a Internet**. ¿Por qué es especialmente peligroso? Pista: piensa en la fuerza bruta de la UT4 sin un segundo factor.

---

## 5. Auditoría de una aplicación web

Muchos fallos web no son de código sino de **configuración**: es la categoría *Security Misconfiguration* del OWASP Top 10. Tres comprobaciones sencillas y reveladoras:

| Comprobación | Qué busca | Por qué importa |
|---|---|---|
| **Cabeceras de seguridad** | Que el servidor las envíe | Instruyen al navegador para frenar ataques |
| **Versión expuesta** | `Server: nginx/1.x.y` | Dice al atacante qué vulnerabilidades probar |
| **Listado de directorios** | Que `/backup/` se pueda listar | Puede regalar copias, credenciales o código |

Las cabeceras que auditarás:

| Cabecera | Qué hace |
|---|---|
| `X-Content-Type-Options: nosniff` | Impide que el navegador «adivine» tipos de contenido |
| `X-Frame-Options: DENY` | Evita que otra web te incrustes en un marco (*clickjacking*) |
| `Content-Security-Policy` | Limita desde dónde se cargan scripts y recursos |
| `Referrer-Policy` | Controla qué información de origen se envía |
| `Strict-Transport-Security` | Obliga a usar HTTPS (solo tiene efecto sobre HTTPS) |

> **Lo harás en el Lab 2:** auditar una web mal configurada y otra correcta, corregir la mala y comprobar la mejora.

---

## 6. Equipos Rojo, Azul, Púrpura y MITRE ATT&CK

| Equipo | Rol |
|---|---|
| **Rojo (Red Team)** | Ataca (simulado) para encontrar fallos — lo que haces en el Lab 1 |
| **Azul (Blue Team)** | Defiende y detecta — lo que hiciste en la UT2 y harás en el Lab 3 |
| **Púrpura (Purple Team)** | Ambos colaboran para mejorar juntos |

**MITRE ATT&CK** es un catálogo público de técnicas de ataque reales, organizado por fases. Da vocabulario común entre atacantes (simulados) y defensores. Un escaneo se etiqueta así:

- **T1595 · Active Scanning:** reconocimiento activo desde fuera.
- **T1046 · Network Service Discovery:** descubrir servicios desde dentro de la red.

### 6.1 Cómo se detecta un escaneo

Un escaneo tiene una huella clara en los registros: **una misma IP origen toca muchos puertos distintos en muy poco tiempo**. La regla de detección tiene dos parámetros:

| Parámetro | Efecto si lo bajas | Efecto si lo subes |
|---|---|---|
| **Umbral** (nº de puertos distintos) | Más falsas alarmas (un cliente legítimo usa varios servicios) | Se te escapan escaneos pequeños |
| **Ventana** (segundos) | Solo ves escaneos rapidísimos | Aumentan las falsas alarmas |

Un atacante paciente puede escanear **despacio** (pocos puertos cada vez) y quedar por debajo de la ventana: es un **falso negativo**. Detectar bien exige afinar y combinar señales.

> **Lo harás en el Lab 3:** escanear como equipo rojo, detectar como equipo azul y afinar umbral y ventana.

---

## 7. Errores frecuentes (ten esto a mano)

| Error | Causa | Solución |
|---|---|---|
| Escanear algo que no es tuyo | Falta de alcance definido | **Nunca.** Solo el laboratorio autorizado |
| Confundir «cerrado» con «filtrado» | Interpretar mal la respuesta | Cerrado = rechaza; filtrado = silencio de un cortafuegos |
| Informe que solo lista puertos | Sin evidencia ni recomendación | Cada hallazgo: qué, evidencia, severidad y remedio |
| Fiarse de una sola herramienta | Cada escáner ve y puntúa distinto | Contrastar (`nmap` y el escáner del lab) |
| Detección que dispara con todo | Umbral demasiado bajo | Afinar con tráfico legítimo de referencia |
| Decir «no me detectaron» sin más | No comprobar el lado azul | Mirar los registros: ¿qué rastro dejé? |

---

## 🧪 Laboratorios en Docker (RA5)

Los tres laboratorios se hacen **dentro de un entorno cerrado**: lo que escaneas, lo auditas y lo detectas desde el otro lado. Cada lab acaba con sus **ejercicios**. Son **tres laboratorios de unas 2 h cada uno** (6 h de las 20 h de la unidad; el resto es teoría y el proyecto), en orden: **reconocer → auditar → detectar**.

| Lab | Equipo | Qué haces | Duración | Red |
|---|---|---|---|---|
| **1 · Reconocimiento** | 🔴 Rojo | Escaneas el laboratorio con `nmap` y con tu escáner, y clasificas lo que encuentras | ~2 h | `172.20.11.0/24` |
| **2 · Auditoría web** | 🔴 / 🔵 | Compruebas cabeceras, versión expuesta y listado de directorios; corriges y vuelves a medir | ~2 h | `172.20.12.0/24` |
| **3 · Rojo contra Azul** | 🟣 Púrpura | Detectas en los registros el escaneo del lab 1 y lo relacionas con MITRE ATT&CK | ~2 h | `172.20.13.0/24` |

!!! danger "Solo dentro del laboratorio"
    Las tres redes son `internal: true`: **no tienen salida a Internet** y los contenedores solo se ven entre sí. Además, `escaner.py` **se niega** a sondear cualquier dirección que no sea privada o de loopback. Esto no es un adorno: escanear sistemas ajenos sin permiso es delito (ver [Uso ético y legal](../recursos/uso-etico.md)).

!!! tip "Patrón común"
    ```bash
    cd labs/labN
    docker compose up -d --build
    docker compose exec <servicio> bash
    # ... trabajas ...
    docker compose down -v
    ```

---

### 🧪 Lab 1 · Reconocimiento del laboratorio

**Objetivo:** hacer el **inventario de lo que está expuesto** en una red y clasificarlo por severidad, contrastando tu escáner con `nmap`.

```text title="Red del lab"
172.20.11.10  web      nginx
172.20.11.11  ssh      OpenSSH
172.20.11.12  db       PostgreSQL
172.20.11.20  scanner  tu estación (nmap + escaner.py)
```

**Paso 1 · Levanta y entra**

```bash title="Terminal (dentro de labs/lab1/)"
docker compose up -d --build
docker compose exec scanner bash
```

**Paso 2 · Descubre los equipos y sus servicios con `nmap`**

```bash title="Dentro del scanner"
nmap -sn 172.20.11.0/24          # ¿quién está vivo?
nmap -sV 172.20.11.10-12         # ¿qué servicio y qué versión?
```

**Paso 3 · Haz lo mismo con tu escáner** (escrito con `socket` y concurrencia; léelo para ver cómo sondea y lee el banner):

```bash
python escaner.py 172.20.11.10 --puertos 1-1024
python escaner.py 172.20.11.12 --puertos 5000-5500
```

**Paso 4 · Compruebas el freno ético.** Intenta un destino que no es del laboratorio:

```bash
python escaner.py 8.8.8.8
```

Debe negarse. Lee `objetivo_permitido()` y explica **por qué** es una buena práctica incluir ese control en una herramienta de pentesting.

**Paso 5 · Informe.** Para cada puerto abierto: servicio, versión/banner, **severidad** (sección 4) y una recomendación. Un puerto de base de datos abierto a toda la red es un hallazgo aunque pida contraseña: ¿por qué?

**Entregable:** `informe-reconocimiento.md` con la tabla *host · puerto · servicio · severidad · recomendación*.

```bash
docker compose down -v
```

#### ✏️ Ejercicios del Lab 1

1. 🟢 **Tres estados.** Explica la diferencia entre puerto *abierto*, *cerrado* y *filtrado*. ¿Cuál de los tres no podrías distinguir de «el equipo no existe» y por qué?
2. 🟢 **Dos comandos.** ¿Qué descubre `nmap -sn` y qué añade `nmap -sV`? ¿Por qué la versión importa para el informe?
3. 🟡 **Contrasta.** Compara lo que encontró `nmap` con lo que encontró `escaner.py`. ¿Coinciden? Si no, explica la diferencia (puertos escaneados, banners, tiempos).
4. 🟡 **Hallazgo completo.** Redacta el hallazgo del puerto de PostgreSQL con sus cuatro partes: qué y dónde, evidencia, severidad con criterios de la sección 4 y recomendación.
5. 🟠 **¿Por qué se niega?** Lee `objetivo_permitido()` y explica qué protege. ¿Sustituye al permiso por escrito? Razona la respuesta.
6. 🔴 **Alcance y reglas.** Escribe en 5-8 líneas el apartado «Alcance y reglas de enfrentamiento» de un pentest sobre este laboratorio: qué entra, qué no, horario, métodos permitidos y a quién avisar si algo falla.

---

### 🧪 Lab 2 · Auditoría de una web: antes y después

**Objetivo:** auditar **dos servidores web** con el mismo contenido, uno mal configurado y otro bien, y **arreglar el malo** hasta igualar la puntuación.

```text title="Red del lab"
172.20.12.10  web-inseguro  versión visible, sin cabeceras, listado de directorios
172.20.12.11  web-seguro    server_tokens off + cabeceras de seguridad
172.20.12.20  auditor       python + auditor_web.py
```

**Paso 1 · Levanta y audita los dos**

```bash title="Terminal (dentro de labs/lab2/)"
docker compose up -d
docker compose exec auditor python auditor_web.py http://172.20.12.10 http://172.20.12.11
```

El auditor comprueba cinco cabeceras de seguridad, si el `Server` revela la versión y si `/backup/` se puede listar.

**Paso 2 · Interpreta.** ¿Qué riesgo concreto añade cada fallo? (Un listado de directorios con un `config.bak` es el ejemplo clásico de *exposición de información sensible*.)

**Paso 3 · Corrige.** Edita `configs/nginx-inseguro.conf` para que cumpla la misma política que `nginx-seguro.conf` y reinicia solo ese servicio:

```bash
docker compose restart web-inseguro
docker compose exec auditor python auditor_web.py http://172.20.12.10
```

**Paso 4 · Reflexiona.** `Strict-Transport-Security` solo tiene efecto sobre HTTPS, pero el lab sirve HTTP. ¿Cuenta como mejora real aquí? ¿Cuándo sí?

**Entregable:** capturas de la puntuación antes y después, y el `nginx-inseguro.conf` corregido.

```bash
docker compose down -v
```

#### ✏️ Ejercicios del Lab 2

1. 🟢 **Cabecera → función.** Une cada cabecera con lo que hace: `X-Frame-Options` · `Content-Security-Policy` · `X-Content-Type-Options` · `Strict-Transport-Security` · `Referrer-Policy`.
2. 🟡 **Ordena por gravedad.** Ordena los fallos del servidor inseguro de más a menos graves y justifica el orden. ¿Por qué `config.bak` visible en `/backup/` pesa más que una cabecera ausente?
3. 🟡 **Antes y después.** Corrige `nginx-inseguro.conf`, reinicia y audita de nuevo. ¿Qué puntuación consigues? Si no llegas a 100, explica qué te falta.
4. 🟠 **HSTS en HTTP.** El lab sirve HTTP, no HTTPS. ¿Tiene sentido enviar `Strict-Transport-Security` aquí? ¿Cuándo sí?
5. 🟠 **Más allá del listado.** Además de `config.bak`, ¿qué otros ficheros esperarías encontrar en un directorio expuesto (copias, credenciales, repositorios)? ¿Qué harías para evitarlo?
6. 🔴 **Amplía el auditor.** Añade a `auditor_web.py` una comprobación nueva (métodos HTTP permitidos con `OPTIONS`, si responde `/.git/`…) y súmala a la puntuación. Gestiona los errores de red sin que el programa se caiga.

---

### 🧪 Lab 3 · Rojo contra Azul: detecta el escaneo

**Objetivo:** ponerte **en el lado de quien defiende**: un equipo escanea y el otro lo detecta en los registros. Es el ejercicio *púrpura* de la sección 6.

```text title="Red del lab"
172.20.13.10  victima    señuelo: escucha en 8 puertos y registra cada conexión
172.20.13.20  atacante   usa el escaner.py del lab 1
172.20.13.30  analista   lee el registro y detecta el patrón
```

**Paso 1 · Levanta**

```bash title="Terminal (dentro de labs/lab3/)"
docker compose up -d --build
```

**Paso 2 · El equipo rojo escanea**

```bash
docker compose exec atacante python escaner.py 172.20.13.10 --puertos 1-1024
```

**Paso 3 · El equipo azul analiza**

```bash
docker compose exec analista cat /logs/conexiones.log
docker compose exec analista python detectar_escaneo.py
```

El detector marca una IP que toca **≥ 5 puertos distintos en ≤ 10 s** y la relaciona con la técnica **T1046 · Network Service Discovery** de MITRE ATT&CK.

**Paso 4 · Afina.** Cambia `umbral` y `ventana` en `detecta()`. ¿Cuándo salta una **falsa alarma** (un cliente legítimo que usa varios servicios)? ¿Y un **falso negativo**?

**Paso 5 · Equipo rojo, segundo intento.** Repite el escaneo **más despacio** (pocos puertos por tanda). ¿Lo detecta? Explica por qué la detección por ventana de tiempo tiene este punto ciego.

**Paso 6 · Respuesta.** Propón una regla de cortafuegos (UT3) que limite este comportamiento y qué registraría para investigar después.

**Entregable:** informe breve *qué hizo el equipo rojo · qué vio el azul · qué cambiarías*.

```bash
docker compose down -v
```

#### ✏️ Ejercicios del Lab 3

1. 🟢 **El rastro.** ¿Qué dos datos de cada línea del registro necesita el detector para distinguir un escaneo de tráfico normal?
2. 🟡 **Afina.** Prueba umbral 3, 5 y 8, y ventana 2, 10 y 60 s. Anota una tabla con el resultado de cada combinación. ¿Con cuál habría falsas alarmas? ¿Con cuál se te escaparía el escaneo?
3. 🟡 **Falsa alarma.** Describe un cliente legítimo que dispararía la alerta (por ejemplo, una aplicación que usa varios servicios). ¿Cómo lo distinguirías de un atacante?
4. 🟠 **Despacio.** Repite el escaneo en tandas pequeñas y espaciadas. ¿Lo detecta ahora? Explica el punto ciego y propón cómo cubrirlo.
5. 🟠 **Fase y técnica.** ¿En qué fase del pentest estabas al escanear y qué técnica de ATT&CK dejas en el rastro: T1595 o T1046? Justifica la elección según desde dónde escaneas.
6. 🔴 **Rojo y Azul, informe conjunto.** Redacta un informe púrpura de media página: qué hizo el equipo rojo, qué vio el azul, qué cambiarías (por ejemplo, una regla de cortafuegos de la UT3 que limite el ritmo de conexiones) y qué registrarías para investigar.

---

## Autoevaluación rápida (conceptos)

<details><summary>1. ¿Qué diferencia legal hay entre un pentest y un ataque?</summary>La autorización explícita por escrito.</details>
<details><summary>2. ¿Qué fases del pentest trabajas en esta unidad?</summary>Reconocimiento, enumeración e informe; la explotación queda fuera del curso.</details>
<details><summary>3. ¿Qué significa que un puerto esté «filtrado»?</summary>Que no hay respuesta: un cortafuegos descarta el tráfico.</details>
<details><summary>4. ¿Qué cuatro partes debe tener un hallazgo en el informe?</summary>Qué y dónde, evidencia, severidad y recomendación.</details>
<details><summary>5. ¿Qué hace el equipo Rojo, qué el Azul y qué el Púrpura?</summary>Rojo ataca (simulado), Azul defiende y detecta, Púrpura hace que colaboren.</details>
<details><summary>6. ¿Cómo se ve un escaneo en los registros?</summary>Una misma IP toca muchos puertos distintos en muy poco tiempo.</details>
<details><summary>7. ¿Qué es un falso negativo en la detección de escaneos?</summary>Un escaneo real que no salta la alerta, por ejemplo uno lento por debajo de la ventana.</details>

## Glosario

| Término | Definición |
|---|---|
| **Pentest** | Prueba de penetración: ataque simulado y autorizado para encontrar fallos. |
| **Alcance (scope)** | Qué sistemas están autorizados a probarse. |
| **Enumeración** | Fase de descubrir qué servicios/puertos expone un sistema. |
| **Banner grabbing** | Leer lo que un servicio «dice» al conectar, para identificarlo. |
| **Puerto abierto / cerrado / filtrado** | Acepta conexiones / las rechaza / no responde por un cortafuegos. |
| **Cabecera de seguridad** | Instrucción HTTP que indica al navegador cómo protegerse. |
| **MITRE ATT&CK** | Catálogo público de técnicas de ataque, organizado por fases. |
| **Equipo Rojo / Azul / Púrpura** | Ataca (simulado) / defiende / colabora entre ambos. |

## Cómo se evalúa esta unidad (RA5)

El instrumento principal es un **test práctico**: resuelves en Python un reto parecido al de esta unidad y se corrige **solo con su batería de tests**, siempre contra un objetivo de laboratorio (queda abierto, como complemento, algún ejercicio práctico e informe de vulnerabilidades).

!!! reto "La nota, sin sorpresas"
    **Nota = (tests superados ÷ total) × 10.** Se aprueba con 5.

El informe además te marca, **sin puntuar**, tres buenas prácticas: usar la técnica del RA (aquí, `socket`), pasar `mypy` y documentar el código.

---

## Simulacro de examen tipo test

> 15 preguntas de opción múltiple. Cada una trae su propio código.

**1.** ¿Qué imprime este código, sabiendo que en `127.0.0.1` no hay ningún servicio escuchando en el puerto 65431?

```python
import socket

def puerto_abierto(host: str, puerto: int, timeout: float = 0.3) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        return s.connect_ex((host, puerto)) == 0

print(puerto_abierto("127.0.0.1", 65431))
```

A) `True`
B) `False`
C) Lanza una excepción porque el puerto no existe
D) Se queda esperando indefinidamente

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>connect_ex</code> devuelve un código distinto de <code>0</code> cuando no hay nada escuchando; la función lo traduce a <code>False</code>. El <code>timeout</code> evita que se quede esperando indefinidamente.</details>

**2.** ¿Qué imprime este código?

```python
INSEGUROS = {21, 23, 25, 135, 445, 3389}
REVISAR = {80, 8080, 110, 143}

def severidad(p: int) -> str:
    if p in INSEGUROS: return "INSEGURO"
    if p in REVISAR: return "REVISAR"
    return "OK"

print(severidad(21), severidad(443))
```

A) `INSEGURO OK`
B) `OK INSEGURO`
C) `REVISAR OK`
D) `INSEGURO REVISAR`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> El 21 es FTP (en <code>INSEGUROS</code>); el 443 es HTTPS, que no está en ninguno de los dos conjuntos, así que cae en <code>"OK"</code>.</details>

**3.** Comparas estas dos formas de escanear los mismos 200 puertos:

```python
# Versión A
abiertos_a = [p for p in puertos if puerto_abierto(host, p, 0.3)]

# Versión B
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=50) as ex:
    resultados = ex.map(lambda p: (p, puerto_abierto(host, p, 0.3)), puertos)
abiertos_b = [p for p, ok in resultados if ok]
```

¿Por qué la versión B es mucho más rápida, aunque el resultado final (`abiertos_a == abiertos_b`) sea el mismo?

A) Porque `ThreadPoolExecutor` cambia el `timeout` de cada conexión
B) Porque muchas esperas de red se solapan en paralelo en vez de sumarse una tras otra
C) Porque la versión A tiene un error de sintaxis que la ralentiza
D) No hay diferencia real de velocidad entre ambas

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> Sondear un puerto es esperar una respuesta de red (I/O). En la versión A, cada espera ocurre una detrás de otra; en la B, hasta 50 esperas ocurren a la vez, así que el tiempo total es el de la espera más larga, no la suma de las 200.</details>

**4.** ¿Qué ocurre al ejecutar este código?

```python
def rango(ini: int, fin: int) -> list[int]:
    if ini > fin:
        raise ValueError("ini > fin")
    return list(range(ini, fin + 1))

print(rango(50, 10))
```

A) `[50, 49, ..., 10]` en orden descendente
B) `[]`
C) Lanza `ValueError`
D) `[10, 11, ..., 50]`, la función corrige el orden sola

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: C.</b> La función comprueba explícitamente que <code>ini</code> no sea mayor que <code>fin</code> y rechaza el rango sin sentido en vez de devolver algo raro.</details>

**5.** ¿Qué imprime este código?

```python
def servicio_de(puerto: int) -> str:
    return {22: "SSH", 80: "HTTP", 443: "HTTPS", 3389: "RDP"}.get(puerto, "desconocido")

print(servicio_de(3389), servicio_de(9999))
```

A) `RDP desconocido`
B) `desconocido RDP`
C) `RDP None`
D) Lanza `KeyError` en la segunda llamada

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> <code>dict.get(clave, valor_por_defecto)</code> nunca lanza <code>KeyError</code>: si la clave no existe, devuelve el valor por defecto.</details>

**6.** ¿Qué imprime este código?

```python
def informe(clasificado: dict) -> list[str]:
    orden = {"INSEGURO": 0, "REVISAR": 1, "OK": 2}
    return [f"{p}:{s}" for p, s in sorted(clasificado.items(), key=lambda kv: (orden[kv[1]], kv[0]))]

print(informe({443: "OK", 21: "INSEGURO", 80: "REVISAR"}))
```

A) `['21:INSEGURO', '80:REVISAR', '443:OK']`
B) `['443:OK', '80:REVISAR', '21:INSEGURO']`
C) `['21:INSEGURO', '443:OK', '80:REVISAR']`
D) El orden es el mismo que en el diccionario original

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> El <code>sorted</code> ordena primero por gravedad (<code>INSEGURO</code> antes que <code>REVISAR</code> antes que <code>OK</code>), no por número de puerto ni por orden de inserción.</details>

**7.** ¿Qué imprime este código?

```python
from collections import Counter

def resumen(clasificado: dict) -> dict:
    return dict(Counter(clasificado.values()))

print(resumen({21: "INSEGURO", 23: "INSEGURO", 443: "OK"}))
```

A) `{'INSEGURO': 2, 'OK': 1}`
B) `{21: 1, 23: 1, 443: 1}`
C) `{'INSEGURO': 1, 'OK': 1}`
D) `3`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> <code>Counter</code> sobre los <b>valores</b> del diccionario (las severidades) cuenta cuántas veces aparece cada una, no cuántos puertos hay.</details>

**8.** ¿Qué imprime este código?

```python
def solo_inseguros(clasificado: dict) -> list[int]:
    return sorted(p for p, s in clasificado.items() if s == "INSEGURO")

print(solo_inseguros({21: "INSEGURO", 443: "OK", 23: "INSEGURO"}))
```

A) `[21, 23]`
B) `[23, 21]`
C) `[21, 23, 443]`
D) `[]`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> Se filtran solo los puertos con severidad <code>"INSEGURO"</code> (21 y 23) y se devuelven ordenados.</details>

**9.** ¿Qué imprime este código?

```python
def nuevos_puertos(anterior: list[int], actual: list[int]) -> list[int]:
    return sorted(set(actual) - set(anterior))

print(nuevos_puertos([22, 80], [22, 80, 3389]))
```

A) `[3389]`
B) `[22, 80]`
C) `[22, 80, 3389]`
D) `[]`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> La diferencia de conjuntos <code>set(actual) - set(anterior)</code> deja solo lo que aparece ahora y no estaba en el escaneo anterior.</details>

**10.** ¿Qué imprime este código?

```python
import math

def tiempo_estimado(n_puertos: int, hilos: int, timeout: float) -> float:
    tandas = math.ceil(n_puertos / hilos)
    return round(tandas * timeout, 2)

print(tiempo_estimado(n_puertos=1000, hilos=50, timeout=0.3))
```

A) `300.0`
B) `6.0`
C) `20.0`
D) `0.3`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>1000 ÷ 50 = 20</code> tandas de 50 hilos cada una; <code>20 × 0.3 = 6.0</code> segundos en el peor caso.</details>

**11.** ¿Qué imprime este código?

```python
def es_objetivo_valido(host: str) -> bool:
    return host in ("127.0.0.1", "localhost") or host.startswith("10.0.20.")

print(es_objetivo_valido("10.0.20.55"))
print(es_objetivo_valido("172.20.0.5"))
```

A) `True True`
B) `True False`
C) `False True`
D) `False False`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>10.0.20.55</code> empieza por el prefijo autorizado de laboratorio; <code>172.20.0.5</code> no está en la lista de excepciones ni empieza por ese prefijo.</details>

**12.** ¿Qué ocurre al ejecutar este código?

```python
def es_objetivo_valido(host: str) -> bool:
    return host in ("127.0.0.1", "localhost") or host.startswith("10.0.20.")

def escaneo_seguro(host: str, puertos: list[int]):
    if not es_objetivo_valido(host):
        raise ValueError(f"no autorizado: {host}")
    return "escaneado"

print(escaneo_seguro("8.8.8.8", [80]))
```

A) Imprime `"escaneado"`
B) Lanza `ValueError` antes de escanear nada
C) Imprime `None`
D) Escanea igualmente y solo muestra un aviso por consola

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>8.8.8.8</code> no es un objetivo de laboratorio válido, así que el guardarraíl lanza <code>ValueError</code> <b>antes</b> de intentar ningún escaneo.</details>

**13.** ¿Qué imprime este código?

```python
INSEGUROS = {21, 23, 25, 135, 445, 3389}
REVISAR = {80, 8080, 110, 143}

def severidad(p: int) -> str:
    if p in INSEGUROS: return "INSEGURO"
    if p in REVISAR: return "REVISAR"
    return "OK"

def clasificar(abiertos: list[int]) -> dict:
    return {p: severidad(p) for p in abiertos}

print(clasificar([80, 3389, 443]))
```

A) `{80: 'REVISAR', 3389: 'INSEGURO', 443: 'OK'}`
B) `{80: 'INSEGURO', 3389: 'REVISAR', 443: 'OK'}`
C) `{80: 'OK', 3389: 'OK', 443: 'OK'}`
D) `['REVISAR', 'INSEGURO', 'OK']`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> Cada puerto se clasifica según su propia severidad: 80 está en <code>REVISAR</code>, 3389 en <code>INSEGUROS</code>, y 443 no está en ninguno de los dos.</details>

**14.** *(Sobre el reto de la unidad)* ¿Qué imprime este código?

```python
def generar_informe(host: str, clasificado: dict) -> list[str]:
    orden = {"INSEGURO": 0, "REVISAR": 1, "OK": 2}
    lineas = [f"Informe de {host}"]
    for p, s in sorted(clasificado.items(), key=lambda kv: (orden[kv[1]], kv[0])):
        lineas.append(f"[{s}] puerto {p}")
    if not clasificado:
        lineas.append("(ningún puerto abierto)")
    return lineas

print(generar_informe("srv1", {3389: "INSEGURO", 443: "OK"}))
```

A) `['Informe de srv1', '[INSEGURO] puerto 3389', '[OK] puerto 443']`
B) `['Informe de srv1', '[OK] puerto 443', '[INSEGURO] puerto 3389']`
C) `['Informe de srv1', '(ningún puerto abierto)']`
D) `['[INSEGURO] puerto 3389', '[OK] puerto 443']` sin cabecera

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> El puerto INSEGURO se lista primero por gravedad; como <code>clasificado</code> no está vacío, no se añade la línea de "ningún puerto abierto".</details>

**15.** *(Sobre el reto de la unidad)* ¿Qué ocurre al ejecutar este código?

```python
def es_objetivo_valido(host: str) -> bool:
    return host in ("127.0.0.1", "localhost") or host.startswith("10.0.20.")

def escanear(host: str, puertos: list[int]) -> list[int]:
    if not es_objetivo_valido(host):
        raise ValueError(f"objetivo no autorizado: {host}")
    return [p for p in puertos if puerto_abierto(host, p, 0.1)]

print(escanear("192.168.99.99", [80, 443]))
```

A) Escanea `192.168.99.99` normalmente y muestra los puertos abiertos
B) Lanza `ValueError` sin llegar a sondear ningún puerto
C) Devuelve una lista vacía silenciosamente
D) Se queda esperando indefinidamente

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>192.168.99.99</code> no cumple <code>es_objetivo_valido</code> (no es <code>127.0.0.1</code>, <code>localhost</code>, ni empieza por <code>10.0.20.</code>), así que <code>escanear</code> rechaza el objetivo antes de tocar ningún socket.</details>
