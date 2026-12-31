# GroTTesque — История Таласса

Неофициальная фан-страница концептуальной саги группы **GroTTesque**: повествование по главам, за каждой главой — песня (YouTube) и её текст.

**Сайт:** https://raptar212.github.io/grottesque-talass/
**Плейлист целиком:** https://www.youtube.com/watch?v=QHpOfRYAWlM&list=PLZDij8LsVmKh4p9rK9o4f7qxWw3FL9GYT

### Ссылки GroTTesque

- YouTube: https://www.youtube.com/@GroTTesque
- ВКонтакте: https://vk.com/industrialsteamoff
- Telegram: https://t.me/GroTTesque_official
- Яндекс Музыка: https://music.yandex.ru/artist/4588682
- Instagram: https://instagram.com/grottesque_band
- Вики «Архив Таласса»: https://arhiv-talassa.fandom.com/ru/wiki/Архив_Таласса_Вики
- Boosty: https://boosty.to/grottesque
- DonationAlerts: https://donationalerts.com/r/grottesque

Музыка, тексты песен, описания, либретто и арт принадлежат их авторам — группе GroTTesque и художникам. Пересказ сюжета опирается на песни и официальные тексты группы (либретто, разборы сюжета).

## Как устроено

| Путь | Что это |
|---|---|
| `notes/00 - История Таласса.md` | Повествование по актам и главам; `[[NN - Песня\|...]]` в начале главы привязывает к ней песни |
| `notes/NN - Песня.md` | Ссылка на YouTube (вторая ссылка в той же строке — «Оригинал» рядом с плеером), описание, текст с репликами `==🟣Исполнитель:==` |
| `notes/fan/NN - Название.md` | Фанатские песни: первая строка — пояснение (можно пустую), дальше текст в том же формате. Листаются в разделе «Фанатские перепевы» |
| `notes/new-year/` | Новогодняя песня (одна заметка, тот же формат). Видео «Новогодняя рекурсия» по годам — список `RECURSIONS` в `build_talass.py` |
| `videos/` | Свои ролики: `20 Подпись.mp4` и обложка `20 Подпись.jpg` встают под видео песни 20 |
| `images/` | Картины. `05.jpg`, `05-2.jpg`, `05 Подпись.jpg` — встают под видео песни 05 (текст после номера — подпись). Без номера — в «Галерею» под «Голосами саги» |
| `build_talass.py` | Собирает `index.html` из `notes/`, `images/` и `videos/`. Рассказы между песнями — список `STORIES` в нём |
| `fonts/` | Шрифты: Kelly Slab для логотипа, Oranienbaum для заголовков, Caveat для пометок на письме (лицензия OFL) |
| `hero.webp` | Эмблема группы на первом экране. Оттенки актов — `TINTS` в `build_talass.py` |
| `gear.webp` | Шестерня с логотипом вместо полосы прокрутки |
| `letter.webp` | Мятый лист под письмом отца в песне 04 |
| `letter_notes.py` | Пометки на полях письма: три шифра, зачёркнутые догадки, кляксы |
| `index.html` | Готовая страница (её и показывает GitHub Pages) |

## Обновить сайт

Нужен Python с Pillow (`pip install pillow`): генератор берёт из картин их размеры.

```
python build_talass.py
git add -A && git commit -m "..." && git push
```

Через минуту-две GitHub Pages покажет новую версию.
