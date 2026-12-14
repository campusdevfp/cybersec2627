# Unidad 4 · Riesgos, bastionado y autenticación

> **Módulo:** CMO-314 · Ciberseguridad · **RA4** · **Duración:** 12 h · **Peso:** 15 % · **Herramienta:** Docker Compose (3 laboratorios)

Después de proteger datos, detectar ataques y filtrar tráfico, toca dar un paso atrás: **¿cuánto riesgo corre realmente la organización, y dónde conviene invertir?** En esta unidad lo medirás, cerrarás lo que sobra en un servidor, **demostrarás con una auditoría que ha mejorado** y reforzarás el acceso con un segundo factor. Todo se hace en contenedores, así que puedes romper y repetir sin miedo.

!!! reto "El reto de la unidad"
    **Deja un sistema inseguro en condiciones y demuéstralo.** Analiza sus riesgos, bastiónalo, comprueba con datos que ha mejorado y protege el acceso con MFA.

```mermaid
flowchart TB
    A["Activos, amenazas<br/>y vulnerabilidades"] --> B["Riesgo: matriz y ALE<br/>+ tratamiento"]
    B --> L1["LAB 1<br/>Análisis de riesgos"]
    B --> C["Bastionado<br/>y contraseñas"]
    C --> D["Auditoría:<br/>medir antes y después"]
    D --> L2["LAB 2<br/>Bastionado y auditoría"]
    D --> E["Autenticación<br/>multifactor (MFA)"]
    E --> L3["LAB 3<br/>MFA y fuerza bruta"]
    style L1 fill:#d1fae5,color:#065f46,stroke:#10b981,stroke-width:3px
    style L2 fill:#d1fae5,color:#065f46,stroke:#10b981,stroke-width:3px
    style L3 fill:#d1fae5,color:#065f46,stroke:#10b981,stroke-width:3px
    style A fill:#dbeafe,color:#1e3a8a,stroke:#3b82f6,stroke-width:2px
```

**Qué sabrás hacer al terminar:** distinguir activo, amenaza, vulnerabilidad e impacto · calcular riesgo cualitativo y cuantitativo (ALE) y elegir cómo tratarlo · aplicar medidas de bastionado a un servidor Linux y justificarlas · medir la seguridad de un sistema con Lynis, antes y después · explicar los factores de autenticación y configurar TOTP en SSH · defender un servicio de la fuerza bruta.

**Cómo se trabaja (aula invertida):** lees la sección antes de clase (cada una acaba diciendo en qué lab la vas a usar) → en clase haces el lab en parejas y resuelves sus ejercicios.

---

## 1. Riesgo: activos, amenazas, vulnerabilidades e impacto

| Concepto | Pregunta que responde | Ejemplo |
|---|---|---|
| **Activo** | ¿Qué protegemos? | Base de datos de clientes |
| **Amenaza** | ¿Qué puede pasarle? | Robo, ransomware, fallo eléctrico |
| **Vulnerabilidad** | ¿Qué lo hace posible? | Servidor sin parchear, contraseña `admin/admin` |
| **Impacto** | ¿Cuánto duele si pasa? | Coste económico, legal, reputacional |

```mermaid
flowchart LR
    Ac["Activo<br/>(qué protegemos)"] --> Ri["Riesgo"]
    Am["Amenaza<br/>(qué puede pasar)"] --> Ri
    Vu["Vulnerabilidad<br/>(qué lo permite)"] --> Ri
    Ri --> Im["Impacto<br/>(cuánto duele)"]
```

Un activo se valora por tres propiedades (**C**onfidencialidad, **I**ntegridad y **D**isponibilidad): un servidor de pruebas puede ser poco confidencial y muy prescindible, y una base de datos de clientes lo contrario.

### 1.1 Riesgo cualitativo: la matriz

Se puntúan **probabilidad** e **impacto** de 1 a 5 y se multiplican:

| Producto (P × I) | Nivel | Qué hacer |
|:---:|:---:|---|
| **15 – 25** | 🔴 ALTO | Actuar ya |
| **7 – 14** | 🟠 MEDIO | Planificar medida |
| **1 – 6** | 🟢 BAJO | Vigilar o aceptar |

*Ejemplo:* servidor crítico con exploit público → impacto 5 × probabilidad 4 = **20 → ALTO**. Una web informativa con impacto 2 y probabilidad 2 = **4 → BAJO**.

!!! warning "Lo que oculta un solo número"
    Impacto 5 × probabilidad 1 = 5 → «BAJO», igual que impacto 1 × probabilidad 5. Pero no son lo mismo: uno es raro y catastrófico, el otro frecuente e inofensivo. Por eso se acompaña de criterio y no se decide solo con el número.

### 1.2 Riesgo cuantitativo: la pérdida anual esperada (ALE)

El cualitativo es rápido pero subjetivo. El cuantitativo lo pone en **euros**:

| Sigla | Significado | Fórmula |
|---|---|---|
| **SLE** | Pérdida por un solo incidente | `valor del activo × factor de exposición` |
| **ARO** | Veces al año que se espera que ocurra | estimación (0,5 = una vez cada 2 años) |
| **ALE** | Pérdida anual esperada | `SLE × ARO` |

*Ejemplo:* servidor de 100.000 €, un incidente destruye el 30 % (SLE = 30.000 €) y se espera uno cada dos años (ARO = 0,5) → **ALE = 15.000 €/año**.

!!! analogia "Analogía"
    El ALE es como calcular cuánto te compensa un seguro: si la póliza cuesta menos que la pérdida esperada, tiene sentido pagarla.

### 1.3 Tratamiento del riesgo y salvaguardas

Calculado el riesgo, se decide qué hacer con él:

| Estrategia | Qué significa | Ejemplo |
|---|---|---|
| **Mitigar** | Aplicar un control que reduzca probabilidad o impacto | Bastionar SSH, añadir MFA |
| **Aceptar** | Documentar que es tolerable y convivir con él | Web informativa sin datos |
| **Transferir** | Pasar el riesgo a un tercero | Seguro, servicio gestionado |
| **Eliminar** | Quitar el activo o el servicio | Apagar un FTP que nadie usa |

Lo que queda después de aplicar controles es el **riesgo residual**. Y una salvaguarda solo compensa si **el ahorro supera su coste**:

`ahorro = ALE actual − ALE residual` → se implanta si `ahorro > coste anual de la salvaguarda`.

> **Lo harás en el Lab 1:** inventario de activos, matriz de riesgos con ALE y tratamiento de los tres riesgos más altos.

---

## 2. Bastionado

**Bastionar** es reducir la superficie de ataque de un sistema: que solo exista, escuche y pueda hacerse lo imprescindible. Se apoya en cuatro ideas:

| Principio | En la práctica |
|---|---|
| **Reducir superficie** | Cerrar puertos y desinstalar servicios que no se usan |
| **Mínimo privilegio** | Cada usuario y servicio, solo los permisos que necesita |
| **Configuración segura por defecto** | Cambiar contraseñas y opciones inseguras de fábrica |
| **Defensa en profundidad** | Varias capas: si una falla, otra frena |

Las medidas que aplicarás en el lab y el riesgo que reduce cada una:

| Medida | Riesgo que reduce |
|---|---|
| `PermitRootLogin no` | Ataque directo a la cuenta más poderosa |
| `PasswordAuthentication no` + claves | Adivinar contraseñas por fuerza bruta |
| `/tmp` con *sticky bit* (`1777`) | Que un usuario borre o sustituya ficheros de otro |
| Política de contraseñas (`pam_pwquality`) | Contraseñas triviales |
| Reglas de auditoría (`auditd`) sobre `/etc/passwd`, `/etc/shadow`… | Cambios sin rastro en ficheros críticos |

### 2.1 Contraseñas: qué hace fuerte a una

La fuerza se mide en **bits de entropía**: `longitud × log₂(tamaño del alfabeto)`.

| Contraseña | Alfabeto | Entropía aprox. |
|---|---|---|
| 8 letras minúsculas | 26 | 8 × 4,7 ≈ **38 bits** |
| 12 caracteres (mayús., minús., dígitos, símbolos) | ~94 | 12 × 6,55 ≈ **79 bits** |

Lo que más pesa es la **longitud**; la complejidad ayuda menos de lo que parece. Buenas prácticas: contraseñas largas y únicas, un gestor para recordarlas, no reutilizarlas entre servicios y generarlas con un generador aleatorio criptográfico, no «a ojo».

> **Lo harás en el Lab 2:** aplicar las medidas de la tabla con un script y comprobar el efecto.

---

## 3. Auditoría: medir antes y después

Bastionar sin medir es fe. La **auditoría** compara el estado real con una referencia:

| Herramienta | Qué aporta |
|---|---|
| **CIS Benchmarks** | Lista de configuraciones seguras recomendadas para cada sistema |
| **Lynis** | Audita un Linux y da un **hardening index** (0-100) y sugerencias |
| **OpenSCAP** | Evalúa el sistema contra perfiles de seguridad estandarizados (SCAP) |
| **auditd** | Registra eventos (quién tocó qué fichero) |
| **AIDE** | Detecta ficheros modificados comparando contra una base de hashes |

El método es siempre el mismo: **medir → bastionar → volver a medir → comparar**. Y se repite: un sistema bastionado hoy se desconfigura mañana con una instalación o un cambio.

!!! warning "Un 100 no existe"
    Un índice más alto no significa «seguro»: significa «mejor que antes». La auditoría señala lo que falta; decidir qué aplicar depende del riesgo (vuelve a la sección 1).

> **Lo harás en el Lab 2:** auditar con Lynis un servidor inseguro, bastionarlo y volver a auditar.

---

## 4. Autenticación y MFA

Hay tres **factores** de autenticación:

| Factor | Pregunta | Ejemplo |
|---|---|---|
| **Algo que sabes** | ¿Qué conoces? | Contraseña, PIN |
| **Algo que tienes** | ¿Qué posees? | Móvil, token físico, tarjeta |
| **Algo que eres** | ¿Qué eres? | Huella, cara |

**MFA** exige **al menos dos categorías distintas**. Contraseña + PIN son dos cosas que sabes: **no es MFA**. Y las «preguntas de seguridad» (¿nombre de tu mascota?) tampoco son un buen factor: son datos que otros pueden averiguar.

### 4.1 TOTP: el código de 6 dígitos

El código del móvil (TOTP) funciona así:

```mermaid
flowchart LR
    S["Secreto compartido<br/>(se escanea una vez)"] --> C["Cliente: secreto + hora<br/>→ código de 6 dígitos"]
    S --> V["Servidor: secreto + hora<br/>→ el mismo código"]
    C -->|"el usuario lo teclea"| V
```

Ambos calculan el código a partir del **secreto compartido** y la **hora** (ventanas de 30 s), sin comunicarse. Por eso el reloj debe estar sincronizado, y por eso **quien robe el secreto puede generar todos los códigos**.

### 4.2 Fuerza bruta y defensa

Un atacante prueba contraseñas una tras otra. Se frena con:

- **Segundo factor:** acertar la contraseña ya no basta.
- **Límite de intentos y baneo** (`fail2ban`): tras N fallos desde una IP, se bloquea un tiempo.
- **Contraseñas fuertes** (sección 2.1).

!!! warning "El MFA tiene límites"
    El TOTP no frena el *phishing en tiempo real* (el atacante te pide el código y lo usa al instante) ni protege si el secreto está en el mismo equipo que la contraseña. Los factores resistentes al phishing son las claves hardware (FIDO2) y los certificados en tarjeta.

> **Lo harás en el Lab 3:** configurar TOTP en SSH con PAM, atacarlo con fuerza bruta y ver actuar a `fail2ban`.

---

## 5. Errores frecuentes (ten esto a mano)

| Error | Causa | Solución |
|---|---|---|
| Valorar el riesgo solo por el producto P × I | Se pierde el matiz raro-pero-catastrófico | Acompañar de criterio y, si se puede, de ALE |
| Aplicar medidas sin saber qué riesgo cubren | Bastionado «de lista» | Anotar para cada medida *riesgo que reduce* y *cómo se verifica* |
| Cerrarse la puerta al bastionar | Desactivar contraseña SSH antes de instalar una clave | Probar el acceso nuevo **antes** de cerrar el viejo |
| Creer que un índice alto es «seguro» | Confundir mejora con ausencia de riesgo | Interpretar el informe, no solo el número |
| «2FA» que no lo es | Dos factores de la misma categoría | Comprobar que son **categorías** distintas |
| Guardar el secreto TOTP junto a la contraseña | Un único equipo comprometido lo da todo | Separar dónde vive cada factor |

---

## 🧪 Laboratorios en Docker (RA4)

Los tres laboratorios llevan lo anterior a **sistemas reales dentro de contenedores**: analizas riesgos, bastionas y auditas un servidor, y le añades MFA. Cada lab acaba con sus **ejercicios**. Todo vive en `labs/lab1/` … `labs/lab3/` del repositorio.

!!! info "Cuánto tiempo llevan"
    Son **tres laboratorios de unas 2 h cada uno** (6 h de las 12 h de la unidad; el resto es teoría y el proyecto). Van en orden: **riesgo → bastionado → autenticación**.

| Lab | Qué haces | Duración | Contenedores | Red |
|---|---|---|---|---|
| **1 · Riesgos** | Inventario, vulnerabilidades y matriz de riesgos de una red con servicios inseguros | ~2 h | web, BD, SSH, scanner, threat-model | `172.20.1.0/24` |
| **2 · Bastionado y auditoría** | Mides con Lynis, bastionas con un script y vuelves a medir | ~2 h | objetivo, objetivo bastionado, scanner, informes | `172.20.3.0/24` |
| **3 · MFA** | SSH con TOTP (Google Authenticator) y defensa contra fuerza bruta | ~2 h | cliente, servidor, atacante, monitor | `172.20.4.0/24` |

!!! warning "Reglas de los labs"
    Ningún contenedor usa `privileged`, ninguno monta el socket de Docker y nada toca tu máquina: todo ocurre en la red del propio lab. Las contraseñas débiles (`root:toor`, `alumno:1234`…) están **a propósito** — son el objetivo. Cada lab usa su propia red, así que puedes tenerlos levantados a la vez sin conflicto.

!!! tip "Patrón común"
    ```bash
    cd labs/labN          # carpeta del lab
    docker compose up -d --build
    docker compose exec <servicio> bash
    # ... trabajas ...
    docker compose down -v   # borra contenedores y volúmenes
    ```

---

### 🧪 Lab 1 · Análisis de riesgos y vulnerabilidades

**Objetivo:** convertir una red con servicios inseguros en una **matriz de riesgos** con medidas de tratamiento, usando lo de las secciones 1.1-1.3 (impacto × probabilidad, ALE y tratamiento).

```text title="Red del lab"
172.20.1.10  target-web     nginx con autoindex y server_tokens activos
172.20.1.11  target-db      PostgreSQL con admin/admin
172.20.1.12  target-ssh     SSH con root:toor y contraseña
172.20.1.20  scanner        tu estación de analista (nmap)
172.20.1.30  threat-model   Flask en http://localhost:3000
```

**Paso 1 · Levanta y entra al scanner**

```bash title="Terminal (dentro de labs/lab1/)"
docker compose up -d --build
docker compose exec scanner bash
```

**Paso 2 · Inventario de activos**

```bash title="Dentro del scanner"
nmap -sV -O 172.20.1.0/24
```

Anota por cada servicio: nombre, versión, puerto y criticidad en **C**onfidencialidad, **I**ntegridad y **D**isponibilidad.

**Paso 3 · Vulnerabilidades.** Al menos tres por activo (credenciales por defecto, listado de directorios, versión expuesta, root por SSH…).

**Paso 4 · Matriz de riesgos.** Para cada vulnerabilidad: `riesgo = probabilidad × impacto` (1-5) y su nivel con los umbrales de la sección 1.1. Si puedes estimar valor del activo y frecuencia, calcula también el **ALE**.

**Paso 5 · Modelo de amenazas.** Crea `threat-dragon/model.json` con un diagrama de flujo de datos básico y ábrelo en <http://localhost:3000/model>.

**Paso 6 · Tratamiento.** Para los **3 riesgos más altos** elige una medida y justifícala: *mitigar*, *aceptar*, *transferir* o *eliminar*. Aplica la regla de la sección 1.3 (ahorro > coste) para ver si la salvaguarda compensa.

**Entregables:** `inventario-activos.md`, `vulnerabilidades.md`, `model.json` y `matriz-riesgos.xlsx` (o `.csv`).

```bash
docker compose down -v
```

#### ✏️ Ejercicios del Lab 1

1. 🟢 **Clasifica.** Di si cada frase es un *activo*, una *amenaza*, una *vulnerabilidad* o un *impacto*: «PostgreSQL con usuario `admin` y clave `admin`» · «alguien accede a la base de datos de clientes» · «la base de datos de clientes» · «multa y pérdida de confianza».
2. 🟢 **Matriz.** Calcula el nivel (BAJO / MEDIO / ALTO) de estos riesgos: *BD con credenciales por defecto* (probabilidad 4, impacto 5) · *nginx que muestra su versión* (probabilidad 3, impacto 2) · *SSH con root y contraseña* (probabilidad 5, impacto 4).
3. 🟡 **ALE.** El servidor de BD vale 80.000 €, un incidente destruiría el 50 % de su valor y se espera uno cada 2 años. Calcula SLE y ALE. Una salvaguarda cuesta 6.000 €/año y deja un ALE residual de 5.000 €: ¿compensa? Razónalo con la regla de la sección 1.3.
4. 🟡 **Desempate.** Dos riesgos puntúan 12: uno con impacto 4 × probabilidad 3 y otro con impacto 3 × probabilidad 4. ¿Cuál atenderías primero y por qué? ¿Qué información extra te haría cambiar de opinión?
5. 🔴 **Tratamiento.** Para cada caso elige *mitigar*, *aceptar*, *transferir* o *eliminar* y justifícalo: (a) el servidor SSH del lab, que nadie necesita; (b) la web informativa sin datos; (c) la BD de clientes, imprescindible para el negocio.
6. 🔴 **Tu matriz, defendida.** Presenta tu matriz a un compañero, que hará de dirección: ¿qué tres riesgos financiaría y cuál dejaría sin tratar? Anota sus objeciones.

---

### 🧪 Lab 2 · Bastionado y auditoría de un servidor Linux

**Objetivo:** reducir la superficie de ataque de un servidor Linux (SSH, permisos, contraseñas, auditoría) y **demostrar con Lynis** que el bastionado mejora el índice. Pon en práctica las secciones 2 y 3: bastionar es cerrar lo que no se usa y exigir contraseñas decentes, y medir es comprobar que ha servido.

```text title="Red del lab"
172.20.3.10  audit-target     Debian inseguro a propósito
172.20.3.11  audit-hardened   igual + /harden.sh montado
172.20.3.20  scanner          lynis + openscap, guarda en el volumen reports
172.20.3.30  report-server    http://localhost:8080 sirve los informes
```

**Paso 1 · Auditoría inicial**

```bash title="Terminal (dentro de labs/lab2/)"
docker compose up -d --build
docker compose exec audit-target bash
```

```bash title="Dentro de audit-target"
apt-get update && apt-get install -y lynis
lynis audit system --quick
grep -E "hardening_index|warning|suggestion" /var/log/lynis-report.dat | head
```

Apunta el **hardening index** inicial.

**Paso 2 · Bastiona con el script**

```bash title="Dentro de audit-hardened"
cat /harden.sh         # léelo ANTES de ejecutarlo
bash /harden.sh
```

El script aplica cinco correcciones: SSH sin root, `/tmp` con sticky bit, SSH sin contraseña, política `pam_pwquality` y reglas de auditoría sobre `/etc/passwd`, `/etc/shadow`, `/etc/sudoers` y `/bin/su`.

**Paso 3 · Vuelve a auditar** `audit-hardened` (instala y ejecuta Lynis igual que en el paso 1) y compara el índice. Comprueba también a mano que `root` ya no entra por SSH y que `/tmp` tiene el sticky bit (`ls -ld /tmp`).

**Paso 4 · Publica el informe.** Copia el informe a `/reports` desde el scanner y ábrelo en <http://localhost:8080>.

**Entregable:** informe *antes / después* con el índice de Lynis y las cinco medidas justificadas.

```bash
docker compose down -v
```

#### ✏️ Ejercicios del Lab 2

1. 🟢 **Medida → riesgo.** Rellena una tabla con las cinco correcciones de `harden.sh`: *qué cambia*, *qué riesgo reduce* y *cómo lo compruebas a mano*.
2. 🟢 **El sticky bit.** Ejecuta `ls -ld /tmp` en `audit-target` y en `audit-hardened`. ¿Qué diferencia ves y qué impide el bit `t`?
3. 🟡 **Entropía.** Calcula la entropía de una contraseña de 8 letras minúsculas y la de una de 12 caracteres con mayúsculas, minúsculas, dígitos y símbolos (sección 2.1). ¿Cuántas veces más difícil es adivinar la segunda, aproximadamente?
4. 🟡 **Orden seguro.** Lee `harden.sh`: ¿qué pasa si desactivas la contraseña SSH **antes** de instalar una clave? Escribe el orden correcto y cómo comprobarías el acceso antes de cerrar la puerta.
5. 🟠 **El índice.** Anota el *hardening index* antes y después. ¿Qué sugerencias de Lynis siguen pendientes? Elige dos y decide, con criterio de riesgo (sección 1), si las aplicarías.
6. 🔴 **Tu propia medida.** Propón y aplica una medida **que no esté en el script** (desinstalar un servicio, activar actualizaciones automáticas, limitar `sudo`…). Demuestra con Lynis o con una comprobación manual que funciona y apunta qué riesgo reduce.

---

### 🧪 Lab 3 · Autenticación multifactor (TOTP) y fuerza bruta

**Objetivo:** añadir un **segundo factor** a SSH y comprobar que resiste un ataque de fuerza bruta.

```text title="Red del lab"
172.20.4.10  client        ssh + oathtool (tu "móvil")
172.20.4.20  server        SSH + PAM + google-authenticator + fail2ban
172.20.4.30  auth-server   segundo servidor igual (para comparar)
172.20.4.40  attacker      kali-rolling (hydra)
172.20.4.50  monitor       syslog-ng
```

El servidor monta este `pam.d/sshd`, que exige el código TOTP además de la contraseña:

```text title="labs/lab3/configs/pam.d/sshd"
@include common-auth
auth required pam_google_authenticator.so nullok
@include common-account
@include common-session
@include common-password
```

**Paso 1 · Levanta y arranca SSH**

```bash title="Terminal (dentro de labs/lab3/)"
docker compose up -d --build
docker compose exec server bash
```

**Paso 2 · Genera el secreto TOTP del usuario**

```bash title="Dentro de server"
su - alumno -c "google-authenticator -t -d -f -r 3 -R 30 -w 3 -q"
cat /home/alumno/.google_authenticator | head -1     # el secreto (base32)
```

**Paso 3 · Entra con contraseña + código.** Desde el cliente, calcula el código con el secreto y conéctate:

```bash title="Dentro de client"
oathtool --totp -b <SECRETO>          # código de 6 dígitos
ssh alumno@172.20.4.20                # contraseña: alumno123, luego el código
```

**Paso 4 · Ataca.** Desde el atacante, lanza fuerza bruta contra el servidor y observa qué hace fail2ban:

```bash title="Dentro de attacker"
apt-get update && apt-get install -y hydra
hydra -l alumno -P /usr/share/wordlists/rockyou.txt.gz ssh://172.20.4.20 -t 4 || true
```

```bash title="Dentro de server"
fail2ban-client status sshd
```

!!! note "Por qué `NET_ADMIN`"
    Para banear IPs, fail2ban necesita tocar `iptables`. El servicio `server` añade **solo** la capacidad `NET_ADMIN` (no `privileged`). Es el único lab que la usa.

```bash
docker compose down -v
```

#### ✏️ Ejercicios del Lab 3

1. 🟢 **¿Qué factor es?** Clasifica en *saber / tener / ser*: contraseña · código TOTP del móvil · huella · tarjeta con chip · PIN de la tarjeta. ¿«Tarjeta + PIN» es MFA? ¿Y «contraseña + PIN»?
2. 🟡 **Sin hablar.** Explica con tus palabras cómo `client` y `server` obtienen el mismo código de 6 dígitos sin comunicarse. ¿Qué pasaría si el reloj del servidor se retrasara varios minutos?
3. 🟡 **El baneo.** Con `fail2ban-client status sshd` anota cuántos intentos fallidos tolera y cuánto dura el baneo. ¿Qué IP aparece baneada y por qué es la del atacante?
4. 🟠 **Dos defensas, dos fallos.** Con una contraseña débil como `alumno123`, ¿qué evita que `hydra` entre: la contraseña, el TOTP o `fail2ban`? Responde por separado y di qué ocurriría si quitaras cada una.
5. 🟠 **Secreto en el mismo sitio.** El secreto TOTP queda en `/home/alumno/.google_authenticator`. ¿Qué ganaría un atacante que consiguiera leer ese fichero? ¿Dónde lo guardarías en la vida real?
6. 🔴 **Lo que el TOTP no frena.** Describe un ataque de *phishing en tiempo real* contra un usuario con TOTP. ¿Qué factor lo resistiría y por qué? Conecta tu respuesta con la sección 4.

---

## Autoevaluación rápida (conceptos)

<details><summary>1. ¿Qué es el ALE y cómo se calcula?</summary>La pérdida anual esperada: SLE × ARO, donde SLE = valor del activo × factor de exposición.</details>
<details><summary>2. ¿Cuándo compensa implantar una salvaguarda?</summary>Cuando el ahorro (ALE actual − ALE residual) supera su coste anual.</details>
<details><summary>3. Nombra las cuatro formas de tratar un riesgo.</summary>Mitigar, aceptar, transferir y eliminar.</details>
<details><summary>4. ¿Qué es bastionar y qué principios lo guían?</summary>Reducir la superficie de ataque: reducir superficie, mínimo privilegio, configuración segura por defecto y defensa en profundidad.</details>
<details><summary>5. ¿Qué se gana volviendo a auditar después de bastionar?</summary>Demostrar con datos que la medida funcionó y detectar lo que sigue pendiente.</details>
<details><summary>6. ¿Qué hace falta para que algo sea MFA de verdad?</summary>Al menos dos factores de <b>categorías distintas</b> (saber, tener, ser).</details>
<details><summary>7. ¿Por qué cliente y servidor generan el mismo código TOTP sin comunicarse?</summary>Ambos lo calculan a partir del secreto compartido y la hora actual.</details>

## Glosario

| Término | Definición |
|---|---|
| **SLE / ARO / ALE** | Pérdida por incidente / frecuencia anual / pérdida anual esperada. |
| **Riesgo residual** | El que queda después de aplicar controles. |
| **Bastionado** | Reducir la superficie de ataque de un sistema. |
| **Lynis** | Herramienta de auditoría de Linux que da un *hardening index*. |
| **Sticky bit** | Permiso (`t`, valor 1000) que impide borrar ficheros ajenos en un directorio compartido como `/tmp`. |
| **Entropía (contraseñas)** | Medida en bits de lo difícil que es adivinar una contraseña. |
| **MFA** | Autenticación con al menos dos factores de categorías distintas. |
| **TOTP** | Código de un solo uso basado en un secreto compartido y la hora. |
| **PAM** | Sistema de módulos que Linux usa para autenticar usuarios. |
| **fail2ban** | Servicio que banea IPs tras demasiados intentos fallidos. |

## Cómo se evalúa esta unidad (RA4)

El instrumento principal es un **test práctico**: resuelves en Python un reto parecido al de esta unidad y se corrige **solo con su batería de tests** (queda abierto, como complemento, algún ejercicio práctico).

!!! reto "La nota, sin sorpresas"
    **Nota = (tests superados ÷ total) × 10.** Se aprueba con 5.

El informe además te marca, **sin puntuar**, tres buenas prácticas: usar la técnica del RA (aquí, **validar** con `try`/`raise`), pasar `mypy` y documentar el código.

---

## Simulacro de examen tipo test

> 15 preguntas de opción múltiple. Cada una trae su propio código.

**1.** ¿Qué imprime este código?

```python
def nivel_riesgo(impacto: int, probabilidad: int) -> str:
    v = impacto * probabilidad
    return "ALTO" if v >= 15 else "MEDIO" if v >= 7 else "BAJO"

print(nivel_riesgo(3, 3))
print(nivel_riesgo(5, 1))
```

A) `ALTO` y `ALTO`
B) `MEDIO` y `BAJO`
C) `BAJO` y `MEDIO`
D) `MEDIO` y `MEDIO`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>3×3=9</code> cae en <code>[7,15)</code> → <code>MEDIO</code>. <code>5×1=5</code> cae por debajo de 7 → <code>BAJO</code>.</details>

**2.** ¿Qué imprime este código?

```python
def calcular_ale(valor: float, exposicion: float, aro: float) -> float:
    return round(valor * exposicion * aro, 2)

print(calcular_ale(valor=50000, exposicion=0.4, aro=0.25))
```

A) `5000.0`
B) `50000.0`
C) `20000.0`
D) `2000.0`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> <code>50000 × 0.4 × 0.25 = 5000.0</code>.</details>

**3.** ¿Qué ocurre al ejecutar este código?

```python
def calcular_ale(valor: float, exposicion: float, aro: float) -> float:
    if not 0 <= exposicion <= 1:
        raise ValueError(f"factor fuera de rango: {exposicion}")
    return round(valor * exposicion * aro, 2)

print(calcular_ale(1000, 2.0, 1))
```

A) Imprime `2000.0` sin problema
B) Lanza `ValueError`, porque `exposicion=2.0` está fuera de `[0,1]`
C) Imprime `1000.0`, ignorando el valor inválido
D) Lanza `TypeError`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> Un factor de exposición representa un porcentaje (0-100%), así que debe estar entre 0 y 1; la función lo valida explícitamente antes de calcular.</details>

**4.** ¿Qué imprime este código?

```python
class RiesgoInvalidoError(ValueError):
    pass

def valida_probabilidad(p: float) -> float:
    if not 0 <= p <= 1:
        raise RiesgoInvalidoError(f"fuera de rango: {p}")
    return p

try:
    valida_probabilidad(-0.1)
except ValueError as e:
    print("capturado como ValueError:", e)
```

A) No imprime nada, porque `ValueError` no captura `RiesgoInvalidoError`
B) `capturado como ValueError: fuera de rango: -0.1`
C) Lanza `RiesgoInvalidoError` sin capturarla, el programa se detiene
D) Imprime `-0.1` sin más

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>RiesgoInvalidoError</code> hereda de <code>ValueError</code>, así que un <code>except ValueError:</code> también la captura — un <code>RiesgoInvalidoError</code> <b>es</b> un <code>ValueError</code>.</details>

**5.** ¿Qué imprime este código?

```python
def procesa(valor: int):
    try:
        if valor < 0:
            raise ValueError("negativo")
        return valor * 2
    except ValueError as e:
        return f"error: {e}"

print(procesa(5))
print(procesa(-3))
```

A) `10` y `error: negativo`
B) `10` y `-6`
C) `error: negativo` y `10`
D) El programa se detiene en la segunda llamada

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> <code>procesa(5)</code> no entra en el <code>if</code>, devuelve <code>5*2=10</code>. <code>procesa(-3)</code> lanza la excepción dentro del <code>try</code>, que el propio <code>except</code> captura y convierte en un mensaje.</details>

**6.** ¿Qué imprime este código?

```python
def cumple_politica(pwd: str) -> tuple[bool, list[str]]:
    fallos = []
    if len(pwd) < 12: fallos.append("corta")
    if not any(c.isupper() for c in pwd): fallos.append("sin mayuscula")
    if not any(c.isdigit() for c in pwd): fallos.append("sin digito")
    if all(c.isalnum() for c in pwd): fallos.append("sin simbolo")
    return (not fallos, fallos)

print(cumple_politica("Elefante99"))
```

A) `(True, [])`
B) `(False, ['corta'])`
C) `(False, ['corta', 'sin simbolo'])`
D) `(False, ['sin mayuscula', 'sin digito'])`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: C.</b> <code>"Elefante99"</code> tiene 10 caracteres (menos de 12 → corta), tiene mayúscula y dígito, pero ningún símbolo (todos los caracteres son alfanuméricos).</details>

**7.** ¿Qué imprime este código?

```python
import math

def entropia(pwd: str) -> float:
    alf = 0
    if any(c.islower() for c in pwd): alf += 26
    if any(c.isupper() for c in pwd): alf += 26
    if any(c.isdigit() for c in pwd): alf += 10
    if any(not c.isalnum() for c in pwd): alf += 32
    return round(len(pwd) * math.log2(alf), 1) if alf else 0.0

e1 = entropia("password")
e2 = entropia("P4ss#w0rd")
print(e1 < e2)
```

A) `True`
B) `False`
C) `e1 == e2` siempre, porque tienen longitud parecida
D) Lanza `ValueError` con `math.log2`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> <code>"password"</code> solo usa minúsculas (alfabeto de 26); <code>"P4ss#w0rd"</code> combina mayúscula, minúscula, dígito y símbolo (alfabeto mucho más amplio) — más variedad da más bits de entropía.</details>

**8.** ¿Qué imprime este código?

```python
def es_mfa(factores: list[str]) -> bool:
    cat = set()
    for f in factores:
        if f in ("contrasena", "pin"): cat.add("saber")
        elif f in ("movil", "token", "tarjeta"): cat.add("tener")
        elif f in ("huella", "cara"): cat.add("ser")
    return len(cat) >= 2

print(es_mfa(["huella", "token", "movil"]))
```

A) `True`
B) `False`
C) Lanza `KeyError`
D) `3`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> <code>"huella"</code> aporta la categoría "ser"; <code>"token"</code> y <code>"movil"</code> aportan ambos "tener" (categoría repetida, no cuenta dos veces). En total hay 2 categorías distintas → <code>True</code>.</details>

**9.** ¿Qué ocurre al ejecutar este código?

```python
def riesgo_medio(valores: list[float]) -> float:
    if not valores:
        raise ValueError("lista vacía")
    return round(sum(valores) / len(valores), 2)

print(riesgo_medio([]))
```

A) Imprime `0.0`
B) Imprime `None`
C) Lanza `ValueError`, sin llegar a dividir
D) Lanza `ZeroDivisionError`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: C.</b> La función comprueba <code>if not valores:</code> <b>antes</b> de dividir, así que nunca llega a un <code>ZeroDivisionError</code> — falla con un mensaje claro en su lugar.</details>

**10.** ¿Qué imprime este código?

```python
def prioriza(activos: list[dict]) -> list[dict]:
    return sorted(activos, key=lambda a: a["impacto"] * a["probabilidad"], reverse=True)

activos = [{"nombre": "A", "impacto": 2, "probabilidad": 2}, {"nombre": "B", "impacto": 5, "probabilidad": 4}]
print([a["nombre"] for a in prioriza(activos)])
```

A) `['A', 'B']`
B) `['B', 'A']`
C) `['A']`
D) Lanza `TypeError`, no se puede ordenar por dos campos

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> El riesgo de <code>A</code> es <code>2×2=4</code>; el de <code>B</code> es <code>5×4=20</code>. Con <code>reverse=True</code>, el de mayor riesgo va primero.</details>

**11.** ¿Qué imprime este código?

```python
def merece_la_pena(ale_actual: float, ale_residual: float, coste_anual: float) -> bool:
    ahorro = ale_actual - ale_residual
    return ahorro > coste_anual

print(merece_la_pena(ale_actual=20000, ale_residual=5000, coste_anual=10000))
```

A) `True`
B) `False`
C) `15000`
D) Lanza una excepción, faltan validar los valores

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> El ahorro es <code>20000-5000=15000</code>, que supera el coste de <code>10000</code> — la salvaguarda compensa.</details>

**12.** ¿Qué imprime este código?

```python
class ActivoInvalidoError(ValueError):
    pass

def valida_activo(nombre: str, valor: float, prob: float) -> None:
    if not nombre.strip():
        raise ActivoInvalidoError("sin nombre")
    if valor < 0:
        raise ActivoInvalidoError("valor negativo")
    if not 0 <= prob <= 1:
        raise ActivoInvalidoError("prob fuera de rango")

try:
    valida_activo("", -50, 2.0)
except ActivoInvalidoError as e:
    print(e)
```

A) `sin nombre`
B) `valor negativo`
C) `prob fuera de rango`
D) Imprime los tres errores, uno por línea

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: A.</b> Aunque los tres campos son inválidos, la función comprueba en orden y <code>raise</code> detiene la ejecución en el <b>primer</b> fallo encontrado — nunca llega a comprobar <code>valor</code> ni <code>prob</code>.</details>

**13.** ¿Qué imprime este código?

```python
def cumple_politica(pwd: str) -> tuple[bool, list[str]]:
    fallos = []
    if len(pwd) < 12: fallos.append("corta")
    if not any(c.isupper() for c in pwd): fallos.append("sin mayuscula")
    if not any(c.isdigit() for c in pwd): fallos.append("sin digito")
    if all(c.isalnum() for c in pwd): fallos.append("sin simbolo")
    return (not fallos, fallos)

def audita(usuarios: dict[str, str]) -> dict[str, list[str]]:
    return {u: cumple_politica(pwd)[1] for u, pwd in usuarios.items()}

print(audita({"ana": "Elefante99", "bob": "1234"}))
```

A) `{'ana': [], 'bob': []}`
B) `{'ana': ['corta', 'sin simbolo'], 'bob': ['corta', 'sin mayuscula', 'sin simbolo']}`
C) `{'ana': True, 'bob': False}`
D) Lanza `KeyError`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>audita</code> se queda solo con la lista de fallos (segundo elemento de la tupla) de cada usuario, sin el booleano.</details>

**14.** *(Sobre el reto de la unidad)* ¿Qué ocurre al ejecutar este código?

```python
class RiesgoInvalidoError(ValueError):
    pass

def nivel_riesgo(impacto: int, probabilidad: int) -> str:
    if not 1 <= impacto <= 5:
        raise RiesgoInvalidoError(f"impacto fuera de [1,5]: {impacto}")
    if not 1 <= probabilidad <= 5:
        raise RiesgoInvalidoError(f"probabilidad fuera de [1,5]: {probabilidad}")
    v = impacto * probabilidad
    return "ALTO" if v >= 15 else "MEDIO" if v >= 7 else "BAJO"

print(nivel_riesgo(impacto=8, probabilidad=3))
```

A) Imprime `"ALTO"`, porque `8×3=24` es un riesgo alto
B) Lanza `RiesgoInvalidoError`, porque `impacto=8` está fuera del rango `[1,5]`
C) Imprime `"MEDIO"`
D) Trunca el impacto a 5 automáticamente

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> A diferencia de la versión sin validar, esta comprueba primero que <code>impacto</code> esté en la escala <code>[1,5]</code> y rechaza el dato sin sentido antes de calcular nada.</details>

**15.** *(Sobre el reto de la unidad)* ¿Qué imprime este código?

```python
def nivel_riesgo(impacto: int, probabilidad: int) -> str:
    v = impacto * probabilidad
    return "ALTO" if v >= 15 else "MEDIO" if v >= 7 else "BAJO"

def prioriza(activos: list[dict]) -> list[dict]:
    return sorted(activos, key=lambda a: a["impacto"] * a["probabilidad"], reverse=True)

def generar_informe(activos: list[dict]) -> list[str]:
    return [f"[{nivel_riesgo(a['impacto'], a['probabilidad'])}] {a['nombre']}" for a in prioriza(activos)]

activos = [{"nombre": "Web", "impacto": 2, "probabilidad": 2}, {"nombre": "BD", "impacto": 5, "probabilidad": 4}]
print(generar_informe(activos))
```

A) `['[BAJO] Web', '[ALTO] BD']`
B) `['[ALTO] BD', '[BAJO] Web']`
C) `['[ALTO] Web', '[BAJO] BD']`
D) `['[MEDIO] BD', '[MEDIO] Web']`

<details class="sol"><summary>Ver respuesta</summary><b>Correcta: B.</b> <code>prioriza</code> ordena primero por riesgo descendente (BD con 20 antes que Web con 4), y luego cada línea muestra su nivel: BD es ALTO (20≥15), Web es BAJO (4&lt;7).</details>
