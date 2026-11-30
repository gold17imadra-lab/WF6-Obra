# WF6 · Coordinación BIM e interferencias de redes (Metro Línea 1 Bogotá)

> Documento de traspaso de contexto (Claude.ai → Claude Code). Resume todo lo construido, decidido y pendiente hasta el **30-nov-2026**.
> Carpeta base local: `C:\Users\User\Desktop\ASCEND\WF6\INTERFERENCIAS`

---

## 1. Quién, para qué y alcance

- **Responsable / única editora:** María, residente BIM WF6 (Ascend Group para **Termotécnica Coindustrial**), proyecto Metro Línea 1 de Bogotá (PLMB), Tramo 6 (Av. Caracas), UE BRT/Mixtos 206/233 a 216/243.
- **Objetivo:** análisis de interferencias entre redes con el modelo federado de Navisworks, dashboard de seguimiento, respuesta al oficio **CCT-ENV-COR-2026-1130** y, desde el 30-nov, un análisis **redefinido para soportar un reclamo contractual** (demostrar técnicamente errores de diseño de Metro).
- **Alcance de Termotécnica:** redes húmedas (ALC, ACU), redes secas (ELM, ALP, TEL, GAS), urbanismo y pavimentos. **No** estructura (se usa solo como referencia).
- **Aviso de responsabilidad** (debe permanecer, letra pequeña al pie del dashboard): "ayuda operativa… la responsabilidad es de quien da la orden".
- Los resultados del modelo **no son diseño aprobado**: todo punto que vaya a un reclamo debe verificarse contra planos de diseño firmados (número de plano y revisión). Este material no es asesoría legal; el encuadre jurídico es del área legal.

## 2. Marco contractual y normativo

- Contrato de Concesión 163 de 2019 (EMB – Metro Línea 1 S.A.S.).
- Apéndice Técnico 13 (especificaciones de redes de servicios públicos; listado de 123 interferencias, literales A y C), AT 3 y AT 4 Anexo 10. **Pendiente conseguir el PDF completo del AT 13 y su Anexo 3.**
- Ley 1682/2013 art. 48. EPLMB-EML-E6-RGA-0001_R0: gas ≥ 0,30 m de otras redes (NTC 3728); traslados ≥ 2 m de bulbos de pilotes; no redes bajo estructuras; PE 0,60 m bajo vía / 0,50 m zona verde.
- EAAB NS-012 y Res. 0886/2021; normas Enel/RETIE y de operadores de telecomunicaciones.
- Redes matrices = TAR (EMB); redes secundarias = Concesionario (ML1).
- **Jerarquía para mover redes:** ALC gravedad > ACU > gas > energía > alumbrado > telecom (se mueve la de menor jerarquía). Gas: separación 0,30 m o protección mecánica concertada con Vanti.
- **Empresa por red:** ALC, ACU → EAAB · ELM, ALP → Enel · GAS/HID → Vanti · TEL-0001 ETB, TEL-0002 Movistar, TEL-0003 Tigo · PAV/URP → Termotécnica.

## 3. Modelos y federado

- 29 RVT vigentes en ACC (`02.SHA/04.WF5&6/00.BIM/06.WF6/04.3D_COO`), 0 desfasados. Inventario: `05_INVENTARIO/Inventario_Modelos_BIM_WF6.xlsx`.
- Un Revit por especialidad → un NWC por especialidad (exportar desde un único Revit con 29 vínculos falla por memoria). Coordenadas compartidas.
- **Configuración exportador NWC:** vista actual; convertir vinculados = Sí; coordenadas compartidas; ID, propiedades de elemento y tipo = Sí; parámetros = Todos; habitaciones, URL, CAD vinculados, dividir por niveles y texturas = No. Vista 3D con detalle Alto y toposólido/emplazamiento/masa/plantación/entorno/anotaciones apagados.
- NWC generados (24-nov): 01_EST, 02_PAV, 03_URB, 04_ALC, 05_ACU, 06_ELM, 07_ALP, 08_TEL, 09_GAS (667 MB).
- Excluidos: 0000-217-EST (error grave al abrir subproyectos), 6200-916-ELM-0007/0008 (versiones anteriores).
- **Federado de coordinación:** `02_FEDERADO/COORD/WF6_FED_COORD_V01.nwf` (NWD oficial V52 24/11/2026 + 12 NWC del ACC). Foco: red vs red.
- **Copia de trabajo para la demanda (creada 30-nov):** `WF6_FED_COORD_V02.nwf` en `02_FEDERADO\COORD`, para no tocar las pruebas que respaldan la respuesta al oficio.

### Conjuntos (Navisworks, Manage 2026, UI en español)
- `01_REDES`: `1.1_EXISTENTE`, `1.2_EXISTENTE_RETIRAR`, `1.3_EXISTENTE_MANTENER` (MAN_*), `1.4_EXISTENTE_TRASLADAR`, `1.5_PROYECTADA` (PRY_*), `1.6_INTERVENIDA_EN_SITIO` (INT_*), `1.7_SIN_ESTADO_EN_MODELO` (SE_*); por red ALC, ACU, ELM, ALP, TEL (por operador), GAS.
- `02_ESTRUCTURA` (SET_EST, SET_EST_CIM), `03_VIAS`, `04_URBANISMO`.
- Las pruebas V02 usan MAN + PRY + INT + SE; los RET no se prueban.
- **Appearance Profiler:** perfil `WF6_COLORES_REDES` (reglas por propiedad "Elemento: Nombre de archivo de origen Contiene -XXX-").

## 4. Hallazgos de calidad de los modelos (van al informe)

1. Vínculos anidados/circulares (1100-215 se vincula a su propia versión anterior; 1150-215 ↔ 1100-215; referencias a modelos no compartidos).
2. 0000-217-EST: error grave reproducible al abrir "Gestionar subproyectos".
3. 1191-916-ALC con 3 emplazamientos compartidos.
4. Subproyectos de estructura por UE as-built; no existe 1150-217.
5. PAV 2120 y URP 2220 cubren solo IE16.
6. Planos de referencia no físicos en URP-0009; masa de terreno en ACU-0018.
7. **"Fase de creación" no es confiable** entre modelos ("Projected network", "New Construction", "Nueva construcción", "None").
8. ELM: tipos sin sufijo -E/-N; ductos modelados como "Armazón estructural".
9. Modelos 541 de Calle 72 sin parámetro de estado (4.513 apariciones).
10. Ortografía inconsistente en parámetros (16 variantes: "Rebuild 100%" vs "Rebuild100%", `Diameter` vs `DIAMETER`…).
11. Zanjas y rellenos modelados como sólidos (3.190 choques descartados).
12. Red de gas: 87 % "existente sin definir".

## 5. Metodología de clash V02 (25-nov) — base de todo lo procesado

- XML exportado con el conjunto de propiedades **ESTADO** (17 propiedades: Element_status, Element Status, Element_code, Element_name, CN_NetworkPhase, Interference_number, Diameter/DIAMETER, Material…): `02_FEDERADO/WF6_FED_COORD_V01.xml` (235 MB). **28.698 choques en 22 pruebas.**
- **Estado = parámetro `Element_status-Estado_del_elemento`:** Existing-Mantener → *Existente – mantener*; Existing-Existente → *Existente – sin acción definida*; New/New-Nuevo/New-Proyectado → *Proyectada*; Rebuild xx%/Augment/Relever/Remodelar → *Existente – intervenir*; Remove → retirar; Relocate → trasladar. Respaldo: "Element Status" (NEW/EXISTING). Sin estado → "Sin estado en modelo" (origen "No concluyente").
- **Columna `origen`:** Diseño vs diseño 3.930 · Red existente bajo nuevo pavimento/andén 2.960 · Proyectada vs existente que permanece 1.819 · Condición existente 1.664 · Recubrimiento insuficiente 1.115 · Intervenida vs existente 1.060 · No concluyente 680 · Existente intervenida bajo superficie 667.
- **Clasificación:** Esperado (llega a superficie) 11.564 · Real física 5.813 · Recubrimiento insuficiente 4.770 · Descartado zanja/relleno 3.190 · Separación gas <0,30 m 2.314 · Contacto gas 998 · Revisar 49. **Reales: 13.895 choques → 4.280 puntos** (agrupación a 1 m por prueba).

### UE, abscisa, costado y calle (desde el DXF)
- Fuente: `PLano_Base.dxf` (bloque `UE_WF6` = 12 polígonos + límite; `XREF_ABS` = abscisado cada 25 m K18+960–K22+655; nomenclatura vial PAV-TI-0027). Mismo sistema de coordenadas que Navisworks.
- UE = punto en polígono (validado vs tabla oficial ±6 m). Abscisa = proyección sobre el eje; costado Occidental/Oriental; calle por etiquetas "CALLE nn" ≤150 m.
- Tabla UE BRT/Mixtos (doble numeración): 206/233 K22+550–23+016 · 207/234 K22+145–22+550 · 208/235 K21+720–22+145 · 209/236 K21+515–21+720 · 210/237 K21+205–21+515 · 211/238 K21+007–21+205 · 212/239 K20+725–21+007 · 213/240 K20+382–20+725 · 214/241 K19+967–20+382 · 215/242 K19+501–19+967 · 216/243 K18+960–19+501.

### Resultados por UE (V02)
| UE | Tramo | Choques | Puntos | Sev. alta |
|---|---|---|---|---|
| 206/233 | Cll 75 – Empalme Autopista | 594 | 217 | 427 |
| 207/234 | Cll 72–75 | 4.139 | 706 | 2.202 |
| 208/235 (oficio) | Cll 69–72 | 2.993 | 915 | 1.904 |
| 209/236 | Cll 67–69 | 1.162 | 346 | 796 |
| 210/237 | Cll 64–67 | 1.668 | 473 | 1.057 |
| 211/238 | Cll 63–64 | 1.021 | 313 | 728 |
| 212/239 | Cll 60–63 | 619 | 309 | 385 |
| 213/240 (oficio) | Cll 57–60 | 377 | 247 | 279 |
| 214/241 | Cll 53–57 | 428 | 272 | 311 |
| 215/242 (oficio) | Cll 49–53 | 566 | 296 | 351 |
| 216/243 | Cll 45–49 | 328 | 194 | 225 |

**Limitaciones de cobertura:** TEL y la prueba ELM–TEL solo existen en UE 234–235; la prueba de pavimento solo en UE 234–238. En UE 240 y 242 la ausencia de TEL/pavimento es falta de modelo, no ausencia de conflicto.

## 6. Antecedentes: informes de Termotécnica (sep-2026)

- CS-0000069 (15-sep): UE 235, 240, 242. CS-0000071 (23-sep): UE 236–239, 241, 243. Firmados por Luis Alejandro Aragón. El oficio CCT-ENV-COR-2026-1130 (9-nov) responde al CS-0000069.
- Su método fue lectura visual en planta (sin cotas ni coordenadas). Verificación BIM: **107/107 registros tienen choques reales en el mismo tramo.** Errores de abscisa detectados: UE242_P2 (~700–770 m), UE240 (hasta 243 m), UE238 ("S16-16 a S16-7"), UE239 ("K20+295").
- El modelo agrega 963 puntos de severidad alta fuera de lo reportado (178 UE 233, 517 UE 234, 186 UE 238).
- 125 pilas del viaducto extraídas del DXF (`pilas_estacion.csv`).

## 7. NUEVO CRITERIO (reunión con gerentes, 30-nov-2026)

Los gerentes piden **redefinir el análisis para demandar el contrato**: reportar solo
- **(a)** existente vs proyectada **de la misma disciplina**, y
- **(b)** proyectada vs proyectada **mezclando disciplinas**,

evitando reportar "interferencias" que no lo son o que se resuelven constructivamente.

### Pruebas a crear desde cero en Navisworks
**Grupo D-A (5 pruebas)** — existente que permanece (MAN + EXI) vs proyectada + intervenida, misma red: D01 ACU, D02 ALC, D03 ELM (energía + alumbrado), D04 GAS, D05 TEL. **Desmarcar "Elementos en el mismo archivo"** (si no, la prueba sale en cero). Excluir empalmes/conexiones.

**Grupo D-B (14 pruebas)** — proyectada vs proyectada entre disciplinas (incluir INT al inicio):
- Choque físico (10): ALC–ACU, ALC–ELM, ALC–GAS, ALC–TEL, ACU–ELM, ACU–GAS, ACU–TEL, ELM–GAS, ELM–TEL, GAS–TEL.
- Separación gas 0,30 m (4): GAS vs ALC, ACU, ELM, TEL.

Tolerancia baja (0,01 m) y filtro "solucionable en obra" aplicado **después**, documentado (así no se oculta nada).

### Pruebas de separación normativa (agregadas 30-nov, con fuente de Metro)
- **DB11–DB14 GASSEP** (GAS vs ALC/ACU/ELM/TEL, Separación 0,30 m): fuente EPLMB-EML-E6-RGA-0001_R0 (E06-4C) p. 5 y compilado L2MB "Redes de servicio" p. 13, citando NTC 3728.
- Prueba contra pilas (2 m de bulbos) **descartada 30-nov**: el análisis es solo red vs red (estructura fuera del alcance de Termotécnica).
- **Profundidad gas** (PE 0,60 m vía / 0,50 m zona verde; acero 1,2 m en cruces — E06-4C p. 5, NTC 3728 / API 1102): no es prueba de Navisworks; se calcula al reprocesar (cota lomo vs superficie PAV/URB).
- Pendientes sin cifra pública: ACU/ALC (EAAB NS-012, NS-139), ELM/ALP (norma Enel de canalizaciones), TEL (ETB/Movistar/Tigo).
- Tabla y PDFs de soporte: `07_NORMATIVA/Tabla_separaciones_minimas_WF6.md` (copia en el repo: `docs/normativa/`).

### Resultados V02 (30-nov-2026) — `06_INFORME/Matriz_BIM_WF6_COORD_V02.xlsx`
- XML: `02_FEDERADO/COORD/V02/WF6_FED_COORD_V02.xml` (27 pruebas, 13.328 choques, 13.328 imágenes). Proceso: `clash/parse2.py` → `ue2.py` → `demanda_clasif.py` → `demanda_excel.py` (trabajo en `_proc_v02/`).
- Puntos reportados (1 m por prueba): EXI-PRO 151 (Alta 18 · Media 85 · Baja 48) · PRO-PRO 415 (137 · 165 · 113) · SECUENCIA 2.151 (1.127 · 610 · 414).
- Excluidos (hoja Exclusiones, con imagen): 821 probables conexiones de diseño (tubería que llega a accesorio/cámara/pozo de la misma red; p. ej. 202 de 204 en D01_ACU) · 168 posibles empalmes · 60 duplicados de separación de gas · 3.897 duplicados de S06.
- Umbrales: 2 cm tolerancia de modelado · 5 cm penetración · 6" red rígida · 12" posible matriz · 0,30 m gas. **Aprobados por María el 30-nov-2026.**

### Anexo de secuencia constructiva (agregado 30-nov) — pruebas S
No prueban error de diseño sino **necesidad de red provisional / by-pass**: la proyectada ocupa el espacio de una red existente que se retira o traslada y sigue en servicio (costo y plazo). Tipo Estático, tolerancia 0,01 m; mismas reglas que D/DB.
- S01_ACU: RET_ACU vs ACU · S02_ALC: RET_ALC vs ALC · S03_ELM: RET_ELM + TRA_ELM vs ELM · S04_GAS: RET_GAS vs GAS · S05_TEL: RET_TEL_ETB + MOV + TIGO vs TEL.
- S06_CRUZADA: todas las RET_* + TRA_ELM vs todas las proyectadas (ALC+ACU+ELM+GAS+TEL); al reprocesar se quitan los pares de la misma disciplina (ya están en S01–S05).
- Por punto: confirmar en plano que la red se retira/traslada y que está en servicio; estimar provisional/by-pass requerido.
- **Inventario RET/TRA para verificación en campo** (30-nov): Metro debía retirar las redes RET y algunas siguen en sitio. Se arma inventario de **todos** los elementos RET_* y TRA_ELM (no solo los que chocan) desde el IFC: red, operador, diámetro, longitud, UE, abscisa, costado, calle, GUID; con columnas de campo (¿existe?, ¿en servicio?, foto, apique, fecha, responsable). Distinguir red matriz (TAR, a cargo de EMB) vs secundaria (a cargo del Concesionario), porque define a quién se le reclama.

### Niveles propuestos
- **N1 (alta defensa para reclamo):** estructuras (MANHOLE|SUMP|BOX|CÁMARA|POZO|VALVE|CS27|T13|VAULT), ALC gravedad, diámetro ≥ 0,15 m, o contacto con gas.
- **N2 (anexo, resoluble en obra):** separación gas, flexibles, penetración < 5 cm.
- Filtro base ya usado: choques reales, excluir red2 Urbanismo/Pavimento, estado1 = estado2 = Proyectada y red1 ≠ red2 (`/tmp/b_pts.pkl`, no persistente).

### Criterios abiertos (María debe decidir)
1. ¿"Existente – intervenir" cuenta como proyectada? (516 vs 695 puntos).
2. Gas < 0,30 m: ¿N1 o N2?
3. Umbrales de "solucionable en obra" (5 cm de penetración, ductos < 6").

### Ficha por punto (para el reclamo)
Modelo y versión/fecha, GUID de ambos elementos, imagen, norma incumplida, plano de diseño y revisión, casilla "confirmado en plano".

### Estado al cierre de la conversación
Se entregó el plan paso a paso a María. **Paso 0:** guardar como `WF6_FED_COORD_V02.nwf` y restablecer aspectos. **Paso 1:** captura de Conjuntos desplegados (01_REDES → 1.1, 1.3, 1.5, 1.6) para definir qué conjuntos entran en cada prueba. Siguen: Paso 2 (reglas), Paso 3 (tipo/tolerancia), Paso 4 (correr), Paso 5 (exportar XML con ESTADO y reprocesar).

## 8. Dashboard (HTML/JS hecho a mano)

- **Publicado en https://wf6-obra.pages.dev** (Cloudflare Pages, desde la carpeta `dashboard/site` de este repo; cada push a `main` lo redespliega). Es **público para los operativos de la WF6**: el link se comparte con el personal de obra y coordinación del frente WF6, con tarjeta OG para redes sociales y mensajería. Contiene geometría de redes de gas y energía, así que el link no debe difundirse fuera de los operativos de la WF6.
- Versión anterior: artefacto privado de Claude (slug `c74ede29-3aa2-4123-8cf1-3b54454083da`, versión `1795722926-3692`), reemplazado por el sitio de Cloudflare.
- Archivos: `index.html`, `app.js`, `logo.png`, `data/{wf6,planta,programacion}.json`, `data/redes/{acu,alc,ene,gas,etb,mov,tig,sem,los,meta}.json`.
- Pestañas: Interferencias, **Obra** (calendario + plano base limpio que se actualiza cada semana con la programación), **Apiques** (plano solo de apiques), Distribución (azul oscuro).
- Plano desde DXF con escala uniforme y rotación local, capas por red que se encienden/apagan (botón "Capas", clase CSS `lyx`; el renombre `mini`→`lyx` quedó **por verificar** que esté aplicado).
- Componente reutilizable `mkPlan` (PI interferencias, PO obra, PA apiques).
- Tokens de diseño de proporción áurea (espaciado 8/13/21/34/55; tipografía 15/24/39/63).
- Distribución: María envía el dashboard los **lunes 7:00 am** con la programación semanal que ella pasa a Claude. Solo María edita.
- Pruebas: Playwright + Chrome contra `python3 -m http.server 8765`.
- Fase 2 prevista: **visor IFC/3D por interferencia** (caja ~15 m alrededor del punto, color por red/estado, girar y medir). Recomendación: un IFC por especialidad (solo redes), recortado por punto a archivos livianos.

## 9. Entregables generados

| Archivo | Descripción |
|---|---|
| `Matriz_BIM_Interferencias_WF6_V02.xlsx` / `_V03.xlsx` | Resumen por UE, hojas por UE (perfil + puntos), Todos_los_puntos (4.280), Cruce_Termotecnica (107), Zonas_apique (544), Hallazgos, Metodología. *V03 existe en salidas; verificar su diferencia con V02.* |
| `Respuesta_Oficio_CCT-ENV-COR-2026-1130_UE235_240_242.docx` | Respuesta punto por punto con encabezado Termotécnica HSEQ-PG-11-F-05. Cifras: UE 235 913 pts/732 alta/210 gas/68 zonas · UE 240 247/196/119/36 · UE 242 296/221/192/58 · total 1.456 pts, 162 zonas (143 alta). |
| `WF6_Cortes_Oficio_1130.xml` | 24 vistas de corte para Navisworks (12 zonas AP-0350, 0343, 0367, 0311, 0180, 0181, 0171, 0163, 0044, 0083, 0076, 0051; losa T=1,2 m × 50 m y franja L=8 m × 70 m). |
| `WF6_Vistas_Interferencias.xml`, `_PIES.xml` | Vistas guardadas por interferencia. |
| `Plantilla_Programacion_Semanal_WF6.xlsx` | Columnas: Fecha*, Día, Hora inicio, Hora fin, UE*, Abscisa inicio*, Abscisa fin*, Costado*, Calle/referencia, Especialidad*, Actividad*, Frente/cuadrilla, Responsable*, Estado, Observaciones. |
| Perfiles `Perfil_UE{235,240,242}.png` | Perfiles longitudinales (referenciales). |
| Borrador de correo al equipo | Resumen por UE, cómo usar Excel y dashboard, solicitud de ayuda a residentes y topografía. |
| Scripts `.bat/.ps1` | Extraer imágenes por punto y comprimir por UE. |

## 10. Código y datos (qué hace cada cosa)

Directorios de trabajo en el sandbox de Claude.ai (hay que copiarlos a la carpeta local):

- `clash/` — `parse2.py` (XML→pkl), `classify2.py` (clasificación), `geo.py`/`ue2.py` (UE, abscisa, costado, calle), `enrich.py`, `excel3.py` (Matriz), `perfiles*.py`, `cruce.py`/`termo.py` (cruce con informes de Termotécnica), `cortes.py` (XML de cortes), `dashdata.py`/`dashgeo2.py` (datos del dashboard), `htmlmap.py`, `prog.py`/`prog_update.py` (programación). Datos: `clashes_v02_ue.pkl` (28.698 choques; columnas estado1/2, red1/2, clasificacion, origen, dist, punto, UE_BRT, elemento1/2, diametro_m1/2), `WF6_clashes_V02_clasificado.csv`, `UE_BRT_MIXTOS_WF6.csv`, `pilas_estacion.csv`, `calles_estacion.csv`, `centerline.npy`.
- `plan/` — `explode.py`/`build.py` (DXF → `planta.json`), `fed_explode.py`/`fed2.py`/`fed_build.py` (federado DXF → `redes/*.json`; regex de estado en `fed_build.py`).
- `dashboard/site/` — el dashboard publicado en https://wf6-obra.pages.dev.
- `ofi/build/` — `oficio.js` (docx-js) que genera la respuesta Word.

**Dependencias:** Python (pandas, numpy, ezdxf, openpyxl, matplotlib), Node (docx), LibreOffice/pandoc para verificar Word, Playwright para probar el dashboard.

## 11. Problemas conocidos y soluciones

- Botón "Capas" sin respuesta → clase `mini` chocaba con la grilla de fotos; renombrada a `lyx`.
- Errores JS tras ediciones grandes por orden de declaración (shades/EVC/cuF) → mantener declaraciones al inicio; usar respaldo.
- Servidor local muriendo entre turnos → relanzar `http.server 8765` en el mismo comando.
- Navisworks: casilla "Resaltar todos los conflictos" inestable (un clic no registra); pestañas de cinta solo abren con mover-ratón + clic; segunda ventana "Sin título" al abrir.
- Export HTML `CORTES_OFICIO_1130` en `02_FEDERADO\COORD` quedó con estado desconocido.

## 12. Pendientes consolidados

1. Ejecutar los Pasos 0–5 de las pruebas D-A / D-B y exportar XML con ESTADO.
2. Resolver los 3 criterios abiertos (sección 7).
3. Reclasificar, descartar empalmes y armar ficha por punto; reconstruir matriz y dashboard (N1 vs anexo N2).
4. Recibir IFC y construir el visor 3D por interferencia.
5. Verificar en el dashboard: renombre `lyx` y última publicación (push a `main` → Cloudflare Pages).
6. Revisar los 3 NWD enviados por CCT con el oficio (L1T1-1000-000-CON-ED-BIM-MO-0015/0016/0017) y compararlos con este análisis.
7. Conseguir AT 13 completo; anotar contacto BIM de la EMB que validó el criterio existente/proyectada.
8. Opcional: sustituir perfiles del Word por cortes de sección con imágenes de Navisworks (fondo blanco).
9. Placeholders pendientes en correo y carta; actualizar bitácoras del Project con la nueva metodología (§7).

## 13. Notas para trabajar en Claude Code / Git

- **Idioma:** Español para entregables y comunicación; nombres técnicos tal cual aparecen en Navisworks/Revit.
- **No versionar** (añadir a `.gitignore`): `*.rvt`, `*.nwc`, `*.nwd`, `*.nwf`, `*.xml` pesados (el de 235 MB), `*.pkl`, `*.npy`, `*.dwg`, `*.dxf` grandes, carpetas `01_RVT`, `02_FEDERADO/NWC`, `04_IMAGENES`. Considerar Git LFS si se quieren los DXF.
- **Sí versionar:** scripts `.py`/`.js`, `dash/site` sin datos sensibles, plantillas, este README, bitácoras y metodología.
- **Datos sensibles:** el dashboard y los JSON de `redes/` contienen trazado de gas y energía. El repositorio y el dashboard son **públicos para los operativos de la WF6**; compartir el link solo dentro de ese equipo.
- Estructura sugerida del repo:
```
INTERFERENCIAS/
├─ README.md
├─ docs/            (bitácoras, metodología, criterios)
├─ clash/           (scripts de parseo, clasificación, matriz)
├─ plan/            (DXF → JSON)
├─ dashboard/site/  (index.html, app.js, data/)
├─ oficio/          (oficio.js y plantilla)
├─ navisworks/      (XML de vistas/cortes, perfiles)
└─ data/            (ignorado: pkl, csv grandes, XML clash)
```
- Reglas de oro del análisis: no inventar cifras; todo punto con trazabilidad (modelo, versión, GUID); lo modelado no es diseño aprobado hasta contrastarlo con plano firmado.
