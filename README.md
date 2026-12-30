# Biwenger Bot

## Estado actual: rollback del mercado (13/09/2026)

Se ha restaurado el panel del commit `5d03f1e`, confirmado por el usuario,
conservando la variación diaria oficial. El recomendador v2 queda en el código
para revisión, pero no se ejecuta desde el panel: añadía consultas de históricos
de subastas y producción empezó a devolver HTTP 429. No se ha demostrado que
sea la única causa (Streamlit puede compartir IP con otras aplicaciones).

Ante un 429 del catálogo o los históricos públicos, se pausan las consultas
públicas en todo el proceso durante al menos 10 minutos, respetando un plazo
mayor de `Retry-After`. Recargar no elimina esa pausa. Un reinicio del proceso
sí pierde este estado; no se recomienda reiniciar repetidamente. La pausa no
garantiza que el proveedor levante el límite. Se conserva el host alternativo
para errores 403/5xx, sin cambiar de host ante un 429.

## Recomendador v2 retirado del panel: diseño y auditoría

El mercado activo separa el **importe competitivo** del **límite personal**.
Normaliza la mayor oferta rival de cada subasta por el precio histórico anterior
al día del cierre y excluye las ofertas propias. Si falta ese precio o la identidad
del ofertante, omite la muestra. El precio anterior al cierre es una aproximación
al valor de referencia, no el precio exacto de salida. El análisis asume que el
tablón devuelve las ofertas perdedoras completas; no permite observar jugadores
que nunca llegaron a adjudicarse.

Los niveles conservador/equilibrado/agresivo usan cuantiles 50/65/80 con peso
decreciente (semivida de 30 días). Con 12 muestras comparables usa posición y
precio entre la mitad y el doble; si no, utiliza la liga. No son probabilidades
calibradas de victoria. Los perfiles individuales de rivales quedan pendientes.

Para reforzar plantilla combina puntos por partido y forma reciente (70/30),
regulariza hacia 3 puntos con cinco partidos y ajusta la dificultad hasta un 10%.
Compara con el efectivo disponible más débil de la posición; no optimiza el once.
No propone jugadores en duda o no disponibles. Recalcula rendimiento/precio al
importe competitivo. El límite admite un 5% extra por punto de mejora, hasta 20%.
Estos parámetros son hipótesis iniciales, no un modelo deportivo entrenado.

Para reventa usa un escenario a tres días conservando la mitad de la subida diaria
y descontando un margen del 5%; no garantiza beneficio. La reserva de saldo es
editable y el plan conjunto descuenta cada propuesta. Cuando existen ofertas
pendientes, hay que introducir y confirmar su importe reservado: su formato no
pudo verificarse porque no había ofertas en la auditoría. No se envía ninguna puja.

Validación del 13/09/2026: 165 subastas recuperadas, 150 evaluables cronológicamente.
V2 equilibrado superó la mayor oferta rival en el 64%, frente al 62% de la prima
base v1; el exceso medio sobre el rival entre las superadas fue respectivamente
12,58% y 10,06% del valor de referencia. No demuestra mayor eficiencia. La comparación
v1 no reproduce los ajustes de plantilla, tendencia ni presupuesto histórico.
Tampoco se reconstruyen puntos futuros ni rentabilidad. La clasificación por
posición utiliza el catálogo disponible al ejecutar la auditoría.

Ejecutar `python scripts/audit_market_v2.py` para repetir la auditoría de lectura
(requiere credenciales). Pruebas: `python -m unittest discover -s tests -v`.
La primera carga del mercado consulta los históricos de las subastas; se cachean
24 horas y el tablón 10 minutos. El panel cachea también 10 minutos la plantilla
propia, el mercado activo, la clasificación y las plantillas de la liga, para que
mover un filtro no repita esas lecturas. Las fotos (`/i/p/{id}.png`) y los escudos
(`/i/t/{id}.png`) los pide el navegador al CDN de Biwenger: no son llamadas a la
API de datos. El score antiguo sigue en Chollos y Cláusulas.

Asistente local de análisis para Biwenger (LaLiga Fantasy): detecta jugadores
con buena relación puntos/precio, guarda snapshots diarios de precios y los
muestra en un dashboard de Streamlit.

## Instalación

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env       # y rellena tus credenciales reales
```

`.env` nunca se sube al repo (está en `.gitignore`). Las credenciales se
cargan con `python-dotenv`, nunca hardcodeadas en el código.

## Verificar que el login funciona

```bash
python scripts/verify_login.py
```

Hace login contra `POST /api/v2/auth/login`, guarda el token en memoria y
llama a `GET /api/v2/account`. Imprime las ligas asociadas a tu cuenta (de
ahí sacarás tu `BIWENGER_LEAGUE_ID` si quieres fijarlo en `.env`).

## Descargar snapshot diario

```bash
python scripts/fetch_daily.py
```

Descarga el catálogo público de jugadores de LaLiga (sin necesidad de login)
y guarda un snapshot del día en `biwenger_data.sqlite3`. Pensado para
ejecutarse una vez al día (a mano, con cron, o con el workflow **Daily
snapshot** de GitHub Actions).

## Dashboard

```bash
streamlit run app.py
```

El panel abre en Cláusulas y solo carga la sección elegida. La versión
anterior a este rediseño queda en la etiqueta git `v1-estable` (commit de
`master` en producción). Para volver atrás sin tocar el historial de
`master`: desplegar esa etiqueta, o usar el botón Revert de la pull request
cuando ya esté fusionada.

Pestañas:
- **Catálogo LaLiga**: todos los jugadores de LaLiga, filtrable por
  posición/estado/equipo, con foto, escudo y la variación diaria oficial.
  Las tarjetas muestran foto, nombre, escudo, puesto, precio, aviso de
  estado, % de jugar y puntos esperados. El resto (explicación, rango,
  lesión) se abre al pulsar la tarjeta. Arriba, las doce mayores subidas de hoy.
  El % de jugar usa solo Biwenger: LaLiga Expert y Betora prohíben
  reutilizar sus alineaciones, así que el panel no las descarga.
- **Chollos (recomendaciones)**: ranking por el motor de `analysis/engine.py`.
- **Mi plantilla**: alineación actual, once sugerido, capitán sugerido,
  cláusulas y qué jugadores tienes en venta. El once y el capitán solo se
  proponen: no se cambia nada en Biwenger.
- **Mercado activo (liga)**: jugadores en venta ahora mismo en tu liga
  (libres del sistema o de otros usuarios), con ratio puntos/precio, y tus
  ofertas de compra pendientes.
- **Cláusulas** (`analysis/clauses.py`): jugadores de OTROS usuarios de tu
  liga cuya cláusula ya se puede pagar o se podrá en los próximos días
  (elegible). La vista de arriba no pide históricos: tarjetas y tabla con
  foto, escudo, avatar del dueño, cláusulas ejecutables ahora y las que se
  abren en 48 h, con fecha en hora de Madrid y el tiempo que falta.
  En cada tarjeta se ve la diferencia entre la cláusula y el valor actual:
  verde si la cláusula no supera el valor en más de un 10%, rojo si es
  bastante más cara. Debajo
  sigue el análisis de siempre (score, tendencia de precio y comparación
  con el mercado), y ese sí usa el histórico cacheado 24 h, solo para el
  plazo del deslizador. Sale de `owner.clause`/`owner.clauseLockedUntil`
  en la plantilla de cada usuario (mecánica "clause: steal" de tu liga).
  Filtrable por posición y por propietario actual. Incluye una segunda tabla de **arbitraje**: jugadores
  con cláusula ≤ precio de mercado actual Y precio subiendo día a día —
  clausularlos y venderlos al mercado al día siguiente deja beneficio casi
  seguro, sea o no un buen jugador (estrategia de trading, no de
  rendimiento). Una tercera tabla ordena a los jugadores que están subiendo
  de precio por una combinación de tres rankings (subida, score, descuento
  vs. mercado) en vez de por valor absoluto, para que ninguna señal domine
  solo por tener una escala más grande. Las columnas de tendencia se
  colorean en verde/rojo y muestran tanto el % como el valor en euros/día.
- **Clasificación**: posición, puntos y valor de plantilla de tu liga, con
  avatar y dos barras (valor y variación) a partir de los mismos campos.
- **Movimientos de liga**: histórico de fichajes/ventas de tu liga, con foto
  del jugador y, arriba, los clausulazos de los últimos 7 días que ya vienen
  en ese tablón. No se inventa un cupo semanal.
- **Fichajes por usuario** (`analysis/scouting.py`): qué compra/vende cada
  rival, con tendencias detectadas en texto (agresividad en subastas,
  posición favorita, si paga por encima o por debajo del precio de mercado
  actual...). Haz clic en una fila de la tabla para ver el historial
  completo de ese usuario.
- **Economía** (`analysis/economy.py` + `analysis/initial_budget.py`):
  reconstruye el saldo estimado de CADA usuario de la liga, partiendo de la
  regla real de esta liga (40.000.000 € menos el valor — al precio exacto
  del día del reparto — de la plantilla inicial de cada uno) y sumando/
  restando lo cobrado cada jornada y lo gastado/ingresado en fichajes.
  Verificado contra la cuenta real del usuario con un margen de ~600.000 €
  sobre una plantilla de ~26M€ (ver sección de más abajo). La primera carga
  tarda ~1 minuto (descarga el histórico de precios de cada jugador del
  reparto de cada usuario); luego queda cacheada 24h.

Todas las pestañas de liga usan `BIWENGER_LEAGUE_ID` de tu `.env` (si lo
dejas vacío, el cliente coge automáticamente la primera liga de tu cuenta).

## Estado de los endpoints

### Confirmados y en uso

| Endpoint | Método | Auth | Uso en el proyecto |
|---|---|---|---|
| `biwenger.as.com/api/v2/auth/login` | POST | no | `BiwengerClient.login()` |
| `biwenger.as.com/api/v2/account` | GET | sí | `BiwengerClient.get_account()` |
| `cf.biwenger.com/api/v2/competitions/la-liga/data` | GET | no | `BiwengerClient.get_competition_data()` — catálogo de jugadores + calendario |
| `biwenger.as.com/api/v2/league/{id}/board?type=transfer,market,adminTransfer,exchange,loan,loanReturn,clauseIncrement` | GET | sí | `BiwengerClient.get_league_movements()` — histórico de mercado de TODA la liga |
| `biwenger.as.com/api/v2/user?fields=*,lineup(...),players(id,owner),market,offers,-trophies` | GET | sí | `BiwengerClient.get_my_team()` — plantilla propia, alineación, cláusulas |
| `biwenger.as.com/api/v2/league?include=all&fields=*,standings,tournaments,group,settings(description)` | GET | sí | `BiwengerClient.get_league_standings()` — clasificación enriquecida |
| `biwenger.as.com/api/v2/market` | GET | sí | `BiwengerClient.get_market()` — mercado activo: jugadores en venta + tus ofertas de compra pendientes |
| `biwenger.as.com/api/v2/user/{id}?fields=*,lineup(...),players(id,owner),market,offers,-trophies` | GET | sí | `BiwengerClient.get_other_user_roster()` — plantilla de CUALQUIER usuario de la liga, no solo la tuya |
| `biwenger.as.com/api/v2/league/{id}/board?type=roundFinished` | GET | sí | `BiwengerClient.get_round_results()` — bono (dinero) que cobra cada usuario cada jornada |
| `cf.biwenger.com/api/v2/players/la-liga/{slug}?fields=prices` | GET | no | `BiwengerClient.get_player_price_history()` — histórico DIARIO de precio de un jugador, ~366 días |

**Los tres endpoints que estaban pendientes ya están confirmados y
funcionando** contra tu cuenta real (probado el 2026-08-28):

- **Mi plantilla**: no fue por prueba y error — el endpoint real
  (`GET /api/v2/user?fields=...`) lo sacó el usuario directamente de las
  DevTools del navegador mientras miraba la pestaña de su plantilla, y
  encaja con el resto de la API una vez confirmado.
- **Clasificación**: primero la encontramos por prueba y error
  (`GET /league/{id}?fields=*,standings`, ya que la ruta intuitiva
  `/league/{id}/standings` no existe — 400), pero esa versión recortaba
  cada entrada a solo `{id, name, icon, points, position}`. Después el
  usuario aportó la versión real de las DevTools:
  `GET /league?include=all&fields=*,standings,tournaments,group,settings(description)`
  — el parámetro clave que faltaba era `include=all`; sin él, Biwenger
  devuelve 200 igualmente pero con los datos de standings recortados, sin
  avisar de que faltan campos. Con `include=all` cada usuario trae también
  `lastPositions` (posiciones en las 2 últimas jornadas), `teamSize`,
  `teamValue`, `teamValueInc` (variación de valor de plantilla),
  `lastTrophy` y `positionInc`. Tampoco hace falta poner el id de liga en
  la ruta (`/league` a secas funciona igual que `/league/{id}`): las
  cabeceras X-League/X-User ya identifican la liga.
- **Mercado de liga**: la primera aproximación (`GET /league/{id}?fields=market`)
  fue un callejón sin salida — responde 200 pero con lista vacía siempre,
  no es el endpoint real (lo dejamos documentado en el docstring de
  `get_market()` para no repetir el error). El endpoint correcto, aportado
  por el usuario a partir de las DevTools, es `GET /api/v2/market`
  **top-level** (no bajo `/league/{id}`) — se apoya en las mismas cabeceras
  `X-League`/`X-User`. Devuelve `sales` (jugadores en venta, libres del
  sistema o de otros usuarios, con precio y hasta cuándo) y `offers` (tus
  pujas de compra pendientes). En tu liga había 29 jugadores en venta en el
  momento de la prueba.

**Corrección posterior importante — `type=userMovements` era el endpoint
equivocado**, y esta vez sí fue un error nuestro, no un endpoint sin
descubrir. El nombre "userMovements" sonaba a "todos los movimientos" pero
en realidad es un feed recortado a solo los eventos donde participa el
usuario logueado. El usuario encontró en las DevTools la query real que usa
la propia web para el tablón completo:
`GET /league/{id}/board?type=transfer,market,adminTransfer,exchange,loan,loanReturn,clauseIncrement`
(paginada con `offset`/`limit` normalmente). En la misma liga, esto pasó de
devolver 12 eventos (todos con el usuario logueado de por medio) a **146**
— incluyendo fichajes y subastas de TODOS los usuarios entre sí. También
hay un endpoint separado `type=clauses` que filtra solo los pagos de
cláusula, redundante con filtrar client-side por
`content[].type == "clause"` sobre el tablón completo (no lo usamos aparte).
Tipos de evento nuevos que aparecieron con la query completa:
`clauseIncrement` (la cláusula de un jugador sube sola con el tiempo, no es
una operación — se ignora en `parse_movements`) y `adminTransfer`
(movimiento forzado manualmente por un administrador de la liga, con
"admin" y "reason" en vez de "from").

Esta corrección también mejoró mucho la fiabilidad del estimador de puja
(`analysis/bidding.py`): pasamos de 1 subasta competida detectada a 56,
porque cada evento "market" agrupa varias ventas simultáneas de jugadores
libres, cada una con su propio array de pujas.

**Bug real encontrado y corregido: `get_competition_data()` podía devolver
403 tras haber usado el cliente para algo de liga.** `cf.biwenger.com`
(el catálogo público) y `biwenger.as.com` (todo lo demás) son hosts
distintos, cada uno detrás de su propio Cloudflare. Si reutilizas la misma
instancia de `BiwengerClient` para ambas cosas, la sesión ya lleva
`Authorization`/`X-League`/`X-User` de las llamadas de liga, y mandar esas
cabeceras a `cf.biwenger.com` hace que Cloudflare devuelva 403 — confirmado
reproduciéndolo con una petición manual. `get_competition_data()` ahora usa
siempre una petición nueva con solo las cabeceras públicas, nunca la sesión
autenticada. Si en el futuro vuelve a aparecer un 403 ahí, es el primer
sitio donde mirar.

**Nuevo: `GET /board?type=roundFinished`** trae, para cada usuario, cuánto
ingresa cada jornada jugada (campo `bonus`, con el desglose en `reason`:
puntos, posición en la jornada, alineación ideal, portería a cero...). Es
la base de la pestaña "Economía" — ver más abajo.

**Cabecera obligatoria no documentada**: todos los endpoints de liga
(`/board`, `/user`, `/league/{id}`) devuelven `400 "X-League and X-User
headers required"` si no se mandan las cabeceras `X-League` (id de liga) y
`X-User`. Importante: **`X-User` NO es el id global de la cuenta**
(`account.data.account.id`) — es el id de usuario **dentro de esa liga
concreta** (`account.data.leagues[i].user.id`), que Biwenger trata como una
identidad distinta por liga (de hecho el nombre de usuario puede ser
distinto del nombre de la cuenta — en pruebas, cuenta "Jose Rueda" con
usuario de liga "Lamin Gamal"). `BiwengerClient._ensure_league_context()`
resuelve esto automáticamente llamando a `/account` la primera vez.

Nota de implementación adicional descubierta al probar contra la API real:
**`cf.biwenger.com` está detrás de Cloudflare y devuelve 403 si la petición
no lleva un `User-Agent` de navegador** (el User-Agent por defecto de
`requests` es bloqueado). El cliente ya manda uno fijo en
`DEFAULT_HEADERS`. Si en el futuro cambia el bloqueo, es el primer sitio
donde mirar.

También: el campo `fitness` de cada jugador puede mezclar enteros con
`"discarded"` o `null` cuando el jugador no pudo puntuar esa jornada — el
parser (`biwenger/parse.py`) y el modelo (`Player.recent_form`) ya lo tienen
en cuenta.

## Motor de recomendación (v1)

```
score = puntos_por_millon
      + 1.5 * forma_reciente
      - 3.0 * dificultad_normalizada(-1..1)
```

- `puntos_por_millon`: puntos totales de la temporada por cada millón de
  precio. Señal principal.
- `forma_reciente`: media de puntos de las últimas jornadas jugadas.
- `dificultad_normalizada`: `(difficulty.rating - 50) / 50`, así un rival
  medio no penaliza, uno muy difícil penaliza al máximo y uno muy fácil da
  un empujón extra.

Excluye por defecto lesionados/sancionados/descartados (`analysis/engine.py`,
`AVAILABLE_STATUSES`). Es una v1 deliberadamente simple para iterar — los
pesos (`FORM_WEIGHT`, `DIFFICULTY_WEIGHT`) están para ajustarlos a ojo.

## Estimador de puja (v1) — `analysis/bidding.py`

En la pestaña "Mercado activo (liga)", cada jugador en venta trae una
recomendación de acción y de cantidad. Diferencia dos mecánicas reales de
Biwenger:

- **Venta directa de otro usuario** (precio fijo): no hay subasta, gana
  quien compra antes. Recomendación = comprar ya si el `score` es bueno, o
  evitar si no compensa.
- **Jugador libre del sistema** (subasta a ciegas, con fecha límite): la
  puja sugerida = precio de salida × prima estimada, con un +10% extra si
  te falta esa posición en tu plantilla, siempre topada a tu saldo y al
  `maximumBid` que impone Biwenger.

La "prima estimada" sale de reconstruir subastas competidas reales de tu
liga a partir del tablón completo (`BiwengerClient.BOARD_MARKET_TYPES`, que
trae **todas** las pujas de cada subasta, no solo la ganadora): `premio =
puja_ganadora / segunda_mejor_puja`. Si tu liga aún no tiene suficientes
subastas competidas registradas (`MIN_SAMPLES_FOR_TRUST = 3`), se mezcla
con un supuesto genérico del 8% en vez de fiarse de una muestra minúscula.

**Tendencia de precio** (`price_trend_pct_per_day()`): usa el histórico
diario de precio del jugador (`get_player_price_history()`) para calcular
la variación media de los últimos 7 días. Si cae con fuerza (≤ -1,5%/día)
la recomendación es directamente **evitar**, por buen ratio puntos/precio
que tenga hoy — un activo que pierde valor cada día es mala inversión
aunque hoy parezca un chollo. Caídas más suaves recortan un 5% la puja
sugerida; subidas fuertes (≥ +1%/día) añaden un 8%, porque mañana costará
más caro. La pestaña también tiene un filtro (radio) para ver solo
jugadores libres del sistema, solo de otros usuarios, o todos.

Nota sobre el alcance: la dificultad del próximo rival ya estaba incluida
en el `score` (vía `analysis/engine.py`), pero solo del **próximo**
partido — la API pública de Biwenger no expone un calendario de varias
jornadas, así que no se puede mirar más allá sin otra fuente de datos.

**Tope de prima (+12% por defecto, +20% excepcional)**: la fórmula
(prima histórica × necesidad de posición × tendencia) podía llegar a +30%
combinando bonus menores, algo que no debería ser "normal". Ahora se
recorta a +12% salvo que el jugador sea de un **equipo top-5** (por valor
total de plantilla — más estable que los puntos de las primeras
jornadas, donde salían equipos irregulares por ruido de muestra pequeña)
**y** sea **titular habitual** (aproximado como estar entre los 11 con
más puntos de su equipo; no hay dato real de "once probable" de rivales
vía API). Ver `compute_top_teams_by_value()` y `compute_likely_starters()`
en `analysis/bidding.py`.

**Tope de saldo (40% máximo por jugador)**: nunca se recomienda poner más
del 40% del saldo disponible en un único jugador (pujando o comprando
directo), para no vaciar el margen de maniobra del resto de la jornada —
comprobado: hizo que un jugador de equipo top-5 y titular (Baena, 8,2M€)
quedara en "evitar" pese a cumplir el resto de criterios, porque su precio
superaba ese tope.

**Limitación importante, no un descuido**: no se usa el saldo real de tus
rivales porque tu liga tiene la configuración `settings.balance = "hidden"`
(la fija el administrador de la liga) — ni la propia app de Biwenger se lo
muestra a nadie, no hay ningún endpoint que lo revele. El estimador lo
compensa parcialmente con el histórico real de cuánto han pujado tus
rivales en el pasado, que sí es público dentro de tu liga.

## Economía — `analysis/economy.py` + `analysis/initial_budget.py`

Reconstruye una línea temporal de ingresos y gastos por usuario, combinando
dos fuentes reales:

- **Ingresos**: `GET /board?type=roundFinished` trae, para cada jornada
  jugada, el `bonus` (dinero) que cobra cada usuario.
- **Gastos/ingresos de mercado**: las mismas compras/ventas que ya usa
  `analysis/scouting.py`.

`analysis/economy.reconstruct_balances()` parte de un **saldo inicial
conocido** y va sumando/restando cada evento hacia adelante — necesita ese
punto de partida para dar un saldo absoluto en vez de solo un flujo neto.

### De dónde sale el saldo inicial: la regla de los 40M

El usuario aportó la regla real de su liga: cada usuario empieza la
temporada con **40.000.000 €** menos el valor de los jugadores que se le
asignan en el reparto inicial. `analysis/initial_budget.py` la implementa
así:

1. **Detectar qué jugadores fueron del reparto inicial de un usuario**: los
   de su plantilla actual sin `owner.price` en `GET /user/{id}` (nunca
   comprados/vendidos por él) + los que vendió antes de su primera compra registrada
   (los tenía desde el reparto). Se cruza por `player_id`, no por nombre.
2. **La fecha del reparto** es la misma para TODA la liga — se busca entre todas
   las plantillas disponibles y se reutiliza para todos. (Bug real
   que esto corrige: al principio la recalculábamos por usuario a partir de
   su plantilla actual, y fallaba con usuarios que ya habían vendido TODOS
   sus jugadores originales — ningún jugador sin `owner.price` del que
   sacar la fecha, así que su reparto entero caía como "sin precio
   recuperable" y el saldo inicial calculado salía exactamente 40.000.000 €
   sin haber restado nada. Se detectó porque ese número era sospechosamente
   redondo.)
3. **El valor de cada jugador del reparto se calcula al precio EXACTO de
   aquel día**, no al de hoy — usando `GET /players/la-liga/{slug}?fields=prices`,
   que el usuario encontró en las DevTools y da el histórico diario de
   precio de un jugador (~366 días, formato `[fecha_AAMMDD, precio]`).

### Revisión de economía (20/09/2026)

El saldo se calcula como **40M − valor del reparto + bonus + ventas − compras − blindajes**.
Los eventos `clauseIncrement` descuentan `amount`, el dinero pagado por subir la cláusula;
no se descuenta el valor total de la nueva cláusula. Antes se omitían estos gastos.
La fecha del reparto se busca entre todas las plantillas disponibles, porque la propia
cuenta puede haber vendido ya todos sus jugadores iniciales. Una venta anterior a
la primera compra identifica un jugador del reparto aunque después se recompre.

Comprobación actualizada con datos consultados el 20/09/2026 para UnTrollConUnPlan:

| Concepto | Importe |
|---|---:|
| Saldo inicial (todos los precios recuperados) | 13.960.000 € |
| Bonus | +18.600.138 € |
| Ventas | +70.750.844 € |
| Compras | −87.750.559 € |
| Blindajes antes omitidos | −6.000.000 € |
| Saldo estimado | **9.560.423 €** |
| Saldo confirmado por el usuario, no verificado por API | 9.460.000 € |

La diferencia es de **+100.423 €**, dentro del margen de comparación de
**±200.000 €** indicado por el usuario. No se ha identificado la causa de ese
residuo y no se aplica ningún ajuste artificial para igualar los saldos.

El jugador ausente del catálogo era **Juanlu (#25396)**. Su detalle público
`GET /players/la-liga/25396?fields=id,name,slug,prices` sigue disponible:
su precio del **06/08/2026 era 880.000 €**. Ahora el cálculo consulta por ID
los históricos de jugadores ausentes del catálogo y solo acepta el precio
del día exacto del reparto. Un 404 se trata como histórico no disponible.
La referencia confirmada está fechada y no se actualiza automáticamente.

La tabla muestra cada componente, el saldo real propio y su diferencia con el modelo.
Los rivales tienen el saldo real oculto en la API. Cuando falta el reparto, se deja el
saldo estimado vacío y se muestra el flujo neto por separado. El detalle permite
revisar precios ausentes y movimientos; las series vacías no interrumpen la pestaña.

### Aplicación a toda la liga (20/09/2026)

La reconstrucción incluye también jugadores iniciales con `owner.price = 0`.
Algunos blindajes conservan esa representación explícita del precio, por lo que
comprobar solo la ausencia de `price` omitía jugadores del reparto.

La tabla prioriza **Saldo actual**: el real consultado de la cuenta propia o la
estimación de cada rival, identificado en **Tipo de saldo**. **Saldo confirmado**
conserva por separado las referencias disponibles, su fuente y fecha. No se
rellenan saldos reales desconocidos con cifras calculadas. El margen de 200.000 €
es una comparación con referencias, no un intervalo de confianza del modelo.

La auditoría `python scripts/audit_economy.py` revisó los diez usuarios activos:

| Participante | Saldo estimado | Precios ausentes |
|---|---:|---:|
| Los Chusitos | 11.243.327 € | 0 |
| Lamin Gamal | 7.686.388 € | 0 |
| Mariet | −2.624.087 € | 0 |
| Vivago | 1.672.669 € | 0 |
| Rynosuke Sato | −3.635.304 € | 0 |
| UnTrollConUnPlan | 9.560.423 € | 0 |
| Morocco's Nightmare | 2.060.969 € | 0 |
| Apareció LARATA | −8.664.627 € | 0 |
| Vinicius Jr | 1.509.400 € | 1 |
| Escuadrón 11 | 8.252.569 € | 2 |

Saldo real propio consultado: **7.236.388 €**, con una diferencia pendiente de
**450.000 €** frente a la estimación, fuera del margen. Los saldos de Vinicius Jr
y Escuadrón 11 son provisionales por los precios ausentes. El antiguo participante
“Usuario” no tiene plantilla consultable (404); se conserva solo su flujo neto.

## GitHub Actions

Está montado, en `.github/workflows/`. GitHub no cumple la hora pedida: el
cron puede arrancar varias horas tarde, y Actions no mueve la hora con el
horario de verano. Por eso cada workflow tiene dos cron en UTC (CET y CEST)
y, al empezar, mira si **la fecha de hoy en Europe/Madrid ya está reservada**
en un fichero del propio repo. El primer run escribe esa fecha, hace push y
solo entonces hace el trabajo. El otro cron del mismo día ve el marcador y
termina sin llamar a Biwenger: como mucho una ejecución real al día, para no
provocar 429. Vale cualquier hora de ese día; un umbral más temprano
volvería a saltarse los runs que GitHub suelta por la tarde.

La reserva se escribe justo antes de llamar a la API. Si el run falla antes
(por ejemplo al instalar dependencias), todavía no hay marcador y el otro
cron puede hacer el trabajo. Si falla después de reservar, ese cron ya no
reintenta: una sola llamada a Biwenger por día. Para repetirlo igualmente:
*Run workflow* (`workflow_dispatch`). El disparo manual ignora el marcador y
siempre ejecuta el trabajo. La zona del job es `Europe/Madrid`, así el día
del snapshot coincide con el del marcador.

- **Daily snapshot** (`.github/workflows/daily_fetch.yml`), orientado a las
  07:10 de Madrid. Ejecuta `scripts/fetch_daily.py`. El catálogo es público:
  este workflow no usa secrets. Si `biwenger_data.sqlite3` cambia, hace
  commit `chore: snapshot diario AAAA-MM-DD`. El marcador es
  `.github/state/daily-snapshot-date`.
- **Clause alerts** (`.github/workflows/clause_alerts.yml`), orientado a las
  09:00 de Madrid. Ejecuta `scripts/clause_alerts.py` y manda el Telegram
  cuando hay cláusulas que avisar. Secrets del repo: `BIWENGER_EMAIL`,
  `BIWENGER_PASSWORD`, `BIWENGER_LEAGUE_ID` (opcional), `TELEGRAM_BOT_TOKEN`,
  `TELEGRAM_CHAT_ID`. El marcador es `.github/state/clause-alerts-date`.

Los secrets se crean en la web de GitHub o con `gh secret set`. No van en
el código ni en el chat. Un *Run workflow* manual del 26/10 llegó a
Telegram, así que las credenciales y la salida a Biwenger desde los runners
funcionan. Si más adelante Cloudflare responde 403 a una IP de Actions, ese
día no se repite solo: tocaría lanzarlo a mano o pasar a un proxy / runner
self-hosted.
