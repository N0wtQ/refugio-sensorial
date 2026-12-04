# Ceuta · Frontera Sur — Treatment (Satellite Briefing)

Duración objetivo: 7:30 · Idioma: español (subtítulos en español) · Formato: 1920×1080, 24 fps

## 1. Tres estructuras candidatas

1. **Viaje de la frontera**: una cadena de zooms desde la órbita hasta el espigón del Tarajal, con una lectura por parada (valla, espigón, mar). Riesgo: se parece a un mapa animado sin tensión.
2. **Un lugar, dos fechas**: el espigón del Tarajal en mayo de 2021 y en julio de 2026, comparados en una misma vista fija con el tiempo corriendo entre ambos. Hilo conductor: la frontera física no cambia; cambia la escala de lo que la cruza.
3. **Cuenta atrás de la alerta**: estructura de hitos desde el 29 de julio hasta el 15 de agosto. Riesgo: convierte el material en dramatización, algo que el brief prohíbe.

**Elegida: la 2**, con el cierre de la 1 (la cámara vuelve a la órbita). Motivo: el estilo Satellite Briefing está hecho para "tiempo en un encuadre fijo" y "la regla de la cifra en pantalla". Es la forma más directa de mostrar el asalto sin exagerar.

## 2. Logline y arco

Una frontera de menos de dos kilómetros de costa, vista desde el satélite, muestra en dos fechas lo que las cifras no pueden decir solas: quién cruza, por dónde y con qué incertidumbre sobre lo ocurrido.

- **Planteamiento**: Ceuta en órbita, datos básicos, geografía de la frontera.
- **Nudo**: rutas y dos fechas en el mismo encuadre (mayo 2021 y julio 2026).
- **Giro**: la alerta previa del 29 de julio y las cifras divergentes por fuente.
- **Desenlace**: marco legal y humano; cierre con la cámara de vuelta a la órbita.

## 3. Benchmark

- Aprender: el ritmo analítico del estilo (un hallazgo por pantalla), el uso de la línea de medición y el zoom continuo.
- No tomar: diseños, tipografías o música de cualquier producción de referencia.

## 4. Fuentes de imagen (licencias)

- **Sentinel-2 L2A** (Copernicus, bucket público `sentinel-cogs`): reachable desde este entorno. Crédito obligatorio en pantalla: "Contains modified Copernicus Sentinel data [año]".
- Fechas: una pasada de mayo de 2021 y otra de julio/agosto de 2026, misma órbita y misma tesela cuando sea posible.
- **No disponibles desde este entorno**: Planetary Computer, USGS Landsat, NASA GIBS, Hugging Face. No hay imagen de fallback.

## 5. Plano a plano (resumen)

| # | Tiempo | Plano | Contenido |
|---|---|---|---|
| 1 | 0:00–0:40 | Órbita, zoom a Ceuta | Estrecho, contadores de población y superficie |
| 2 | 0:40–1:40 | Zoom a El Tarajal | Valla, espigón, mar; tres capas de control |
| 3 | 1:40–2:40 | Flechas de ruta | Tres rutas (Marruecos, Argelia, África subsahariana); sin grosores que representen cifras |
| 4 | 2:40–3:40 | Mayo 2021 en vista fija | Barrido de escaneo entre fechas; cifra ~10.000 con rango de fuentes |
| 5 | 3:40–4:50 | Julio 2026 en vista fija | Alerta del CNI (dos grupos, 180.000 seguidores), entrada 30–31 jul (50.000, fuente Interior), retornos (~69.500, EFE), fallecidos (18 vs. 72, con fecha y fuente), fragatas |
| 6 | 4:50–5:50 | Marco legal | Rechazo en frontera (LO 4/2015, art. 23), TEDH N.D. y N.T. (2020), tutela de menores, CETI |
| 7 | 5:50–6:50 | Impacto humano | Ciudad, centros, convivencia; sin testimonios inventados |
| 8 | 6:50–7:30 | Vuelta a la órbita | Mismo punto de partida; "la investigación sigue abierta" |

## 6. Cue map (provisional)

- Tempo: 84 BPM, sin melodía tonal; pulso sintetizado.
- Cambios de sección en los hitos de fecha: 2:40 (2021), 3:40 (2026), 4:50 (legal), 5:50 (humano).
- Escaneo entre fechas: 1,2 s de barrido, cuyo sonido sube con la velocidad.
- Silencio antes de las cifras de fallecidos (4:25) y una nota sostenida en el 4:40.

## 7. Diseño sonoro

- Telemetría: pings FM en cada línea de medición; ticks en la cuadrícula.
- Pesos: bombo, timbal, en los hitos de fecha.
- Voz: locución en español, tono analista, frases cortas.
- **Locución pendiente**: el motor de voz en línea (Microsoft edge-tts) y Hugging Face (Kokoro) no son accesibles desde este entorno. Opciones: (a) permitir el host, (b) instalar espeak-ng en el sistema, (c) grabación propia, (d) sin locución, solo subtítulos.

## 8. Subtítulos y títulos

- Banda de transcripción abajo a la izquierda, línea blanca de 2 px, fondo oscuro que se desvanece a la derecha.
- Etiquetas de cifra en la parte derecha, con fuente en cursiva bajo la cifra.
- Ninguna cifra sin fuente visible al menos 3 s.

## 9. Riesgos y pendientes

- Cifras de 72.000 y 60.000 no localizadas: fuera del guion salvo que aparezca fuente primaria.
- Hipótesis de participación de fuerzas marroquíes: solo como hipótesis policial (CENIF), nunca como conclusión.
- Plazo de desclasificación de informes del CNI (15 días desde el 27 de octubre de 2026): comprobar el estado antes de emitir.
- Población, superficie y CETI: confirmar con INE y Ministerio de Inclusión.
