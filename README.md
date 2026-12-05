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
| `notes/NN - Песня.md` | Ссылка на YouTube, описание, текст с репликами `==🟣Исполнитель:==` |
| `images/` | Картины. `05.jpg`, `05-2.jpg`, `05 Подпись.jpg` — встают под видео песни 05 (текст после номера — подпись). Без номера — в «Галерею» в конце |
| `build_talass.py` | Собирает `index.html` из `notes/` и `images/` |
| `index.html` | Готовая страница (её и показывает GitHub Pages) |

## Обновить сайт

Нужен Python с Pillow (`pip install pillow`): генератор берёт из картин их размеры.

```
python build_talass.py
git add -A && git commit -m "..." && git push
```

Через минуту-две GitHub Pages покажет новую версию.
