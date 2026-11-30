const fs = require('fs');
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, Header, Footer,
  AlignmentType, WidthType, BorderStyle, ShadingType, VerticalAlign, LevelFormat,
  HorizontalPositionRelativeFrom, VerticalPositionRelativeFrom, TextWrappingType, PageBreak,
  ExternalHyperlink, VerticalMergeType
} = require('docx');

const F = 'Arial';
const NAVY = '1F3864', GRAY = 'BFBFBF', LIGHT = 'D9E1F2';
const img = f => fs.readFileSync(f);

// ---------- helpers ----------
const r = (t, o = {}) => new TextRun({ text: t, font: F, size: o.size || 22, bold: o.b, italics: o.i, color: o.color, highlight: o.hl });
const ph = t => r(t, { hl: 'yellow' }); // marcador para completar
const P = (runs, o = {}) => new Paragraph({
  children: Array.isArray(runs) ? runs : [r(runs, o)],
  alignment: o.align || AlignmentType.JUSTIFIED,
  spacing: { before: o.before ?? 0, after: o.after ?? 160, line: o.line || 264 },
  indent: o.indent, keepNext: o.keepNext, keepLines: o.keepLines,
});
const H = (t) => new Paragraph({
  children: [r(t, { b: true, color: NAVY, size: 23 })],
  spacing: { before: 240, after: 120 }, keepNext: true, keepLines: true,
});
const H2 = (t) => new Paragraph({
  children: [r(t, { b: true, size: 22 })],
  spacing: { before: 160, after: 100 }, keepNext: true, keepLines: true,
});
const B = (runs, lvl = 0) => new Paragraph({
  children: Array.isArray(runs) ? runs : [r(runs)],
  numbering: { reference: 'bul', level: lvl }, alignment: AlignmentType.JUSTIFIED,
  spacing: { after: 90, line: 264 },
});
const N = (runs) => new Paragraph({
  children: Array.isArray(runs) ? runs : [r(runs)],
  numbering: { reference: 'num', level: 0 }, alignment: AlignmentType.JUSTIFIED,
  spacing: { after: 90, line: 264 },
});
const cap = t => new Paragraph({ children: [r(t, { i: true, size: 18, color: '595959' })], alignment: AlignmentType.CENTER, spacing: { before: 60, after: 200 } });

const bd = { style: BorderStyle.SINGLE, size: 4, color: GRAY };
const BORD = { top: bd, bottom: bd, left: bd, right: bd };
function cell(t, w, o = {}) {
  const runs = (Array.isArray(t) ? t : [t]).map(x => typeof x === 'string' ? r(x, { size: o.size || 17, b: o.b, color: o.color }) : x);
  return new TableCell({
    borders: BORD, width: { size: w, type: WidthType.DXA },
    shading: o.fill ? { fill: o.fill, type: ShadingType.CLEAR, color: 'auto' } : undefined,
    margins: { top: 50, bottom: 50, left: 80, right: 80 }, verticalAlign: VerticalAlign.CENTER,
    columnSpan: o.span, verticalMerge: o.vm,
    children: [new Paragraph({ children: runs, alignment: o.align || AlignmentType.LEFT, keepNext: !o.last, keepLines: true })],
  });
}
function table(widths, head, rows, o = {}) {
  const tw = widths.reduce((a, b) => a + b, 0);
  const hr = new TableRow({ tableHeader: true, cantSplit: true, children: head.map((h, i) => cell(h, widths[i], { last: false, fill: NAVY, color: 'FFFFFF', b: true, align: AlignmentType.CENTER })) });
  const br = rows.map((row, ri) => new TableRow({ cantSplit: true, children: row.map((c, i) => {
    const tot = o.total && ri === rows.length - 1;
    return cell(c, widths[i], { last: ri === rows.length - 1, fill: tot ? LIGHT : undefined, b: tot, align: (o.center || []).includes(i) ? AlignmentType.CENTER : AlignmentType.LEFT });
  }) }));
  return new Table({ width: { size: tw, type: WidthType.DXA }, columnWidths: widths, rows: [hr, ...br] });
}
const space = (a = 120) => new Paragraph({ children: [], spacing: { after: a } });

// ---------- encabezado (formato HSEQ-PG-11-F-05) ----------
const HW = [1900, 5000, 980, 2040]; // 9920 DXA
const hb = { style: BorderStyle.SINGLE, size: 6, color: '000000' };
const HB = { top: hb, bottom: hb, left: hb, right: hb };
const hc = (children, w, o = {}) => new TableCell({ borders: HB, width: { size: w, type: WidthType.DXA }, verticalAlign: VerticalAlign.CENTER, verticalMerge: o.vm, margins: { top: 30, bottom: 30, left: 60, right: 60 }, children });
const hp = (t, b = false) => new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: t, font: F, size: 21, bold: b })] });
const header = new Header({ children: [
  new Table({ width: { size: 9920, type: WidthType.DXA }, columnWidths: HW, rows: [
    new TableRow({ height: { value: 380, rule: 'atLeast' }, children: [
      hc([new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: 'png', data: img('logo.png'), transformation: { width: 111, height: 73 } })] })], HW[0], { vm: VerticalMergeType.RESTART }),
      hc([hp('COMUNICADO', true)], HW[1], { vm: VerticalMergeType.RESTART }),
      hc([hp('Código:')], HW[2]), hc([hp('HSEQ-PG-11-F-05')], HW[3]) ] }),
    new TableRow({ height: { value: 380, rule: 'atLeast' }, children: [
      hc([new Paragraph({ children: [] })], HW[0], { vm: VerticalMergeType.CONTINUE }),
      hc([new Paragraph({ children: [] })], HW[1], { vm: VerticalMergeType.CONTINUE }),
      hc([hp('Versión:')], HW[2]), hc([hp('01')], HW[3]) ] }),
    new TableRow({ height: { value: 380, rule: 'atLeast' }, children: [
      hc([new Paragraph({ children: [] })], HW[0], { vm: VerticalMergeType.CONTINUE }),
      hc([hp('Sistema Integrado de Gestión')], HW[1]),
      hc([hp('Fecha:')], HW[2]), hc([hp('24-06-2024')], HW[3]) ] }),
  ] }),
] });

// ---------- pie (franja corporativa a sangre) ----------
const footer = new Footer({ children: [ new Paragraph({ children: [ new ImageRun({
  type: 'png', data: img('footer.png'), transformation: { width: 816, height: 109 },
  floating: { horizontalPosition: { relative: HorizontalPositionRelativeFrom.PAGE, offset: 0 },
              verticalPosition: { relative: VerticalPositionRelativeFrom.PAGE, offset: (1056 - 109) * 9525 },
              wrap: { type: TextWrappingType.NONE }, behindDocument: true, allowOverlap: true } }) ] }) ] });

// ---------- datos ----------
const UE = [
  ['208/235', 'Calle 69 – Calle 72', 'K21+720 – K22+145', '913', '732', '210', '68 (63)', '1,08 m'],
  ['213/240', 'Calle 57 – Calle 60', 'K20+382 – K20+725', '247', '196', '119', '36 (31)', '1,12 m'],
  ['215/242', 'Calle 49 – Calle 53', 'K19+501 – K19+967', '296', '221', '192', '58 (49)', '1,50 m'],
  ['Total', '', '', '1.456', '1.149', '521', '162 (143)', ''],
];
const ORI = [
  ['Diseño vs diseño', '89', '12', '30', 'Ajuste del diseñador de la red de menor jerarquía.'],
  ['Proyectada vs existente que permanece', '140', '56', '100', 'Confirmar posición real con apique; ajustar cota o trazado de la red proyectada.'],
  ['Intervenida vs existente', '128', '80', '73', 'Confirmar con apique; definir secuencia constructiva y protección.'],
  ['Condición existente (dos redes que se mantienen)', '139', '68', '61', 'Documentar; atención solo si la obra las afecta.'],
  ['Red bajo nuevo pavimento / espacio público', '266', '31', '32', 'Verificar recubrimiento mínimo; profundizar o proteger.'],
  ['No concluyente (modelo sin estado)', '151', '0', '0', 'Solicitar el estado al diseñador y confirmar en campo.'],
  ['Total', '913', '247', '296', ''],
];
const ZON = [
  ['AP-0350', '235', 'K22+018', 'Occ.', 'Calle 70A – 71', 'S16-30 – S16-31', '106', '95', '1,62', 'EAAB, ETB, Enel, Movistar, Vanti'],
  ['AP-0343', '235', 'K21+960', 'Ori.', 'Calle 70A – 71', 'S16-29 – S16-30', '78', '68', '0,91', 'EAAB, ETB, Enel, Tigo, Vanti'],
  ['AP-0367', '235', 'K22+091', 'Occ.', 'Calle 71 – 71A', 'S16-33 – S16-34', '63', '52', '1,05', 'EAAB, ETB, Enel, Movistar, Tigo, Vanti'],
  ['AP-0311', '235', 'K21+718', 'Occ.', 'Calle 69 – 69B', 'S16-22 – S16-23', '55', '45', '1,02', 'EAAB, Enel, Vanti'],
  ['AP-0180', '240', 'K20+708', 'Occ.', 'Calle 59 – 60', 'S15-51 – S15-52', '42', '31', '2,19', 'EAAB, Enel, Vanti'],
  ['AP-0181', '240', 'K20+713', 'Ori.', 'Calle 59 – 60', 'S15-51 – S15-52', '27', '24', '0,83', 'EAAB, Enel, Vanti'],
  ['AP-0171', '240', 'K20+606', 'Ori.', 'Calle 58 – 59', 'S15-49', '25', '22', '1,11', 'EAAB, Enel, Vanti'],
  ['AP-0163', '240', 'K20+519', 'Occ.', 'Calle 58 – 59', 'S15-46 – S15-47', '14', '12', '1,06', 'EAAB, Enel, Vanti'],
  ['AP-0044', '242', 'K19+520', 'Ori.', 'Calle 49 – 50', 'S15-17 – S15-18', '21', '14', '1,26', 'EAAB, Enel, Vanti'],
  ['AP-0083', '242', 'K19+854', 'Occ.', 'Calle 52 – 53', 'S15-27 – S15-28', '17', '13', '1,57', 'EAAB, Enel, Vanti'],
  ['AP-0076', '242', 'K19+847', 'Ori.', 'Calle 51 – 52', 'S15-26 – S15-27', '16', '11', '0,72', 'EAAB, Enel, Vanti'],
  ['AP-0051', '242', 'K19+621', 'Occ.', 'Calle 49 – 50', 'S15-20 – S15-21', '15', '10', '2,13', 'EAAB, Enel, Vanti'],
];
const ALT = [
  ['Diseño vs diseño', 'Prevalece la red de mayor jerarquía (alcantarillado por gravedad > acueducto > gas > energía > alumbrado > telecomunicaciones); se ajusta la cota o el trazado de la otra, con revisión del diseñador.'],
  ['Proyectada o intervenida vs existente que permanece', 'Apique para confirmar posición y profundidad reales; ajuste de cota o trazado de la red proyectada, o protección de la existente durante la excavación.'],
  ['Red de gas con contacto o separación < 0,30 m (NTC 3728)', 'Excavación manual; separación mínima de 0,30 m o protección mecánica concertada con Vanti, con acompañamiento en sitio.'],
  ['Recubrimiento insuficiente bajo vía o andén', 'Verificar el recubrimiento mínimo de la norma de cada empresa bajo la nueva estructura; profundizar la red o protegerla con losa o concreto pobre.'],
  ['Condición existente', 'Registro y seguimiento; solo requiere solución si la construcción las intercepta.'],
  ['No concluyente (sin estado en el modelo)', 'Solicitar el estado del elemento al diseñador y verificarlo en el apique.'],
];

// ---------- cuerpo ----------
const body = [
  P([r('Bogotá, 26 de noviembre de 2026.', { size: 24 })], { align: AlignmentType.LEFT, after: 240 }),
  P([r('CS-', { b: true, size: 24 }), ph('0000XXX')], { align: AlignmentType.RIGHT, after: 280 }),
  P('Señores', { align: AlignmentType.LEFT, after: 0 }),
  ...['CONSORCIO CONTRATO TRANSMILENIO PLMB', 'Atn: Señor Kang Chao', 'Representante Legal', 'Carrera 15 # 52a06 Arisma Loft, oficina 301', 'dcc.administration@cctplmb.com.co']
    .map(t => P([r(t, { b: true })], { align: AlignmentType.LEFT, after: 0 })),
  P('Bogotá', { align: AlignmentType.LEFT, after: 280 }),
  new Paragraph({ tabStops: [{ type: 'left', position: 1440 }], indent: { left: 1440, hanging: 1440 }, spacing: { after: 100 }, alignment: AlignmentType.JUSTIFIED,
    children: [r('Referencia:', { b: true }), r('\tOficio CCT-ENV-COR-2026-1130 del 9 de noviembre de 2026.', { i: true })] }),
  new Paragraph({ tabStops: [{ type: 'left', position: 1440 }], indent: { left: 1440, hanging: 1440 }, spacing: { after: 240 }, alignment: AlignmentType.JUSTIFIED,
    children: [r('Asunto:', { b: true }), r('\tRespuesta a las observaciones al Informe Técnico de Interferencias de Redes de Servicios Públicos (CS-0000069) — Unidades de Ejecución 235, 240 y 242.', { i: true })] }),
  P('Respetados señores:'),
  P('En atención al oficio de la referencia, Termotécnica Coindustrial S.A.S. da respuesta a cada uno de sus numerales y presenta la información complementaria de las Unidades de Ejecución 235, 240 y 242. Esta información se elaboró a partir de la coordinación BIM del Frente de Trabajo 6 (WF6).'),
  P('Agradecemos la información remitida por el Consorcio, que fue consultada para este análisis: planos récord TAR y de redes Fase 1, inspecciones CCTV, catastro de acometidas EAAB, inventarios de redes húmedas, secas y de gas, y el enlace de consulta BIM socializado en la mesa técnica del 22 de octubre de 2026.'),

  H('Antecedente: coordinación BIM de las Unidades de Ejecución'),
  P('Termotécnica integró en un modelo federado los modelos BIM vigentes del WF6 publicados en ACC, tomando como base el NWD oficial V52 del 24 de noviembre de 2026. Sobre ese modelo se ejecutaron 22 pruebas de detección de interferencias red contra red, separadas por empresa de servicios públicos, y red contra pavimento y espacio público.'),
  P('En cada interferencia, el estado de los elementos (proyectado, existente que se mantiene, intervenido o a retirar) se tomó del parámetro de estado de los modelos. La ubicación (UE, abscisa, costado, calles y pila del viaducto) se obtuvo del plano base del WF6. Se descartaron los choques sin significado constructivo, como zanjas y rellenos, o redes que llegan a superficie. Los choques reales se agruparon en puntos de interferencia. El resumen para las tres unidades del oficio es el siguiente:'),
  table([1100, 1700, 1800, 900, 1000, 950, 1250, 1220],
    ['UE (BRT/Mixtos)', 'Tramo', 'Abscisas', 'Puntos', 'Severidad alta', 'Con red de gas', 'Zonas de apique (alta)', 'Prof. aprox. mediana'],
    UE, { total: true, center: [3, 4, 5, 6, 7] }),
  cap('Tabla 1. Interferencias por Unidad de Ejecución según el modelo federado del WF6.'),
  P('Según su origen, los puntos se distribuyen así. El origen define quién debe actuar y cómo:', { keepNext: true }),
  table([2700, 700, 700, 700, 5120], ['Origen del conflicto', 'UE 235', 'UE 240', 'UE 242', 'Tratamiento'], ORI, { total: true, center: [1, 2, 3] }),
  cap('Tabla 2. Puntos de interferencia por origen del conflicto.'),

  H('Numeral 1. Deficiencias en la información técnica y ausencia de perfiles de redes'),
  P('Acogemos la observación. Para cada punto de interferencia de las UE 235, 240 y 242 se registraron:'),
  B('Abscisa, costado, calles y pila de referencia.'),
  B('Cota del cruce (m s. n. m.) y profundidad aproximada.'),
  B('Red, empresa y estado de cada elemento.'),
  B('Diámetro y material, cuando el modelo los contiene.'),
  B('Severidad y una imagen tridimensional del cruce tomada del modelo federado.'),
  P('Esta información se entrega en el Anexo 1 por unidad de ejecución.'),
  P('Con esos datos se elaboraron los perfiles longitudinales de interferencias de cada unidad (Figuras 1 a 3). En ellos se ubica cada punto por abscisa y cota frente a la superficie aproximada de la vía, con las pilas del viaducto como referencia. Las cotas y profundidades provienen del modelo BIM: son referenciales y deben confirmarse en campo.', { keepNext: true }),
  new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, children: [new ImageRun({ type: 'png', data: img('Perfil_UE235.png'), transformation: { width: 640, height: 276 } })] }),
  cap('Figura 1. Perfil longitudinal de interferencias, UE 208/235 (Calle 69 – Calle 72).'),
  new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, children: [new ImageRun({ type: 'png', data: img('Perfil_UE240.png'), transformation: { width: 640, height: 276 } })] }),
  cap('Figura 2. Perfil longitudinal de interferencias, UE 213/240 (Calle 57 – Calle 60).'),
  new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, children: [new ImageRun({ type: 'png', data: img('Perfil_UE242.png'), transformation: { width: 640, height: 276 } })] }),
  cap('Figura 3. Perfil longitudinal de interferencias, UE 215/242 (Calle 49 – Calle 53).'),
  P('Los perfiles transversales se elaborarán en los puntos priorizados de severidad alta, con base en las cotas de terreno y de tubería que registren las carteras de levantamiento. Se incluirán en el próximo informe técnico.'),
  P([r('Las carteras de levantamiento de redes se ejecutarán en las zonas de apique priorizadas del numeral 2. Registrarán cotas de terreno y de tubería, profundidades, diámetros, materiales y características geométricas. Fecha prevista de inicio: '), ph('[completar]'), r('.')]),
  P('Sobre la información BIM compartida por el Consorcio, el análisis encontró tres limitaciones de los modelos que afectan estas unidades. Solicitamos al Consorcio su apoyo para resolverlas:', { keepNext: true }),
  B('Los modelos de telecomunicaciones (ETB, Movistar y Tigo) solo cubren el sector de la Calle 72. Por eso las UE 240 y 242 no registran interferencias con telecomunicaciones: falta el modelo, no se ha confirmado la ausencia de conflicto.'),
  B('Los modelos del sector de la Calle 72 (alcantarillado, acueducto y parte de gas) no traen el parámetro de estado. Por esta razón, 151 puntos de la UE 235 quedaron como «no concluyentes».'),
  B('El modelo de pavimento cubre únicamente el tramo IE16. En las UE 240 y 242 no fue posible evaluar el recubrimiento bajo la nueva estructura de pavimento.'),
  P('Los modelos del enlace de consulta (L1T1-1000-000-CON-ED-BIM-MO-0015, 0016 y 0017) se están cotejando con los del ACC empleados en este análisis. Las diferencias de versión se presentarán en la próxima mesa técnica.'),

  H('Numeral 2. Necesidad de ejecutar apiques e inspecciones de cámaras'),
  P('Acogemos la solicitud. Los puntos con red existente o sin estado definido, a menos de 8 m entre sí, se agruparon en zonas de apique: con un solo apique manual se verifican todos los puntos de la zona. Para las tres unidades del oficio resultan 162 zonas, de las cuales 143 tienen puntos de severidad alta. El listado completo está en el Anexo 2.'),
  P('La prioridad de ejecución es la siguiente:', { keepNext: true }),
  N([r('Zonas con red de gas en contacto o con separación menor de 0,30 m (NTC 3728). ', { b: true }), r('Requieren excavación manual y acompañamiento de Vanti.')]),
  N([r('Zonas con severidad alta entre una red proyectada o intervenida y una existente que permanece.', { b: true })]),
  N([r('Zonas con recubrimiento insuficiente bajo la nueva vía o andén.', { b: true })]),
  P('Las zonas con mayor número de puntos de severidad alta por unidad son:', { keepNext: true }),
  table([780, 480, 860, 520, 1250, 1300, 620, 560, 680, 2870],
    ['Zona', 'UE', 'Abscisa', 'Cost.', 'Entre calles', 'Pila', 'Puntos', 'Alta', 'Prof. (m)', 'Empresas a convocar'], ZON, { center: [1, 2, 3, 6, 7, 8] }),
  cap('Tabla 3. Zonas de apique priorizadas en las UE 235, 240 y 242 (profundidad aproximada según el modelo).'),
  P('En las mismas zonas se inspeccionarán las cámaras de redes secas (Enel, ETB, Movistar y Tigo) y los pozos de la EAAB. Para cada apique e inspección se registrará:'),
  B('Registro fotográfico georreferenciado.'),
  B('Cota de terreno y de la red, y profundidad medida.'),
  B('Diámetro, material y número de ductos u ocupación.'),
  B('Cartera de campo y acta firmada con la empresa de servicios públicos presente.'),
  P('Estos resultados se incorporarán al informe técnico de cada unidad y alimentarán la definición de soluciones.'),
  P([r('El cronograma de apiques e inspecciones se remitirá a más tardar el '), ph('[completar fecha]'), r('. Las actividades que excedan el alcance de la oferta comercial se tramitarán conforme a lo establecido contractualmente.')]),

  H('Numeral 3. Incorporación de las inspecciones conjuntas y soluciones verificadas en campo'),
  P('Acogemos la solicitud y compartimos el enfoque del Consorcio. El caso de la cámara de Tigo en la Calle 71 se ubica en la UE 235, entre las pilas S16-29 y S16-34. En ese sector se concentran las tres zonas de mayor criticidad de la Tabla 3 (AP-0343, AP-0350 y AP-0367), con 247 puntos de interferencia, 215 de ellos de severidad alta. Por eso proponemos iniciar allí las inspecciones conjuntas con ML1 (Coordinación de Redes Secas y Construcción) y las empresas de servicios públicos involucradas.'),
  P('Cada inspección conjunta quedará documentada en un acta con:'),
  B('Registros fotográficos.'),
  B('Levantamiento de lo encontrado.'),
  B('Restricciones no representadas en los planos.'),
  B('Alternativas evaluadas en campo y la solución acordada.'),
  P('Esos resultados se incorporarán a la matriz de interferencias y a los informes técnicos.'),
  P('Las Figuras 4 a 6 muestran, como ejemplo, el tipo de cruce que se verificará en cada unidad.', { keepNext: true }),
  new Table({ width: { size: 9920, type: WidthType.DXA }, columnWidths: [3306, 3307, 3307], rows: [ new TableRow({ cantSplit: true, children: [
    ['r235.jpg', 'Figura 4. UE 235 · 02-P00178 · K21+957 oriental, Calle 70A – 71, pila S16-29/30: alcantarillado proyectado contra ducto de energía existente.'],
    ['r240.jpg', 'Figura 5. UE 240 · 06-P00236 · K20+614 oriental, Calle 59 – 60, pila S15-49/50: válvula de acueducto existente contra ducto de energía intervenido.'],
    ['r242.jpg', 'Figura 6. UE 242 · 02-P00132 · K19+957 oriental, pila S15-30/31: pozo de alcantarillado existente contra ducto de energía proyectado.'],
  ].map(([f, t]) => new TableCell({ width: { size: 3306, type: WidthType.DXA }, borders: { top: { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' }, bottom: { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' }, left: { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' }, right: { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' } }, margins: { left: 60, right: 60 },
    children: [ new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: 'jpg', data: img(f), transformation: { width: 196, height: 196 } })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60 }, children: [r(t, { i: true, size: 16, color: '595959' })] }) ] })) }) ] }),
  space(160),
  P('Para la evaluación conjunta proponemos las siguientes alternativas preliminares de solución. Se confirmarán o ajustarán con los resultados de campo:', { keepNext: true }),
  table([3000, 6920], ['Tipo de interferencia', 'Alternativa preliminar'], ALT),
  cap('Tabla 4. Alternativas preliminares de solución por tipo de interferencia.'),

  H('Contenido de los próximos informes técnicos'),
  P('En adelante, los informes técnicos de interferencias incluirán como mínimo:', { keepNext: true }),
  B('Levantamientos y carteras de campo de las redes.'),
  B('Perfiles longitudinales y transversales.'),
  B('Resultados de apiques e inspecciones de cámaras.'),
  B('Registros fotográficos y actas de las inspecciones conjuntas con ML1.'),
  B('Para cada interferencia: análisis técnico, alternativas de solución constructiva evaluadas y responsable de su ejecución.'),
  P('Quedamos atentos a la programación de la mesa técnica para revisar estos resultados, el plan de apiques y las solicitudes sobre los modelos BIM indicadas en el numeral 1. Reiteramos nuestra disposición a coordinar con el Consorcio y con las empresas de servicios públicos las verificaciones y soluciones requeridas.'),
  space(60),
  P('Cordialmente,', { align: AlignmentType.LEFT, after: 560 }),
  P([r('LUIS ALEJANDRO ARAGON GARIBELLO', { b: true, size: 24 })], { align: AlignmentType.LEFT, after: 0 }),
  P([r('Gerente de Proyecto', { size: 24 })], { align: AlignmentType.LEFT, after: 0 }),
  P([r('TERMOTECNICA COINDUSTRIAL S.A.S', { b: true, size: 24 })], { align: AlignmentType.LEFT, after: 60 }),
  new Paragraph({ indent: { left: 720, hanging: 720 }, spacing: { after: 0 }, children: [r('Anexo:', { size: 16 }), r('\t1. Matriz_BIM_Interferencias_WF6_V03.xlsx — hojas UE 208/235, 213/240 y 215/242: puntos con ubicación, estado, imagen 3D, alternativa preliminar y perfil longitudinal.', { size: 16 })] }),
  new Paragraph({ indent: { left: 720 }, spacing: { after: 0 }, children: [r('2. Plan de apiques — hoja «Zonas de apique» de la matriz (162 zonas en las UE 235, 240 y 242).', { size: 16 })] }),
  new Paragraph({ indent: { left: 720 }, spacing: { after: 0 }, children: [r('3. WF6_Vistas_Interferencias.xml — vistas guardadas de cada punto para Navisworks.', { size: 16 })] }),
  P([r('Copia: Archivo', { size: 16 })], { align: AlignmentType.LEFT, after: 0 }),
  P([r('Aprobó: ', { size: 16 }), ph('[  ]'), r('   Revisó: ', { size: 16 }), ph('[  ]'), r('   Elaboró: ', { size: 16 }), ph('[  ]')], { align: AlignmentType.LEFT, after: 0 }),
];

const doc = new Document({
  creator: 'Termotécnica Coindustrial S.A.S.', title: 'Respuesta oficio CCT-ENV-COR-2026-1130',
  styles: { default: { document: { run: { font: F, size: 22 } } } },
  numbering: { config: [
    { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '●', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 640, hanging: 320 } }, run: { font: F, size: 16 } } }] },
    { reference: 'num', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 640, hanging: 320 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 2150, bottom: 1850, left: 1140, right: 1140, header: 560, footer: 300 } } },
    headers: { default: header }, footers: { default: footer }, children: body,
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync('Respuesta_Oficio_CCT-ENV-COR-2026-1130_UE235_240_242.docx', b); console.log('ok'); });
