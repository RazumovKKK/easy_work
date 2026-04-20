// Import the rendercv function and all the refactored components
#import "@preview/rendercv:0.1.0": *

// Apply the rendercv template with custom configuration
#show: rendercv.with(
  name: "Разумов Константин Вадимович",
  footer: context { [#emph[Разумов Константин Вадимович -- #str(here().page())\/#str(counter(page).final().first())]] },
  top-note: [ #emph[Последнее обновление Фев 2026] ],
  locale-catalog-language: "ru",
  page-size: "us-letter",
  page-top-margin: 0.7in,
  page-bottom-margin: 0.7in,
  page-left-margin: 0.7in,
  page-right-margin: 0.7in,
  page-show-footer: true,
  page-show-top-note: true,
  colors-body: rgb(0, 0, 0),
  colors-name: rgb(0, 79, 144),
  colors-headline: rgb(0, 79, 144),
  colors-connections: rgb(0, 79, 144),
  colors-section-titles: rgb(0, 79, 144),
  colors-links: rgb(0, 79, 144),
  colors-footer: rgb(128, 128, 128),
  colors-top-note: rgb(128, 128, 128),
  typography-line-spacing: 0.6em,
  typography-alignment: "justified",
  typography-date-and-location-column-alignment: right,
  typography-font-family-body: "Source Sans 3",
  typography-font-family-name: "Source Sans 3",
  typography-font-family-headline: "Source Sans 3",
  typography-font-family-connections: "Source Sans 3",
  typography-font-family-section-titles: "Source Sans 3",
  typography-font-size-body: 10pt,
  typography-font-size-name: 30pt,
  typography-font-size-headline: 10pt,
  typography-font-size-connections: 10pt,
  typography-font-size-section-titles: 1.4em,
  typography-small-caps-name: false,
  typography-small-caps-headline: false,
  typography-small-caps-connections: false,
  typography-small-caps-section-titles: false,
  typography-bold-name: true,
  typography-bold-headline: false,
  typography-bold-connections: false,
  typography-bold-section-titles: true,
  links-underline: false,
  links-show-external-link-icon: false,
  header-alignment: center,
  header-photo-width: 3.5cm,
  header-space-below-name: 0.7cm,
  header-space-below-headline: 0.7cm,
  header-space-below-connections: 0.7cm,
  header-connections-hyperlink: true,
  header-connections-show-icons: true,
  header-connections-display-urls-instead-of-usernames: false,
  header-connections-separator: "",
  header-connections-space-between-connections: 0.5cm,
  section-titles-type: "with_partial_line",
  section-titles-line-thickness: 0.5pt,
  section-titles-space-above: 0.5cm,
  section-titles-space-below: 0.3cm,
  sections-allow-page-break: true,
  sections-space-between-text-based-entries: 0.3em,
  sections-space-between-regular-entries: 1.2em,
  entries-date-and-location-width: 4.15cm,
  entries-side-space: 0.2cm,
  entries-space-between-columns: 0.1cm,
  entries-allow-page-break: false,
  entries-short-second-row: true,
  entries-summary-space-left: 0cm,
  entries-summary-space-above: 0cm,
  entries-highlights-bullet:  "•" ,
  entries-highlights-nested-bullet:  "•" ,
  entries-highlights-space-left: 0.15cm,
  entries-highlights-space-above: 0cm,
  entries-highlights-space-between-items: 0cm,
  entries-highlights-space-between-bullet-and-text: 0.5em,
  date: datetime(
    year: 2026,
    month: 2,
    day: 17,
  ),
)


= Разумов Константин Вадимович

#connections(
  [#link("mailto:razumov170804@gmail.com", icon: false, if-underline: false, if-color: false)[#connection-with-icon("envelope")[razumov170804\@gmail.com]]],
  [#link("tel:+7-987-718-51-00", icon: false, if-underline: false, if-color: false)[#connection-with-icon("phone")[8 (987) 718-51-00]]],
  [#link("https://github.com/https://github.com/RazumovKKK", icon: false, if-underline: false, if-color: false)[#connection-with-icon("github")[https:\/\/github.com\/RazumovKKK]]],
  [#link("https://t.me/KostyanMonke", icon: false, if-underline: false, if-color: false)[#connection-with-icon("telegram")[KostyanMonke]]],
)


== О себе

Я амбициозный и целеустремлённый студент, обучающийся по направлению «Бизнес-информатика» в НИУ ВШЭ. Увлекаюсь разработкой Telegram-ботов и применением языковых моделей. Имею опыт создания ботов, способных собирать и анализировать информацию. Призер олимпиады ICPC и хакатона «Ручки под столом». Стремлюсь к профессиональному росту и хочу применять свои знания и навыки в роли Python-разработчика.

== Навыки

1) Языки программирования и технологии — Python, PostgreSQL

2) Инструменты разработки — Docker, Git, CI\/CD

3) Принципы и подходы — асинхронное программирование, ООП, SOLID

== Опыт

Разрабатывал Telegram-ботов с внедрением языковых моделей (LLM).

Создал Telegram-бота, который собирает информацию о новостях из сферы юриспруденции и генерирует на их основе контент для Telegram-канала. Проект позволил автоматизировать процесс сбора и обработки информации, сделав её доступной для широкой аудитории.

== Образование

#education-entry(
  [
    #strong[НИУ ВШЭ], Бизнес-информатика

    #summary[]

  ],
  [
    Сен 2022 – Май 2026

  ],
  degree-column: [
    
  ],
)

== Достижения

Призёр олимпиады ICPC.

Призёр хакатона «Ручки под столом».
