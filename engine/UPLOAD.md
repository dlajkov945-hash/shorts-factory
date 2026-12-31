# Загрузка в YouTube Studio через встроенный браузер Мака (Claude_Browser)

Проверено 11.11.2026. Канал UClKCN5Qn0VD62zDcblwy21g. Часовой пояс в Studio GMT+5.

1. Ролик должен лежать в репо `videos/<file>.mp4` и быть запушен (raw.githubusercontent.com отдаёт с CORS).
2. `Claude_Browser__navigate` → `https://studio.youtube.com/channel/UClKCN5Qn0VD62zDcblwy21g/videos/upload?d=ud`, подождать 3 с.
   Если видно страницу входа Google: НЕ вводить пароль, пуш Диме «YouTube просит войти, открой Мак и войди в аккаунт».
3. Передать файл перетаскиванием (событие change на input НЕ работает, работает drop):
```js
const b = await (await fetch('https://raw.githubusercontent.com/dlajkov945-hash/shorts-factory/main/videos/FILE.mp4')).blob();
const f = new File([b], 'FILE.mp4', {type:'video/mp4'}); const dt = new DataTransfer(); dt.items.add(f);
const tgt = document.querySelector('ytcp-uploads-dialog');
for (const t of ['dragenter','dragover','drop']) tgt.dispatchEvent(new DragEvent(t,{bubbles:true,cancelable:true,dataTransfer:dt}));
```
4. Название и описание:
```js
const setBox=(el,txt)=>{el.focus();document.execCommand('selectAll',false,null);document.execCommand('insertText',false,txt);el.dispatchEvent(new Event('input',{bubbles:true}));};
const [t,d]=[...document.querySelectorAll('ytcp-uploads-dialog #textbox[contenteditable=true]')];
setBox(t,'НАЗВАНИЕ'); setBox(d,'ОПИСАНИЕ');
```
5. Не для детей: `document.querySelector('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]').click()`
6. Далее ×3: `document.querySelector('ytcp-uploads-dialog #next-button').click()` с паузой 1,5 с.
7. Расписание: `document.querySelector('ytcp-uploads-dialog #second-container-expand-button').click()`.
   Дата: клик по выпадашке даты в ytcp-datetime-picker, ввести дату. Время: triple_click по полю времени (скриншот, поле справа от даты), напечатать `13:00`, Enter. Проверить `ytcp-datetime-picker input` value.
8. `document.querySelector('ytcp-uploads-dialog #done-button').click()` (кнопка «Запланировать публикацию»), закрыть окно «Проверка ещё продолжается» кнопкой ОК.
9. Проверить на странице `.../videos/short`: ролик есть один раз со статусом «Отложенная публикация».

## Поправки 11.11.2026 (вечер), когда панель браузера скрыта
- Drop перестал срабатывать, работает `input[type=file]` в `ytcp-uploads-file-picker`: `inp.files=dt.files; inp.dispatchEvent(new Event('change',{bubbles:true}))`, ждать появления #textbox.
- execCommand не работает (страница без фокуса). Название и описание: `Claude_Browser__find "textbox"` → `form_input` по ref (обычно ref_237 и ref_260).
- Дата: клик по `#datepicker-trigger`, в календаре кликнуть число мышью (скриншот, ряд текущей недели). Время: `find "00:00"` → `form_input` "13:00", потом в JS keydown Enter + change + blur на input. Проверять `#datepicker-trigger` innerText и input value.
- Кнопку ОК в окне «Проверка ещё продолжается» искать по тексту `ОК` среди видимых ytcp-button.

## Проверенный способ 17.11.2026 (работает, 8 роликов подряд)
- НЕ уходить со страницы, пока ролики грузятся (загрузка идёт из вкладки). Новый ролик открывать через меню «Создать» → «Добавить видео», а не переходом по ссылке.
- Название и описание снова работают через execCommand (как в п.4).
- Дата: клик по `#datepicker-trigger`, в `ytcp-date-picker` кликнуть первый элемент с текстом числа (ноябрь идёт первым, потом декабрь).
- Время: form_input и печать НЕ сохраняют значение («Указать время в прошлом нельзя»). Работает: клик по полю времени открывает список, кликнуть `tp-yt-paper-item` с текстом `13:00` или `20:00`.
- Перед «Запланировать» закрыть всплывашку «Помогите нам улучшить проверки» кнопкой «Не сейчас», потом ОК в «Проверка ещё продолжается», потом «Закрыть».
Готовая функция (вставить один раз на страницу, дальше вызывать `await window.__all(файл, название, описание, число, 'ЧЧ:ММ')`):
```js
window.__open=async()=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));let f=()=>[...document.querySelectorAll('tp-yt-paper-item,[role=menuitem],ytcp-text-menu *')].find(e=>e.offsetParent&&/^\s*Добавить видео\s*$/.test(e.innerText||''));let it=f();if(!it){document.querySelector('button[aria-label="Создать"]').click();await sl(1000);it=f();}if(!it)return false;it.click();await sl(1500);return !!document.querySelector('ytcp-uploads-file-picker input[type=file]');};
window.__up=async(file,title,desc,day)=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));if(!(await window.__open()))return'no dialog';const b=await(await fetch('https://raw.githubusercontent.com/dlajkov945-hash/shorts-factory/main/videos/'+file)).blob();const dt=new DataTransfer();dt.items.add(new File([b],file,{type:'video/mp4'}));const inp=document.querySelector('ytcp-uploads-file-picker input[type=file]');inp.files=dt.files;inp.dispatchEvent(new Event('change',{bubbles:true}));for(let i=0;i<40;i++){if(document.querySelector('ytcp-uploads-dialog #textbox[contenteditable=true]'))break;await sl(1000);}await sl(1500);const setBox=(el,txt)=>{el.focus();document.execCommand('selectAll',false,null);document.execCommand('insertText',false,txt);el.dispatchEvent(new Event('input',{bubbles:true}));};const[t,d]=[...document.querySelectorAll('ytcp-uploads-dialog #textbox[contenteditable=true]')];setBox(t,title);setBox(d,desc);document.querySelector('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]').click();for(let i=0;i<3;i++){await sl(1500);document.querySelector('ytcp-uploads-dialog #next-button').click();}await sl(2000);document.querySelector('ytcp-uploads-dialog #second-container-expand-button').click();await sl(1500);document.querySelector('ytcp-uploads-dialog #datepicker-trigger').click();await sl(1200);const leaves=[...document.querySelector('ytcp-date-picker').querySelectorAll('*')].filter(e=>e.children.length===0&&e.textContent.trim()===String(day));(leaves[0].closest('[role=button],.calendar-day,td,div')||leaves[0]).click();await sl(800);return{size:b.size,title:t.innerText,date:document.querySelector('ytcp-uploads-dialog #datepicker-trigger')?.innerText};};
window.__time=async(hh)=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));document.querySelector('ytcp-uploads-dialog ytcp-datetime-picker input').click();await sl(800);const o=[...document.querySelectorAll('tp-yt-paper-item')].find(e=>e.innerText.trim()===hh);if(!o)return'no option';o.scrollIntoView({block:'center'});o.click();await sl(800);return document.querySelector('ytcp-uploads-dialog ytcp-datetime-picker input').value;};
window.__done=async()=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));[...document.querySelectorAll('button,ytcp-button,tp-yt-paper-button')].filter(b=>b.offsetParent&&/^\s*Не сейчас\s*$/.test(b.innerText)).forEach(b=>b.click());const dn=document.querySelector('ytcp-uploads-dialog #done-button');if(dn.hasAttribute('disabled')||dn.getAttribute('aria-disabled')==='true')return'done disabled';dn.click();await sl(2500);for(let i=0;i<10;i++){const ok=[...document.querySelectorAll('ytcp-button,button,tp-yt-paper-button')].filter(b=>b.offsetParent&&/^\s*(ОК|OK)\s*$/.test(b.innerText));if(ok.length){ok.forEach(b=>b.click());break;}await sl(800);}await sl(2500);const c=[...document.querySelectorAll('ytcp-dialog,tp-yt-paper-dialog')].filter(d=>d.offsetParent).map(d=>d.innerText.replace(/\s+/g,' ').slice(0,160)).join(' | ');[...document.querySelectorAll('ytcp-button,button')].filter(b=>b.offsetParent&&/^\s*Закрыть\s*$/.test(b.innerText)).forEach(b=>b.click());return c;};
window.__all=async(file,title,desc,day,hh)=>{const a=await window.__up(file,title,desc,day);if(typeof a==='string')return a;const tm=await window.__time(hh);const c=await window.__done();return{a,tm,c:c.slice(-200)};};
```
- ВАЖНО (17.11): в `__up` календарь искать только среди ВИДИМЫХ `ytcp-date-picker` и только видимые числа, иначе дата не ставится, а «Запланировать» ставит дату по умолчанию (так турник ушёл на 18.11, пришлось переносить). Перед `__done` всегда проверять, что `#datepicker-trigger` показывает нужное число и время верное; если нет, не нажимать «Запланировать».
- Перенос уже загруженного: на странице Shorts нажать стрелку у статуса «Отложенная публикация» в строке ролика, выбрать число в календаре, «Запланировать публикацию».
- Если какое-то время не сработало: в результате `tm` не равно нужному времени, проверить скриншотом и выставить вручную по списку.
- 18.11.2026: в `__up` выбор числа надёжно работает только так: `[...dp.querySelectorAll('span.calendar-day')].filter(e=>e.offsetParent&&e.textContent.trim()==='24')[0].click()`, где dp = видимый ytcp-date-picker (клик мышью по координатам скриншота промахивается на день). Загрузку 30 МБ вызывать в фоне (`(async()=>{window.__res=await window.__up(...)})()`) и опрашивать `window.__res`, иначе javascript_tool падает по таймауту 45 с. Ролик появляется в списке Shorts только после перезагрузки страницы, когда загрузка закончилась.
- 22.11.2026 (9 роликов): когда панель браузера скрыта, Studio почти не рисует. Календарь (`span.calendar-day`) и меню «Создать» появляются только после отрисовки: перед поиском числа делать `tab.screenshot({scale:0.1})` и повторять поиск в цикле. Первый вызов `__open` часто возвращает «no dialog», второй срабатывает. Если `__up` не дошёл до шага «Доступ» или название осталось именем файла, дожимать по шагам вручную и всегда проверять `#textbox` и `#datepicker-trigger`. Вызовы browser_repl слать строго по одному, параллельные ломают открытый диалог. После «Запланировать» окно «Проверка ещё продолжается» закрывать ОК в цикле со screenshot, пока не появится «Публикация видео запланирована».
- 26.11.2026 (8 роликов): календарь показывает ноябрь, декабрь и январь подряд, числа есть в каждом месяце. Брать первый `span.calendar-day` без класса `disabled` (прошедшие дни ноября disabled). Скриншоты в цикле опроса не нужны, хватает `waitForTimeout(800)`. Загрузку (`__up`) и расписание (`__date`+`__time`+проверка+`__done`) слать отдельными вызовами browser_repl, вместе не влезают в 45 с.
- 02.12.2026: в ту же минуту в Studio грузил ролики ещё один запуск (скакалка уже была загружена до меня). Получились дубли: лестница (VRyDg1NXsOY и MtuBAWQxLTY), «встать без рук» (Hvpg7chvMfM и h_8eYxKtw-s), наклон (49jL3X5DMT0 и 0fWipxKS-Z0). Перед каждой загрузкой заново читать список Shorts и пропускать ролик, если такое название уже есть.

- 02.12.2026 (4 ролика): `__up`/`__date`/`__time`/`__done` через `tab.page.evaluate`, все 4 встали на нужные даты. НО после загрузки в списке появились дубли (stairs4, sitrise10, reach5: тот же файл, то же название, отложенные; один дубль появился уже после перезагрузки страницы). Вероятно, change на input срабатывает дважды или Studio возобновляет загрузку после reload. После каждой загрузки сверять id из окна «Публикация видео запланирована» со списком и лишние переводить в «Ограниченный доступ» (удаление только с согласия Димы). Сравнение дат: innerText даты содержит неразрывный пробел, проверять через `replace(/\s+/g,' ')`.
- 17.12.2026 (6 роликов, все с первого раза): resp30/walnut7/eyeage/paste уже стояли в Studio до запуска (загружены вне репо), knuckles и pencap вышли 16.12. Перед загрузкой сверять список Shorts с очередью и время отложенных (кнопка «Параметры доступа» на /video/ID/edit, Escape без сохранения). Схема: `__up` в фоне → ждать `window.__res` (44 МБ качаются до ~60 с, нужно 2 вызова) → `__date`+`__time` → ждать, пока в подвале диалога пропадёт «Загружено: N %» → сверить заголовок диалога, дату, время → `__done`. id брать из подвала диалога (ссылка shorts/ID) до `__done`. На шаге «Доступ» #textbox не виден, название сверять по первой строке `ytcp-uploads-dialog`.
- 21.12.2026 (8 роликов, все с первого раза): схема 17.12 работает. Хелперы вставлять через `tab.page.evaluate('(()=>{...;return "ok"})()')` (строка без IIFE даёт SyntaxError). На каждый ролик 3 вызова: reload + проверка, что названия нет в списке + вставка хелперов + `__up` в фоне; ожидание `window.__res` (до ~60 с); `__date`+`__time`+ожидание конца «Загружено»+сверка+`__done`. После reload первый `__open` часто открывает только меню «Создать» и даёт «no dialog»: сразу повторить запуск, файл ещё не качался, дублей нет.

## Длинные истории (с 23.12.2026)
Файл больше 100 МБ GitHub не берёт. Порядок:
1. В отдельной папке `git init -b up-<id>`, `split -b 80m -d film.mp4 <id>.part`, рядом `thumb.jpg`, один коммит, push ветки `up-<id>` в этот же репозиторий.
2. В Studio (страница «Контент», «Видео») в вкладке скачать куски в память и собрать файл: `window.__pre(urls, '<id>.mp4', 'video/mp4')`, urls = raw.githubusercontent.com/.../up-<id>/<id>.part00 и далее. Кусок 80 МБ идёт 1–2 минуты, опрашивать `window.__st` до `ready`.
3. «Создать», «Добавить видео», `inp.files = dt.files` + change. Дальше как у Shorts: название и описание из `stories/<id>/meta.json`, обложка через `input[type=file]` в блоке «Значок», «не для детей», дата и время.
4. Удаление ветки из облака GitHub не пропускает (проверено 23.12), временные ветки остаются, это не мешает: main клонировать с `--filter=blob:none --depth 1 --single-branch`.
5. У тизера в описании ссылка на длинный ролик. Поле «Видео по теме» показывает только уже опубликованные ролики, поэтому связать их можно после выхода длинного: поставить себе напоминание на 10 минут после выхода.

- 23.12.2026: дубли VRyDg1NXsOY, Hvpg7chvMfM, 49jL3X5DMT0 удалены по просьбе Димы. Shorts грузится за 3 вызова browser_repl через `pg2.evaluate` строкой (IIFE), `__open` повторять до 4 раз подряд.

- 23.12.2026: у Shorts теперь можно ставить СВОЮ обложку 1080x1920: страница /video/ID/edit, `ytcp-thumbnail-uploader input[type=file]`, files + change, потом «Сохранить». Файл jpg до 2 МБ лежит в репо. Образец с текстом: stories/dochka_01/cover/cover.py (шрифт Oswald, название золотом и белым, красная плашка с номером серии, билет и лицо не закрывать). Делать обложку к каждой пробе.
- Перенос даты: на той же странице кнопка «Параметры доступа», `#datepicker-trigger`, `span.calendar-day`, время из списка, ОК, «Сохранить».

- 31.12.2026 (2 ролика, оба с первого раза): `__open` из JS не находит пункт «Добавить видео» (меню открывается, а поиск по innerText пустой). Работает локатор: `pg2.getByRole("button",{name:"Создать"}).click()`, затем `pg2.getByText("Добавить видео",{exact:true}).filter({visible:true}).first().click()`, ждать `ytcp-uploads-file-picker input[type=file]` (state attached), потом `__up` без `__open`. После `__done` адрес остаётся с `?d=ud`, и reload открывает пустой диалог загрузки: проверять список через goto на `/videos/short` без `d=ud`.
