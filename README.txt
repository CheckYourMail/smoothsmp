КАК ДОБАВИТЬ НОВОСТЬ
1. Скопируй news/_шаблон.md, назови файл по дате, например news/2026-11-05-event.md
2. Заполни title, date, summary и напиши текст.
3. Запусти:  python build.py   (нужен Python 3, больше ничего)
4. Загрузи на хостинг index.html, news.html, rules.html, info.html, папки posts/ и assets/.

Настройки (название, IP, Discord) - в начале build.py.
Правила и информация - content/rules.md и content/info.md.
Картинки кладите в assets/ и вставляйте так: ![текст](../assets/файл.png)
