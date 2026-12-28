import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { Presentation, PresentationFile } from '@oai/artifact-tool';

const root = 'C:/Проекты/курсовая';
const buildDir = path.join(root, '.presentation-build');
const previewDir = path.join(buildDir, 'preview');
const outputDir = path.join(root, 'presentation');
const candidatePath = path.join(buildDir, 'candidate.pptx');
const finalPath = path.join(outputDir, 'Ripple Stock — внедрение и защита.pptx');
const skillDir = 'C:/Users/Michael/.codex/plugins/cache/openai-primary-runtime/presentations/26.1110.11613/skills/presentations';
const runtimeModules = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1110-973-0_26.1110.973.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
const W = 1280;
const H = 720;
const C = { bg: '#0A0A0A', panel: '#141414', white: '#FFFFFF', muted: '#A8A8A8', line: '#353535', soft: '#D4D4D4' };
const FONT = 'Arial';
const imageNames = ['main.png', 'catalog.png', 'admin-items.png', 'admin-docs.png'];
const imageBytes = Object.fromEntries(await Promise.all(imageNames.map(async (name) => [
  name,
  new Uint8Array(await fs.readFile(path.join(root, 'screens', name))),
])));

await fs.mkdir(buildDir, { recursive: true });
await fs.mkdir(previewDir, { recursive: true });
await fs.mkdir(outputDir, { recursive: true });
try { await fs.symlink(runtimeModules, path.join(buildDir, 'node_modules'), 'junction'); } catch (error) {
  if (error.code !== 'EEXIST') throw error;
}

const deck = Presentation.create({ slideSize: { width: W, height: H } });

function addBox(slide, x, y, w, h, fill = 'none', stroke = C.line, radius = 0) {
  return slide.shapes.add({
    geometry: radius ? 'roundRect' : 'rect',
    position: { left: x, top: y, width: w, height: h },
    fill,
    line: { style: 'solid', fill: stroke, width: stroke === 'none' ? 0 : 1 },
    ...(radius ? { borderRadius: radius } : {}),
  });
}

function addText(slide, text, x, y, w, h, size = 22, color = C.white, bold = false, align = 'left') {
  const shape = slide.shapes.add({
    geometry: 'textbox',
    position: { left: x, top: y, width: w, height: h },
    fill: 'none',
    line: { style: 'solid', fill: 'none', width: 0 },
  });
  shape.text = text;
  shape.text.style = {
    typeface: FONT,
    fontSize: size,
    color,
    bold,
    alignment: align,
    verticalAlignment: 'middle',
    autoFit: 'shrinkText',
    insets: 0,
  };
  return shape;
}

function addRule(slide, x1, y, x2, color = C.line, width = 1) {
  slide.shapes.add({
    geometry: 'line',
    position: { left: x1, top: y, width: x2 - x1, height: 0 },
    fill: 'none',
    line: { style: 'solid', fill: color, width },
  });
}

function addImage(slide, filename, x, y, w, h, alt, fit = 'contain') {
  return slide.images.add({
    blob: imageBytes[filename],
    contentType: 'image/png',
    alt,
    fit,
    position: { left: x, top: y, width: w, height: h },
  });
}

function addBase(title, number) {
  const slide = deck.slides.add();
  slide.background.fill = C.bg;
  if (title) addText(slide, title, 58, 40, 1080, 54, 34, C.white, true);
  addRule(slide, 58, 675, 1222);
  addText(slide, 'RIPPLE STOCK  /  ПЛАН ВНЕДРЕНИЯ', 58, 684, 850, 18, 11, C.muted, true);
  addText(slide, String(number).padStart(2, '0'), 1180, 681, 42, 22, 13, C.muted, true, 'right');
  return slide;
}

function addCode(slide, code, x, y, w, h, size = 17) {
  addBox(slide, x, y, w, h, C.panel, C.line, 4);
  const shape = addText(slide, code, x + 20, y + 16, w - 40, h - 32, size, C.soft, false);
  shape.text.style = {
    typeface: 'Consolas', fontSize: size, color: C.soft,
    alignment: 'left', verticalAlignment: 'middle', autoFit: 'shrinkText', insets: 0,
  };
  return shape;
}

// Слайд 1 — короткий титул с реальным скриншотом сайта.
{
  const slide = addBase('', 1);
  addText(slide, 'КУРСОВОЙ ПРОЕКТ', 64, 86, 490, 28, 14, C.muted, true);
  addText(slide, 'Внедрение\nинформационной системы\nучёта товаров', 60, 142, 560, 176, 42, C.white, true);
  addText(slide, 'интернет-магазина Ripple Stock', 64, 330, 540, 42, 24, C.soft, false);
  addRule(slide, 64, 406, 540, C.line, 1);
  addText(slide, 'ПЛАН ВНЕДРЕНИЯ · 5 МИНУТ', 64, 426, 520, 32, 15, C.white, true);
  addText(slide, 'Гидирим Михаил Викторович', 64, 500, 520, 26, 17, C.muted, false);
  addImage(slide, 'main.png', 650, 78, 560, 546, 'Главная страница Ripple Stock', 'cover');
  addBox(slide, 650, 78, 560, 546, 'none', C.line, 2);
  slide.speakerNotes.text = '0:00–0:45. «Внедрение информационной системы учёта товаров интернет-магазина Ripple Stock начинается с подготовки материалов и доступов. Представим, что владелец магазина получил готовый сайт и хочет запустить его в работу. От заказчика нужны данные магазина, фотографии, описания, размеры и цены товаров, а также доступ к веб-хостингу и проекту Supabase. Я — Гидирим Михаил Викторович, студент четвёртого курса. Покажу этапы подготовки, настройки, размещения и приёмки проекта.»';
}

// Слайд 2 — показывает, что нужно разместить и какие данные нужны от заказчика.
{
  const slide = addBase('Подготовка и размещение', 2);
  addText(slide, 'Файлы сайта размещаются на выбранном веб-хостинге; база и служебные данные настраиваются отдельно.', 60, 100, 1120, 44, 19, C.muted);
  const boxes = [
    { x: 70, w: 250, title: 'Файлы проекта', detail: 'HTML · CSS · JavaScript\nизображения и страницы' },
    { x: 405, w: 245, title: 'Веб-хостинг', detail: 'публикация файлов сайта\nдомен подключается отдельно' },
    { x: 735, w: 270, title: 'Supabase', detail: 'PostgreSQL · Auth\nStorage · API · RLS' },
  ];
  boxes.forEach((item) => {
    addBox(slide, item.x, 216, item.w, 154, C.panel, C.line, 4);
    addText(slide, item.title, item.x + 22, 236, item.w - 44, 42, 25, C.white, true);
    addText(slide, item.detail, item.x + 22, 286, item.w - 44, 60, 17, C.muted);
  });
  addText(slide, '→', 335, 267, 54, 42, 30, C.soft, false, 'center');
  addText(slide, '→', 670, 267, 54, 42, 30, C.soft, false, 'center');
  addBox(slide, 70, 420, 580, 112, 'none', C.line, 4);
  addText(slide, 'От заказчика', 92, 434, 240, 28, 18, C.white, true);
  addText(slide, 'Контакты магазина · фотографии и описания товаров · категории · цены и размеры · доступ к хостингу и домену при необходимости', 92, 466, 530, 54, 16, C.muted);
  addBox(slide, 690, 420, 516, 112, 'none', C.line, 4);
  addText(slide, 'Параметры подключения', 712, 434, 450, 28, 18, C.white, true);
  addText(slide, 'В клиенте задаются URL проекта и publishable-ключ. service_role остаётся секретным и в браузер не включается.', 712, 466, 462, 54, 16, C.muted);
  slide.speakerNotes.text = '0:45–1:30. «Исходную папку сайта размещаю на выбранном хостинге, проверяю загрузку страниц, стилей, скриптов и изображений. Если нужен собственный домен, подключаю его в настройках хостинга. В js/supabase-client.js задаются URL проекта Supabase и публичный publishable-ключ. Этот ключ работает только вместе с корректными политиками RLS. service_role в клиентский проект не передаётся.»';
}

// Слайд 3 — показывает последовательность подготовки таблиц, правил и Storage.
{
  const slide = addBase('Настройка базы данных', 3);
  addText(slide, 'Сначала создаётся структура и правила; затем подключаются фотографии и исходные справочники.', 60, 99, 1150, 36, 19, C.muted);
  const blocks = [
    { x: 62, y: 176, w: 240, title: 'Справочники', body: 'product_groups\nemployees' },
    { x: 350, y: 176, w: 270, title: 'Каталог', body: 'products\nproduct_images\nleads' },
    { x: 668, y: 176, w: 250, title: 'Документы', body: 'receipts\nsales' },
    { x: 966, y: 176, w: 246, title: 'Учёт', body: 'operations\nпредставления и функции' },
  ];
  blocks.forEach((item) => {
    addBox(slide, item.x, item.y, item.w, 138, C.panel, C.line, 4);
    addText(slide, item.title, item.x + 18, item.y + 14, item.w - 36, 30, 20, C.white, true);
    addText(slide, item.body, item.x + 18, item.y + 52, item.w - 36, 70, 16, C.muted);
  });
  addText(slide, '→', 306, 224, 40, 34, 24, C.soft, false, 'center');
  addText(slide, '→', 624, 224, 40, 34, 24, C.soft, false, 'center');
  addText(slide, '→', 922, 224, 40, 34, 24, C.soft, false, 'center');
  addText(slide, 'Порядок настройки', 62, 360, 500, 34, 20, C.white, true);
  addText(slide, '1. Выполнить schema-simple.sql в SQL Editor\n2. Проверить таблицы, внешние ключи, RLS, функции и триггеры\n3. Создать бакет product-photos и проверить политики Storage\n4. Добавить стартовые группы каталога', 62, 408, 700, 150, 17, C.muted);
  addBox(slide, 820, 370, 392, 166, 'none', C.line, 4);
  addText(slide, 'Начальные параметры', 844, 388, 340, 30, 19, C.white, true);
  addText(slide, 'Схема: schema-simple.sql\nФото: product-photos\nПубличная выборка: is_published и quantity > 0', 844, 430, 340, 86, 16, C.muted);
  slide.speakerNotes.text = '1:30–2:15. «В проекте выполняю schema-simple.sql в SQL Editor Supabase. После выполнения проверяю, что созданы восемь прикладных таблиц, внешние ключи, политики RLS, представления, функции и триггеры. Проверяю бакет product-photos и политики доступа к файлам. Группы каталога добавляются как начальные данные. Так база готова принять товары и документы.»';
}

// Слайд 4 — показывает создание доступа сотруднику и загрузку стартовых товаров.
{
  const slide = addBase('Сотрудник и начальные данные', 4);
  addImage(slide, 'admin-items.png', 58, 138, 826, 455, 'Раздел товаров в административной панели Ripple Stock', 'contain');
  addBox(slide, 900, 144, 306, 444, C.panel, C.line, 4);
  addText(slide, '1. Аккаунт Auth', 924, 166, 254, 32, 19, C.white, true);
  addText(slide, 'Создать отдельную учётную запись администратора.', 924, 202, 254, 48, 15, C.muted);
  addRule(slide, 924, 274, 1182);
  addText(slide, '2. Связь сотрудника', 924, 294, 254, 30, 18, C.white, true);
  addText(slide, 'Записать Auth UID в employees.user_id и проверить доступ через RLS.', 924, 330, 254, 58, 15, C.muted);
  addRule(slide, 924, 414, 1182);
  addText(slide, '3. Заполнить каталог', 924, 434, 254, 30, 18, C.white, true);
  addText(slide, 'Загрузить фото, группу, размер и цену. Остаток появится после оформления прихода.', 924, 470, 254, 82, 15, C.muted);
  slide.speakerNotes.text = '2:15–3:00. «Для начального доступа создаётся пользователь Supabase Auth. Его UID указывается в записи employees.user_id; так база распознаёт администратора и применяет правила is_staff(). Затем в панели вводятся карточки товаров и загружаются фотографии. Количество не вводится вручную: первая партия отражается приходным документом. Заказчику передаются адрес панели и созданная учётная запись безопасным способом.»';
}

// Слайд 5 — показывает приёмочную проверку прихода, продажи и ограничения остатка.
{
  const slide = addBase('Приёмочная проверка операций', 5);
  const flow = [
    { x: 60, w: 205, title: 'INSERT sales', text: 'создаёт документ' },
    { x: 324, w: 235, title: 'trg_sale_apply', text: 'AFTER INSERT\nFOR EACH ROW' },
    { x: 618, w: 205, title: 'apply_sale()', text: 'функция PostgreSQL' },
    { x: 900, w: 280, title: 'Проверка остатка', text: 'quantity ≥ NEW.quantity' },
  ];
  flow.forEach((item) => {
    addBox(slide, item.x, 140, item.w, 106, C.panel, C.line, 4);
    addText(slide, item.title, item.x + 14, 156, item.w - 28, 32, 18, C.white, true, 'center');
    addText(slide, item.text, item.x + 14, 194, item.w - 28, 42, 15, C.muted, false, 'center');
  });
  addText(slide, '→', 270, 174, 46, 34, 25, C.soft, false, 'center');
  addText(slide, '→', 564, 174, 46, 34, 25, C.soft, false, 'center');
  addText(slide, '→', 828, 174, 46, 34, 25, C.soft, false, 'center');
  addCode(slide, 'UPDATE products\nSET quantity = quantity - NEW.quantity\nWHERE id = NEW.product_id\n  AND quantity >= NEW.quantity;', 60, 292, 535, 204, 18);
  addText(slide, 'Если остатка достаточно', 642, 294, 540, 30, 19, C.white, true);
  addText(slide, 'остаток уменьшается; в operations добавляется отрицательное движение с номером документа.', 642, 330, 540, 64, 17, C.muted);
  addText(slide, 'Если товара не хватает', 642, 414, 540, 30, 19, C.white, true);
  addText(slide, "RAISE EXCEPTION отменяет транзакцию: продажа не сохраняется, остаток остаётся прежним.", 642, 450, 540, 64, 17, C.muted);
  addText(slide, 'Триггер запускается PostgreSQL автоматически при INSERT в sales; JavaScript не вызывает его напрямую.', 60, 548, 1120, 46, 17, C.soft, true);
  slide.speakerNotes.text = '3:00–4:10. «Перед передачей провожу приёмочный сценарий на тестовом товаре. Сначала оформляю приход и проверяю, что остаток увеличился и появилась запись в operations. Затем создаю заявку и оформляю продажу. Триггер trg_sale_apply запускается PostgreSQL автоматически после INSERT в sales. apply_sale() уменьшает остаток только при наличии нужного количества и пишет отрицательное движение. Если товара не хватает, RAISE EXCEPTION отменяет всю транзакцию. Так проверяются и штатный сценарий, и обработка ошибки.»';
}

// Слайд 6 — завершает приёмку и перечисляет материалы для передачи заказчику.
{
  const slide = addBase('Проверка и передача заказчику', 6);
  addImage(slide, 'admin-docs.png', 58, 134, 788, 385, 'Раздел отчётов административной панели', 'contain');
  addText(slide, 'Что проверяется', 882, 150, 320, 32, 20, C.white, true);
  addText(slide, 'Каталог и фотографии\nВход сотрудника и права RLS\nПриход и продажа\nОтклонение продажи сверх остатка\nОтчёты по документам', 882, 192, 330, 156, 16, C.muted);
  addRule(slide, 882, 364, 1204);
  addText(slide, 'Пакет передачи', 882, 380, 320, 30, 19, C.white, true);
  addText(slide, 'Адрес сайта и админ-панели · исходные файлы · SQL-схема и миграции · отдельный доступ администратора · инструкция по наполнению', 882, 418, 330, 90, 15, C.soft);
  addText(slide, 'Проверка текущего остатка по журналу operations', 60, 526, 680, 28, 17, C.white, true);
  addCode(slide, 'SELECT p.name, p.quantity, COALESCE(SUM(o.quantity_change), 0) AS stock_log\nFROM products p LEFT JOIN operations o ON o.product_id = p.id\nGROUP BY p.id, p.name, p.quantity;', 60, 562, 1148, 88, 14);
  slide.speakerNotes.text = '4:10–5:00. «Завершаю приёмкой: проверяю каталог, фотографии, вход сотрудника, права, документы прихода и расхода, отказ при нехватке товара и работу отчётов. Запрос внизу сравнивает products.quantity с суммой движений в operations. Если учёт велся документами с начала работы, значения должны совпадать. Заказчику передаются адрес сайта и панели, исходные файлы, SQL-схема и миграции, инструкция и отдельный доступ администратора. После этого заказчик может наполнять каталог и вести учёт через интерфейс.»';
}

// Сохраняем PNG предпросмотры, чтобы проверить слайды до выдачи файла.
for (const [index, slide] of deck.slides.items.entries()) {
  const image = await deck.export({ slide, format: 'png', scale: 1 });
  await fs.writeFile(path.join(previewDir, `slide-${String(index + 1).padStart(2, '0')}.png`), new Uint8Array(await image.arrayBuffer()));
}

// Экспортируем черновик, затем запускаем финальную проверку PPTX.
const pptx = await PresentationFile.exportPptx(deck);
await pptx.save(candidatePath);
const { finalizePresentation } = await import(pathToFileURL(path.join(skillDir, 'container_tools/artifact_tool_utils.mjs')).href);
const validationPath = path.join(buildDir, 'validation-v2.json');
await finalizePresentation({
  explicitTotalSlideCount: 6,
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [],
  workspaceDir: root,
  candidatePath,
  finalPath,
  pythonExecutable: 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1110-973-0_26.1110.973.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe',
  integrityValidatorPath: path.join(skillDir, 'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath: path.join(skillDir, 'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs: ['--expected-slide-size-emu', '12192000,6858000', '--validate-heading-fit'],
  fontPolicy: { basis: 'design', families: [FONT, 'Consolas'], scriptFonts: { ea: 'Arial' } },
  verifyArtifactToolImport: true,
  receiptPath: validationPath,
});
console.log(finalPath);
