# Рынок 0DTE

Kondratev Makar · Charikov Nikita · Velikih Igor

[Как воспроизвести результаты](#как-воспроизвести-результаты) · [Свойства рынка v5](comparison/SPY-market-data/course-validation/README.md) · [Шесть размеров позиции и 36 тестов](comparison/hypothesis-checks/h123-position-size/README.md)

Итоговая модель проекта — [v5 на Блэке–Шоулзе](v5/README.md). Сначала удобно открыть [каталог экспериментов](comparison/README.md). В нём указано, где лежат планы, код, таблицы по сценариям и выводы по каждому вопросу.

| Что искать | Где лежит |
|---|---|
| Правила модели, параметры, исходные гипотезы | [Протокол v5](v5/docs/PROTOCOL.md) и [исходные результаты](v5/results/) |
| Дополнительные проверки сетки измерения | [Сравнение двух выборок по всем фазам](comparison/hedge-frequency-and-rv/h3-phase-cohort-check/README.md) и [границы часовых окон H2](comparison/hypothesis-checks/h2-hour-boundaries/README.md) |
| Отчёт и рисунки | [Редактируемый отчёт](report/Отчёт.html), [рисунки](report/figures/), [PDF для чтения](output/pdf/Отчёт%20—%20хеджирование%20опционов%200DTE.pdf) |
| Отчёт на английском | [HTML](report/Report.html), [PDF](output/pdf/0DTE%20Hedging%20Report.pdf), [интерактивная таблица глубин](report/H3-depth.html) |
| Статистика дополнительных проверок | [Русская версия](report/Tests-ru.html), [английская версия](report/Tests-en.html). Поиск по странице и названию проверки. |
| Исследование реакции рынка на новости | [Проверка на SPY](comparison/SPY-market-data/news-response-calibration/README.md) |

[Проверка требований и вопросы к защите](report/Проверка%20требований%20v5.md) связывает пункты задания с разделами отчёта, кодом и результатами. В редакции от 13 декабря оба полных отчёта занимают по 51 странице. На стр. 47–48 приведены все 36 тестов шести размеров позиции, на стр. 49–50 — 36 сравнений шага RV, времени расчёта дельты, часовых окон, страйков и исполнения. Полные таблицы дополнительных проверок доступны в HTML-вложениях к PDF. Краткая версия хранится у команды отдельно. [Интерактивная таблица](comparison/hedge-frequency-and-rv/h3-rv-depth/Глубина%20и%20хедж.html) открывается в браузере без подключения к сети.

| Где читать | Что сверить |
|---|---|
| Стр. 12 | [Исходные результаты H1–H3](v5/results/tests.json) |
| Стр. 14–17 · H1 | [Повтор одной ленты заявок](comparison/hypothesis-checks/six-defense-checks/01-replay/README.md), [промежуточные глубины](comparison/hypothesis-checks/six-defense-checks/01-replay/intermediate-depths/README.md), [лимит цены](comparison/hypothesis-checks/four-market-checks/03-execution/README.md), [уход ликвидности](comparison/hypothesis-checks/four-market-checks/01-depth/README.md) |
| Стр. 18–20 · H2 | [Время до экспирации](comparison/hypothesis-checks/h2-expiry-clock/README.md), [страйки](comparison/hypothesis-checks/four-market-checks/02-strikes/README.md), [сезонность](comparison/hypothesis-checks/h2-news-seasonality/README.md), [границы часа](comparison/hypothesis-checks/h2-hour-boundaries/README.md) |
| Стр. 21–28 · H3 | [Цена расчёта дельты](comparison/hedge-frequency-and-rv/h3-current-auction/README.md), [развороты](comparison/hedge-frequency-and-rv/h3-reversal-contribution/README.md), [шаг RV](comparison/hypothesis-checks/h3-rv-report-check/README.md), [состав участников](comparison/hypothesis-checks/agent-population-behavior/README.md) |
| Стр. 33–39 · А | [Сверка с курсом](comparison/SPY-market-data/course-validation/README.md), [объединённые дневные оценки](comparison/SPY-market-data/daily-stylized-facts/README.md), [калибровка по SPY](comparison/hypothesis-checks/spy-recalibrated/README.md) |
| Стр. 40–45 · Б | [Глубина, частота хеджа и шаг RV](comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/README.md), [смешанные позиции](comparison/dealer-hedging/mixed-dealer-gamma/README.md), [финансовый результат](comparison/dealer-hedging/agent-pnl/README.md) |
| Стр. 46–51 · В | [Первые пять размеров для H1](comparison/hypothesis-checks/h1-position-size/README.md), [шесть размеров для H1–H3](comparison/hypothesis-checks/h123-position-size/README.md), [дополнительные парные проверки](comparison/hypothesis-checks/six-defense-checks/README.md) |

## Как воспроизвести результаты

Все команды выполняются из корня репозитория. Для проверки сохранённых результатов достаточно Python 3.12 и пакетов из [v5/requirements.txt](v5/requirements.txt). После установки зависимостей доступ к сети нужен только при повторной загрузке исходных котировок.

### 1. Проверить сохранённые данные

Команды для macOS и Linux. В Windows PowerShell для создания окружения используйте `py -3.12 -m venv v5/.venv`, для активации — `.\v5\.venv\Scripts\Activate.ps1`.

~~~sh
python3.12 -m venv v5/.venv
source v5/.venv/bin/activate
python -m pip install -r v5/requirements.txt
python -m unittest discover -s v5/tests -t v5
python comparison/SPY-market-data/course-validation/check_results.py
~~~

[Скрипт проверки](comparison/SPY-market-data/course-validation/check_results.py) читает сохранённые траектории и парные наблюдения. Он пересчитывает дневные показатели, куртозис 21-дневных сумм, связь объёма с RV и границы полосы автокорреляций. Затем сверяет оценки, статистики, доверительные интервалы и поправку Холма для трёх исходных тестов, шести повторных проверок и пяти размеров позиции. Успешная сверка заканчивается строкой `OK: 252 and 2,305 sessions, 3 + 6 + 5 paired tests, confidence intervals and Holm decisions.`

### 2. Повторить исходный эксперимент v5

[Протокол](v5/docs/PROTOCOL.md) фиксирует H1–H3. [market.py](v5/market.py) обновляет состояние участников, определяет цену клиринга и выполняет расчёты по коллу. [settings.py](v5/settings.py) читает параметры калибровки. Прогоны выполняет [experiment.py](v5/experiment.py), статистические тесты — [inference.py](v5/inference.py).

~~~sh
python v5/experiment.py --output reproduction/v5
~~~

Новые результаты появятся в `reproduction/v5/`. Оригиналы находятся в [v5/results](v5/results/). Для проверки нужны [наблюдения по сценариям](v5/results/replications.csv), [тесты и интервалы](v5/results/tests.json) и [эффекты на пяти глубинах](v5/results/sensitivity.csv).

| Проверка | Что должно получиться |
|---|---|
| H1. Прибавка к дневной RV на 0,5× минус прибавка на 2× при −γ | +0,0621 п.п. |
| H2. Та же разность глубин для изменения эффекта к последнему часу | +0,0367 п.п. |
| H3. Доля пар со снижением дневной RV при +γ и 1× | 1 из 64 |

У каждой конфигурации 100 участников и четыре сессии по 390 минут. Первая сессия исключена. Внутри каждого сценария сравниваем рынки с общими внешними шоками. Единица наблюдения для теста — сценарий после усреднения трёх сессий. При уровне 5% с поправкой Холма H1 и H2 получили поддержку. Гипотеза H3 не подтвердилась.

### 3. Повторить дополнительные эксперименты

[План проверки рынка](comparison/SPY-market-data/course-validation/PLAN.md) · [Результаты по лекциям 11–12](comparison/SPY-market-data/course-validation/README.md) · [Проверка H1 при пяти размерах позиции](comparison/hypothesis-checks/h1-position-size/README.md)

| Серия | Номера сценариев включительно | Результаты |
|---|---|---|
| Исходная v5, 64 пары | 20261122–20261185 | [H1–H3](v5/results/tests.json) |
| 252 сессии в каждом из 64 годовых прогонов | 87000000–87000063 | [Дневные оценки](comparison/SPY-market-data/course-validation/summary.csv), [по сценариям](comparison/SPY-market-data/course-validation/by_seed.csv), [лаги 1–20](comparison/SPY-market-data/course-validation/autocorrelation.csv), [минутные показатели](comparison/SPY-market-data/course-validation/minute_summary.csv) |
| Изменение распределения новостей и дневного масштаба, те же 64 пути | 87000000–87000063 | [Контрольные траектории](comparison/SPY-market-data/course-validation/controls.npz), [парные изменения](comparison/SPY-market-data/course-validation/paired_changes.csv) |
| Повтор H1–H3 при двух режимах внешних шоков | 113700000–113700063 | [Пары](comparison/SPY-market-data/course-validation/hedge_pairs.csv), [шесть тестов](comparison/SPY-market-data/course-validation/hedge_tests.json) |
| H1 при пяти размерах позиции, 128 общих сценариев | 113710000–113710127 | [План и расчёт](comparison/hypothesis-checks/h1-position-size/README.md), [640 строк](comparison/hypothesis-checks/h1-position-size/pairs.csv), [итоги](comparison/hypothesis-checks/h1-position-size/summary.csv) |
| H1–H3 при шести размерах позиции, по 128 сценариев в A и B | 113710000–113710127 и 113730000–113730127 | [План](comparison/hypothesis-checks/h123-position-size/PLAN.md), [1 536 строк](comparison/hypothesis-checks/h123-position-size/pairs.csv), [36 тестов](comparison/hypothesis-checks/h123-position-size/summary.csv) |
| 32 независимых пути по 2 305 сессий | 113720000–113720031 | [Дневные доходности](comparison/SPY-market-data/course-validation/long_paths.npz), [сравнение с учебным рядом](comparison/SPY-market-data/course-validation/length_summary.csv) |

Следующие команды заново создают данные в каталогах экспериментов. Запускайте их в чистой копии, если хотите сохранить предыдущие расчёты.

~~~sh
python comparison/hypothesis-checks/h1-position-size/run.py
python comparison/hypothesis-checks/h123-position-size/run.py
python comparison/hypothesis-checks/h123-position-size/verify.py
python comparison/SPY-market-data/course-validation/run.py
python comparison/SPY-market-data/course-validation/summarize.py
python comparison/SPY-market-data/course-validation/intraday.py
python comparison/SPY-market-data/course-validation/length_check.py
python comparison/SPY-market-data/course-validation/check_results.py
~~~

Подготовленные [годовые пути](comparison/SPY-market-data/daily-stylized-facts/daily.npz) уже входят в репозиторий. Для повторной генерации путей и [объединённых оценок](comparison/SPY-market-data/daily-stylized-facts/summary.csv) выполните [инструкцию для дневных данных](comparison/SPY-market-data/daily-stylized-facts/README.md#воспроизведение) до запуска годовой проверки. Средний куртозис по 64 годовым путям равен 4,26, куртозис объединённых дневных доходностей равен 4,46.

Для `summarize.py` и `intraday.py` нужен исходный минутный ряд SPY. При отсутствии локальной копии скрипты загружают его и проверяют SHA-256. [Период и исключённые сессии](comparison/SPY-market-data/course-validation/coverage.json) зафиксированы отдельно. Для S&P 500 по умолчанию используются [агрегаты учебного файла](comparison/SPY-market-data/course-validation/course_reference.json). Если доступен оригинал из семинара 11, передайте `summarize.py` аргумент `--stockdata /путь/к/stockdata.csv`.

### 4. Найти данные конкретного опыта

| Вопрос | Код, данные и методика |
|---|---|
| Как менялась реакция на новости и как рынок сравнивали со SPY? | [Калибровка](comparison/SPY-market-data/news-response-calibration/README.md), [минутные данные проверки](comparison/SPY-market-data/news-response-calibration/results/validation.csv) |
| Что меняется при расчёте дельты по текущей цене? | [Текущий аукцион](comparison/hedge-frequency-and-rv/h3-current-auction/), [вклад разворотов](comparison/hedge-frequency-and-rv/h3-reversal-contribution/), [синхронность сделок](comparison/hedge-frequency-and-rv/h3-current-schedule-phases/) |
| Как связаны глубина, частота хеджа и шаг RV? | [Сводка](comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/summary.csv), [пары](comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/pairs.csv), [прямые сравнения](comparison/hedge-frequency-and-rv/h3-schedule-grid-replication/direct.csv), [интерактивная таблица для браузера](comparison/hedge-frequency-and-rv/h3-rv-depth/Глубина%20и%20хедж.html) |
| Где сверить контрасты и интервалы? | [Шаг RV](comparison/hypothesis-checks/h3-rv-report-check/), [рыночные условия](comparison/hypothesis-checks/four-market-checks/), [механизм хеджа](comparison/hypothesis-checks/six-defense-checks/), [состав участников](comparison/hypothesis-checks/agent-population-behavior/) |
| Как измерены расхождение цен и финансовый результат? | [Траектории цен](comparison/dealer-hedging/h3-price-paths/), [P&L участников](comparison/dealer-hedging/agent-pnl/) |
| Что меняется при другой калибровке? | [Минутные показатели](comparison/SPY-market-data/minute-moment-calibration/), [отложенная проверка](comparison/SPY-market-data/intraday-holdout-check/), [повтор гипотез](comparison/hypothesis-checks/spy-recalibrated/) |

Остальные проверки собраны в [каталоге экспериментов](comparison/README.md). В каталогах отдельных серий указаны контрольные режимы, планы, команды и исходные таблицы.

### 5. Построить графики и собрать PDF

Семь рисунков строятся из сохранённых таблиц. Запустите команды из корня проекта в окружении v5. Результаты сохраняются в [report/figures](report/figures/).

| Номера | Что показывает рисунок | Команда |
|---|---|---|
| 1 и 2 | Чувствительность к глубине и частота снижений RV | `python report/figures/code/figures.py` |
| 3 и 5 | Синхронность сделок и автокорреляции | `python report/figures/code/figures_validation.py` |
| 4 | Дневной контраст H1 и его изменение между последними двумя часами для H2 | `python report/figures/code/figures_robustness.py` |
| 6 и 7 | Расхождение цен и остановка хеджа | `python report/figures/code/figures_price.py` |

Для сборки PDF из [русского](report/Отчёт.html) и [английского](report/Report.html) исходников нужны Node.js, Playwright, pdf-lib и Chromium. В активированном окружении v5 из корня проекта можно обновить английские рисунки, интерактивную таблицу и статистические приложения по сохранённым данным без новых прогонов рынка. В каждом полном PDF два HTML-вложения на языке отчёта.

~~~sh
python report/figures/code/english_assets.py
python report/supplementary_tests.py
python report/printed_tests.py
python comparison/hypothesis-checks/h123-position-size/verify.py
python report/check_results.py
npm install --no-save playwright pdf-lib
npx playwright install chromium
node report/build_pdf.cjs --full
node report/build_pdf.cjs --english
~~~

Для локального Chrome можно задать переменную `CHROME_BIN` с путём к исполняемому файлу. [Сборщик](report/build_pdf.cjs) записывает PDF в `output/pdf/`.

## Как команда использовала ИИ

Участники команды определили правила рынка, порядок событий на аукционе и проверяемые гипотезы. На каждом этапе разные участники ставили [OpenAI Codex](https://openai.com/codex/) конкретные задачи по реализации отдельных частей, запускали код, сопоставляли поведение симулятора с формулами и уточняли задания при отладке. Проверки знака хеджа, порядка исполнения и учёта позиций находятся в [v5/tests](v5/tests/). После расчёта экспериментов команда проверяла парные данные и интерпретировала результаты. Codex также помогал готовить графики, текст и перевод. Подробнее о процессе на стр. 10 обоих отчётов.

В исходных программах указано участие Codex. В зафиксированных версиях [рыночного механизма](v5/market.py) и [параметров](v5/settings.py) сохранены исходные заголовки с названием инструмента и контрольные суммы. Интерактивную [таблицу глубин](comparison/hedge-frequency-and-rv/h3-rv-depth/Глубина%20и%20хедж.html) создаёт [скрипт с атрибуцией](comparison/hedge-frequency-and-rv/h3-rv-depth/view.py).

## Проверка локальных версий отчёта

Из корня проекта после установки [зависимостей v5](v5/requirements.txt) запустите `v5/.venv/bin/python report/check_results.py`. Скрипт проверяет дневные показатели, пересчитывает исходные тесты и сверяет 36 строк приложения и 1 280 ячеек таблицы глубин на обоих языках. Скрипт `comparison/hypothesis-checks/h123-position-size/verify.py` независимо восстанавливает 36 результатов из парных данных. Скрипт `report/printed_tests.py` сверяет ещё 36 сравнений на стр. 49–50 обоих отчётов с исходными результатами. В каждом из приложений `Tests-ru.html` и `Tests-en.html` доступно 3 877 строк в 33 таблицах. Для описательных расчётов без формального теста приведены оценки и имеющиеся интервалы.

Флаг `--english` собирает английский отчёт, без флага собирается полный русский. Флаги `--short` и `--both` требуют отдельного локального исходника краткой версии. Сборщик проверяет номера страниц, внутренние ссылки, границы вёрстки и выбор глубины в HTML.

## Самостоятельные выпуски

- [v2](v2/support/stage.py) — версия с фиксированным начальным хеджем из снимка v2-static.
- [v3](v3/README.md) — исходный эксперимент с динамическим хеджем, результаты соответствуют тегу v3-study.
- [v4-daily](v4-daily/README.md) — ежедневный режим волатильности, гауссовские минутные новости.
- [v4](v4/README.md) — семейство минутных шоков выбирается на обучающих данных.
- [v5](v5/README.md) — ускоренный учёт публичной новости, повтор H1–H3 и парное сравнение с v4 без перенастройки.

Каждая версия содержит свой код, агрегаты, параметры, зависимости и результаты. Её папку можно скопировать отдельно. В полном дереве проекта команды из README выпуска выполняются внутри соответствующей папки, например после `cd v3`. Внешние сырые минутные ряды загружаются только для повторной подготовки данных. Сборка межверсионной таблицы выполняется отдельно и не входит в запуск ни одного движка.

Итоговый [отчёт в PDF](output/pdf/Отчёт%20—%20хеджирование%20опционов%200DTE.pdf) включает [сравнение частоты хеджа и шага измерения RV](comparison/hedge-frequency-and-rv/h3-rv-sampling/README.md), [проверку роли срока в H2](comparison/hypothesis-checks/h2-expiry-clock/README.md) и [парные сравнения скорости и амплитуды новостей](comparison/depth-and-news/h3-factorial/README.md). В обновлённой редакции основные результаты собраны в [панели RV и парных цен](comparison/dealer-hedging/h3-price-paths/README.md) и [проверке H1–H3 на 256 сценариях](comparison/hypothesis-checks/h3-rv-report-check/README.md).
