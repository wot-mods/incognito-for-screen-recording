# Incognito for Screen Recording

![Incognito for Screen Recording](screenshots/mod-publication/cover-image.png)

<details open>
<summary>Deutsch</summary>

## Installation

1. Schließ World of Tanks.
2. Lade die neueste `incognito-for-screen-recording.<Version>.wotmod` von der [Releases-Seite](https://github.com/wot-mods/incognito-for-screen-recording/releases) herunter und kopier sie nach `World_of_Tanks\mods\<Spielversion>\`. Das ist der Ordner mit der Nummer deiner Spielversion.
3. Starte das Spiel. In der Garage meldet sich der Mod kurz, dann weißt du, dass er läuft. Passt deine Spielversion nicht, bleibt er aus.

Update: Ersetz die alte `.wotmod` durch die neue. Soll er wieder weg? Lösch einfach die `.wotmod`. Deine Einstellungen liegen in `World_of_Tanks\mods\configs\incognito-for-screen-recording\`, den Ordner kannst du mitlöschen.

## Beschreibung

Nimm dein Spiel auf, ohne dass dein Clan, dein Kontostand oder die Namen anderer Spieler im Video landen: Der Mod ersetzt diese Angaben durch Platzhalter, in der Garage, im Gefecht und im Gefechtsergebnis. Du brauchst danach nichts zu schwärzen.

Zum Mod gibt es ein [kurzes Video auf YouTube](https://youtu.be/c7tvxWtDDtE).

**Was er verbirgt** (fünf Gruppen, jede einzeln schaltbar)

- **User Infos:** deine Premium-Tage, die Freunde online und die Gefechte der Sitzung
- **Clan Infos:** der Clan-Tag neben deinem Namen, das Clan-Emblem im Menü sowie Name und Fenstertitel des Clan-Chats. Im Gefecht und im Ergebnis fehlt dein Clan-Tag, auch bei deinen Clan-Kameraden.
- **Credits:** Anleihen, Gold, Kreditpunkte und Freie EP (zwei Striche statt der Zahl) und die Zahl deiner Persönlichen Reserven
- **Server Infos:** der Name des Servers
- **Alle Spieler:** Im Gefecht, im Gefechtschat und im Gefechtsergebnis heißen alle anderen Spieler „Player 1“, „Player 2“ und so weiter, und alle Clan-Tags fehlen. Jeder Spieler behält seine Nummer für das ganze Gefecht. Bots behalten ihren Namen, denn hinter ihnen steht kein Spieler. In der Lobby gilt das auch für Kontakte, Chats und deinen Zug, mit eigenen Nummern: „Player 2“ im Chat ist nicht unbedingt „Player 2“ im Gefecht. In Ansturm kann das auch das Symbol des Spiels für anonymisierte Namen verbergen.

**Was du wissen solltest**

- Nach der Installation ist noch nichts verborgen. Setz in der Card die Haken für das, was du verbergen willst. Deine Wahl bleibt auch nach einem Neustart.
- Dein eigener Name bleibt immer sichtbar. Mods dürfen ihn nicht verbergen.
- Der Mod ändert nur, was dein Bildschirm zeigt. Konto, Chat und Zug laufen normal weiter, und andere Spieler sehen dich wie immer.
- Er wirkt in der Garage (Kopfzeile, Fußzeile, Menü), im Gefecht (Spielerlisten, Chat, Meldungen), im Gefechtsergebnis mit der Teamauswertung und in Kontakten, Chats und Zug. In anderen Fenstern wie Konto-Übersicht, Wehrpass, Shop und Clan-Portal verbirgt er nichts.
- Was jemand in den Chat tippt, bleibt stehen. Der Mod ersetzt nur den Namen vor der Nachricht.
- Kontakte und Chats übernehmen einen neuen Haken erst, wenn du das Fenster neu öffnest, dann aber auch für ältere Chat-Zeilen. Setz die Haken also vor der Aufnahme.
- Hinweise unter dem Mauszeiger zeigen zum Teil die echten Werte. Fahr in der Aufnahme nicht mit der Maus über Server, Kontakte, Sitzungsstatistik und WoT Plus, und klick nicht auf deinen Namen.
- Solange „Credits“ verborgen ist, öffnet ein Klick auf eine Währung nichts.
- Keine Meldung in der Garage heißt kein Schutz. Passt deine Spielversion nicht, bleibt der Mod aus, und nichts ist verborgen. Nimm dann nichts auf.
- Kann der Mod nach einem Spielupdate eine Gruppe nicht mehr verbergen, sagt er dir das: mit einer roten Meldung und einem Warnzeichen an der Anzeige.

**Die Anzeige**

- Ein kleiner Sechseck-Knopf links neben dem Gefechtsknopf. Der Zähler daran zeigt, wie viele Gruppen verborgen sind, ein grüner Haken heißt alle fünf. Ohne Zähler und mit offenem Auge ist nichts verborgen.
- Ein Klick klappt die Card mit den fünf Checkboxen auf, der Griff unten klappt sie wieder zu. Jede Checkbox wirkt sofort.
- Hinter dem Zahnrad: Transparenz von 0 bis 70 %, Design „Modern“ oder „Klassik“ und die Wahl zwischen „Kompakt“ (nur der Knopf) und „Erweitert“ (eine Leiste mit Zähler und Knöpfen). „Alles zurücksetzen“ stellt Platz, Aussehen und die Haken zurück. Danach ist nichts mehr verborgen, drück es also nicht mitten in der Aufnahme.

**Bedienung**

- Strg+4 (die 4 über den Buchstaben) blendet die Anzeige aus und wieder ein. So ist sie in der Aufnahme nicht im Bild. Was verborgen ist, bleibt dabei verborgen.
- Strg-Taste halten und die Anzeige mit der linken Maustaste ziehen.

**Deine Daten**

Deine Einstellungen speichert der Mod in `mods\configs\incognito-for-screen-recording\display.json`. Die echten Werte merkt er sich nur, solange das Spiel läuft, um sie nach dem Abschalten einer Gruppe wieder zu zeigen. Er schreibt sie in keine Datei und in kein Log. Ins Netz geht der Mod nicht.

Die Anzeige spricht Deutsch oder Englisch, je nach Sprache deines Spiels. Schrift des Designs „Modern“: Inter (SIL Open Font License 1.1).

## Screenshots

| Klassik | Modern |
|:---:|:---:|
| **Zugeklappt, „Kompakt“ und „Erweitert“**<br>![Der Knopf und die Leiste im Design „Klassik“](screenshots/mod-publication/classic-theme_folded.png) | **Zugeklappt, „Kompakt“ und „Erweitert“**<br>![Der Knopf und die Leiste im Design „Modern“](screenshots/mod-publication/modern-theme_folded.png) |
| **Card, aufgeklappt**<br>![Die Card im Design „Klassik“, aufgeklappt](screenshots/mod-publication/classic-theme_open.png) | **Card, aufgeklappt**<br>![Die Card im Design „Modern“, aufgeklappt](screenshots/mod-publication/modern-theme_open.png) |
| **Einstellungen**<br>![Die Einstellungen im Design „Klassik“](screenshots/mod-publication/classic-theme_settings.png) | **Einstellungen**<br>![Die Einstellungen im Design „Modern“](screenshots/mod-publication/modern-theme_settings.png) |

</details>

<details>
<summary>English</summary>

## Installation

1. Close World of Tanks.
2. Download the newest `incognito-for-screen-recording.<version>.wotmod` from the [releases page](https://github.com/wot-mods/incognito-for-screen-recording/releases) and copy it into `World_of_Tanks\mods\<game version>\`. That's the folder named after your game version.
3. Start the game. The mod says hi with a short message in the garage, so you know it's running. If your game version doesn't match, it stays off.

Update: swap the old `.wotmod` for the new one. Want it gone? Just delete the `.wotmod`. Your settings live in `World_of_Tanks\mods\configs\incognito-for-screen-recording\`, you can delete that folder too.

## Description

Record your game without your clan, your balance or other players' names ending up in the video: the mod replaces them with placeholders, in the garage, in battle and in the battle results. Nothing to blur afterwards.

There's a [short video on YouTube](https://youtu.be/c7tvxWtDDtE) about the mod.

**What it hides** (five groups, each with its own switch)

- **User info:** your premium days, the friends online and the battles of the session
- **Clan info:** the clan tag next to your name, the clan emblem in the menu and the name and window title of the clan chat. In battle and in the results your clan tag is gone, also from your clan mates.
- **Credits:** bonds, gold, credits and free XP (two dashes instead of the number) and the number of your personal reserves
- **Server info:** the name of the server
- **All players:** in battle, in the battle chat and in the battle results all other players are called "Player 1", "Player 2" and so on, and all clan tags are gone. Each player keeps their number for the whole battle. Bots keep their names, since there's no player behind them. In the lobby the same goes for contacts, chats and your platoon, with their own numbers: "Player 2" in a chat isn't necessarily "Player 2" in battle. In Onslaught this can hide the game's anonymizer indicator.

**Good to know**

- After installing, nothing is hidden yet. Tick the boxes in the card for what you want to hide. Your choice stays after a restart.
- Your own name always stays visible. Mods are not allowed to hide it.
- The mod only changes what your screen shows. Account, chat and platoon keep working as before, and other players see you as always.
- It works in the garage (header, footer, menu), in battle (player lists, chat, messages), in the battle results with the team table and in contacts, chats and the platoon. In other windows such as the account overview, the service record, the shop and the clan portal it hides nothing.
- What someone types into the chat stays. The mod only replaces the name in front of the message.
- Contacts and chats pick up a new checkbox only when you open the window again, but then for older chat lines too. So tick the boxes before you record.
- Some tooltips still show the real values. While recording, don't hover over server, contacts, session statistics and WoT Plus, and don't click your name.
- While "Credits" is hidden, clicking a currency opens nothing.
- No message in the garage means no protection. If your game version doesn't match, the mod stays off and nothing is hidden. Don't record then.
- If the mod can no longer hide a group after a game update, it tells you: with a red message and a warning sign on the display.

**The display**

- A small hexagon button left of the battle button. Its badge shows how many groups are hidden, a green check means all five. No badge and an open eye mean nothing is hidden.
- A click unfolds the card with the five checkboxes, the handle at the bottom folds it again. Each checkbox works at once.
- Behind the gear: transparency from 0 to 70%, theme "Modern" or "Classic", and the choice between "Compact" (just the button) and "Expanded" (a strip with the count and buttons). "Reset all" puts place, look and the checkboxes back. After that nothing is hidden, so don't hit it in the middle of a recording.

**Controls**

- Ctrl+4 (the 4 above the letters) hides the display and shows it again, so it stays out of your recording. What is hidden stays hidden.
- Hold Ctrl and drag the display with the left mouse button.

**Your data**

The mod keeps your settings in `mods\configs\incognito-for-screen-recording\display.json`. It remembers the real values only while the game runs, to show them again when you switch a group off. It writes them to no file and no log. The mod doesn't go online.

The display speaks German or English, depending on your game's language. Font of the "Modern" theme: Inter (SIL Open Font License 1.1).

## Screenshots

| Classic | Modern |
|:---:|:---:|
| **Folded, "Compact" and "Expanded"**<br>![The button and the strip in the theme "Classic"](screenshots/mod-publication/classic-theme_folded.png) | **Folded, "Compact" and "Expanded"**<br>![The button and the strip in the theme "Modern"](screenshots/mod-publication/modern-theme_folded.png) |
| **Card, open**<br>![The card in the theme "Classic", open](screenshots/mod-publication/classic-theme_open.png) | **Card, open**<br>![The card in the theme "Modern", open](screenshots/mod-publication/modern-theme_open.png) |
| **Settings**<br>![The settings in the theme "Classic"](screenshots/mod-publication/classic-theme_settings.png) | **Settings**<br>![The settings in the theme "Modern"](screenshots/mod-publication/modern-theme_settings.png) |

</details>

<details>
<summary>Русский</summary>

## Установка

1. Закрой World of Tanks.
2. Скачай самый новый файл `incognito-for-screen-recording.<версия>.wotmod` со [страницы релизов](https://github.com/wot-mods/incognito-for-screen-recording/releases) и скопируй его в папку `World_of_Tanks\mods\<версия игры>\`. Это папка с номером твоей версии игры.
3. Запусти игру. В ангаре появится короткое сообщение от мода: значит, он работает. Если версия игры не подходит, мод не включится.

Обновление: замени старый файл `.wotmod` новым. Хочешь убрать мод? Просто удали файл `.wotmod`. Твои настройки лежат в `World_of_Tanks\mods\configs\incognito-for-screen-recording\`, эту папку тоже можно удалить.

## Описание

Записывай игру так, чтобы в видео не попали твой клан, баланс и ники других игроков: мод заменяет их заглушками в ангаре, в бою и в результатах боя. Потом ничего не нужно замазывать.

О моде есть [короткое видео на YouTube](https://youtu.be/c7tvxWtDDtE).

**Что он скрывает** (пять групп, каждая включается отдельно)

- **User info:** дни премиума, друзья в сети и бои за сессию
- **Clan info:** тег клана рядом с ником, эмблема клана в меню, а также название и заголовок окна кланового чата. В бою и в результатах тег твоего клана пропадает, в том числе у соклановцев.
- **Credits:** боны, золото, кредиты и свободный опыт (два штриха вместо числа) и число личных резервов
- **Server info:** название сервера
- **All players:** в бою, в боевом чате и в результатах боя все остальные игроки называются «Player 1», «Player 2» и так далее, а все теги кланов пропадают. У каждого игрока свой номер на весь бой. Боты сохраняют свои имена, ведь за ними не стоит игрок. В лобби то же самое действует для контактов, чатов и твоего взвода, но со своими номерами: «Player 2» в чате не обязательно «Player 2» в бою. В режиме «Натиск» это может скрыть игровой значок анонимайзера.

**Что стоит знать**

- Сразу после установки ничего не скрыто. Отметь в карточке флажками то, что хочешь скрыть. Твой выбор сохраняется и после перезапуска.
- Твой собственный ник всегда остаётся видимым. Модам запрещено его скрывать.
- Мод меняет только то, что показывает твой экран. Аккаунт, чат и взвод работают как обычно, а другие игроки видят тебя как всегда.
- Он работает в ангаре (верхняя панель, нижняя панель, меню), в бою (списки игроков, чат, сообщения), в результатах боя с командной таблицей и в контактах, чатах и взводе. В других окнах, например в обзоре аккаунта, послужном списке, магазине и на портале клана, он ничего не скрывает.
- То, что кто-то пишет в чат, остаётся как есть. Мод заменяет только ник перед сообщением.
- Контакты и чаты подхватывают новый флажок, только когда ты заново откроешь окно, зато тогда и для старых строк чата. Так что ставь флажки до начала записи.
- Некоторые подсказки всё ещё показывают настоящие значения. Во время записи не наводи мышь на сервер, контакты, статистику сессии и WoT Plus и не нажимай на свой ник.
- Пока группа «Credits» скрыта, клик по валюте ничего не открывает.
- Нет сообщения в ангаре: нет защиты. Если версия игры не подходит, мод не включится и ничего не скроет. Тогда лучше не записывать.
- Если после обновления игры мод больше не может скрыть какую-то группу, он скажет об этом: красным сообщением и знаком предупреждения на индикаторе.

**Индикатор**

- Маленькая шестиугольная кнопка слева от кнопки «В бой». Значок на ней показывает, сколько групп скрыто, зелёная галочка значит все пять. Без значка и с открытым глазом ничего не скрыто.
- Клик раскрывает карточку с пятью флажками, ручка внизу сворачивает её. Каждый флажок действует сразу.
- За шестерёнкой: прозрачность от 0 до 70 %, оформление «Modern» или «Classic» и выбор между «Compact» (только кнопка) и «Expanded» (полоса со счётчиком и кнопками). «Reset all» возвращает место, вид и флажки. После этого ничего не скрыто, так что не нажимай его посреди записи.

**Управление**

- Ctrl+4 (цифра 4 над буквами) прячет индикатор и показывает его снова, чтобы он не попал в запись. Скрытое остаётся скрытым.
- Удерживай Ctrl и перетаскивай индикатор левой кнопкой мыши.

**Твои данные**

Настройки мод хранит в `mods\configs\incognito-for-screen-recording\display.json`. Настоящие значения он помнит, только пока игра запущена, чтобы показать их снова, когда ты выключишь группу. Он не пишет их ни в файл, ни в лог. В сеть мод не выходит.

Индикатор говорит по-немецки или по-английски, в зависимости от языка игры. Шрифт оформления «Modern»: Inter (SIL Open Font License 1.1).

## Скриншоты

| Classic | Modern |
|:---:|:---:|
| **Свёрнут, «Compact» и «Expanded»**<br>![Кнопка и полоса в оформлении «Classic»](screenshots/mod-publication/classic-theme_folded.png) | **Свёрнут, «Compact» и «Expanded»**<br>![Кнопка и полоса в оформлении «Modern»](screenshots/mod-publication/modern-theme_folded.png) |
| **Карточка, раскрыта**<br>![Карточка в оформлении «Classic», раскрыта](screenshots/mod-publication/classic-theme_open.png) | **Карточка, раскрыта**<br>![Карточка в оформлении «Modern», раскрыта](screenshots/mod-publication/modern-theme_open.png) |
| **Настройки**<br>![Настройки в оформлении «Classic»](screenshots/mod-publication/classic-theme_settings.png) | **Настройки**<br>![Настройки в оформлении «Modern»](screenshots/mod-publication/modern-theme_settings.png) |

</details>
