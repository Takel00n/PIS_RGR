"""BPMN-діаграми ReleasePulse у вертикальному компонуванні (для книжкової сторінки).

Доріжки ролей — стовпці, процес іде згори вниз; пул системи / зовнішніх джерел — ліворуч,
обмін з ним показано горизонтальними потоками повідомлень.
Запуск: python bpmn.py  ->  bpmn_as_is.png, bpmn_to_be.png, bpmn_update.png
"""
from bpmn_engine import ER, TH, TW, VDiagram

SYSW, LX0, LW = 1.3, 3.6, 4.6          # ширина пулу системи, початок доріжок, ширина доріжки
MK, AR, HD = LX0 + 2.3, LX0 + LW + 2.3, LX0 + 2 * LW + 2.3   # центри доріжок
LANES3 = [(LX0, LW, "Маркетолог"), (LX0 + LW, LW, "A&R-менеджер"), (LX0 + 2 * LW, LW, "Керівник лейблу")]


def text(d, x, y, t, ha="left"):
    d.ax.text(x, y, t, ha=ha, va="center", fontsize=10.5, zorder=4)


# ===================== AS-IS =====================
H = 20.9
W = LX0 + 3 * LW
d = VDiagram(W + 0.2, H + 0.2)
d.vblackbox("SRC", 0, 0, SYSW, H, "Зовнішні джерела: Spotify Charts, сайти Deezer / Discogs, рекламні кабінети")
d.vpool(LX0, 0, 3 * LW, H, "Музичний лейбл", LANES3)
d.event("S", MK, 1.9, "start"); d.side_label("S", "Потрібна оцінка\nрелізу")
d.task("M1", MK, 3.4, "Вивантажити CSV\nчартів по кожному\nрегіону")
d.task("M2", MK, 5.25, "Об'єднати файли\nрегіонів в Excel")
d.task("M3", MK, 7.1, "Знайти жанр, лейбл,\nфан-базу артиста\nна сайтах")
d.task("M4", MK, 8.95, "Додати витрати\nз рекламних\nкабінетів")
d.gateway("G1", MK, 10.45)
text(d, MK + 0.6, 9.85, "Є дублікати\nчи помилки?")
d.task("M5", MK, 11.95, "Виправити дані\nвручну")
d.task("A1", AR, 11.95, "Порівняти артиста\nз конкурентами\nжанру")
d.task("A2", AR, 13.8, "Підготувати\nрекомендацію щодо\nбюджету і каналів")
d.task("H1", HD, 15.65, "Розглянути\nзведений звіт")
d.gateway("G2", HD, 17.15); d.side_label("G2", "Бюджет\nобґрунтовано?", "l")
d.task("H2", HD, 18.65, "Затвердити\nпромо-план")
d.event("E", HD, 20.1, "end"); d.side_label("E", "Промо-план\nзатверджено")
for a, b in [("S", "M1"), ("M1", "M2"), ("M2", "M3"), ("M3", "M4"), ("M4", "G1")]:
    d.flow(a, b, "b", "t")
d.path([(MK, 10.93), (MK, 11.95 - TH / 2)], "так", (MK + 0.12, 11.15))
d.path([(MK - TW / 2, 11.95), (LX0 + 0.25, 11.95), (LX0 + 0.25, 8.95), (MK - TW / 2, 8.95)])
d.path([(MK + 0.48, 10.45), (AR, 10.45), (AR, 11.95 - TH / 2)], "ні", (AR - 1.2, 10.15))
d.flow("A1", "A2", "b", "t")
d.path([(AR + TW / 2, 13.8 + 0.35), (HD, 13.8 + 0.35), (HD, 15.65 - TH / 2)])
d.flow("H1", "G2", "b", "t")
d.path([(HD, 17.63), (HD, 18.65 - TH / 2)], "так", (HD + 0.12, 17.85))
d.path([(HD + 0.48, 17.15), (W - 0.35, 17.15), (W - 0.35, 13.8 - 0.35), (AR + TW / 2, 13.8 - 0.35)], "ні",
       (HD + 0.6, 16.85))
d.flow("H2", "E", "b", "t")
d.hmessage("M1", "SRC", True, -0.3, "запит чартів")
d.hmessage("M1", "SRC", False, 0.3, "CSV-файли")
d.hmessage("M3", "SRC", True, -0.3, "пошук метаданих")
d.hmessage("M3", "SRC", False, 0.3, "сторінки релізів")
d.save("bpmn_as_is.png")

# ===================== TO-BE =====================
H = 22.0
d = VDiagram(W + 0.2, H + 0.2)
d.vblackbox("SYS", 0, 0, SYSW, H, "ІС ReleasePulse (дашборд + REST API + база даних)")
d.vpool(LX0, 0, 3 * LW, H, "Музичний лейбл", LANES3)
d.event("S", MK, 1.9, "start"); d.side_label("S", "Потрібна оцінка\nрелізу")
d.task("M1", MK, 3.4, "Обрати реліз,\nрегіон і період\nу дашборді")
d.event("C1", MK, 4.95, "msg_catch"); d.side_label("C1", "Отримано метрики\nі статус якості")
d.gateway("G1", MK, 6.3); d.side_label("G1", "Є критичні\nаномалії?", "l")
d.task("M2", MK, 7.75, "Повідомити\nінженера даних")
d.event("C2", MK, 9.3, "msg_catch")
text(d, MK + 0.5, 8.8, "Дані виправлено")
d.task("A1", AR, 10.85, "Запросити\nбенчмарки жанру\nі артистів")
d.event("C3", AR, 12.4, "msg_catch"); d.side_label("C3", "Отримано\nбенчмарки")
d.task("A2", AR, 13.85, "Сформувати\nрекомендацію")
d.task("H1", HD, 15.4, "Переглянути ROI\nканалів і портфель\nлейблу")
d.event("C4", HD, 16.95, "msg_catch"); d.side_label("C4", "Отримано\nзведення")
d.gateway("G2", HD, 18.3); d.side_label("G2", "Бюджет\nобґрунтовано?", "l")
d.task("H2", HD, 19.75, "Внести кампанію\nв систему")
d.event("E", HD, 21.2, "end"); d.side_label("E", "Кампанію\nзатверджено")
for a, b in [("S", "M1"), ("M1", "C1"), ("C1", "G1")]:
    d.flow(a, b, "b", "t")
d.path([(MK, 6.78), (MK, 7.75 - TH / 2)], "так", (MK + 0.12, 7.0))
d.flow("M2", "C2", "b", "t")
d.path([(MK + 0.48, 6.3), (AR - 0.6, 6.3), (AR - 0.6, 10.85 - TH / 2)], "ні", (MK + 0.7, 6.0))
d.path([(MK + ER, 9.3), (AR + 0.6, 9.3), (AR + 0.6, 10.85 - TH / 2)])
d.flow("A1", "C3", "b", "t"); d.flow("C3", "A2", "b", "t")
d.path([(AR + TW / 2, 13.85 + 0.35), (HD, 13.85 + 0.35), (HD, 15.4 - TH / 2)])
d.flow("H1", "C4", "b", "t"); d.flow("C4", "G2", "b", "t")
d.path([(HD, 18.78), (HD, 19.75 - TH / 2)], "так", (HD + 0.12, 19.0))
d.path([(HD + 0.48, 18.3), (W - 0.3, 18.3), (W - 0.3, 13.85 - 0.35), (AR + TW / 2, 13.85 - 0.35)], "ні",
       (HD + 0.6, 18.0))
d.flow("H2", "E", "b", "t")
d.hmessage("M1", "SYS", True, 0, "фільтри")
d.hmessage("C1", "SYS", False, 0, "графіки, DQ")
d.hmessage("M2", "SYS", True, 0, "інцидент")
d.hmessage("C2", "SYS", False, 0, "оновлення")
d.hmessage("A1", "SYS", True, 0, "параметри")
d.hmessage("C3", "SYS", False, 0, "бенчмарки")
d.hmessage("H1", "SYS", True, 0, "запит зведення")
d.hmessage("C4", "SYS", False, 0, "ROI, портфель")
d.hmessage("H2", "SYS", True, 0, "дані кампанії")
d.save("bpmn_to_be.png")

# ===================== Оновлення даних =====================
H = 15.9
W2 = LX0 + 2 * LW
d = VDiagram(W2 + 0.2, H + 0.2)
d.vblackbox("DZ", 0, 0, SYSW, H, "Deezer API")
d.vpool(LX0, 0, 2 * LW, H, "ІС ReleasePulse", [(LX0, LW, "Конвеєр даних"), (LX0 + LW, LW, "Інженер даних")])
d.event("S", MK, 1.9, "timer"); d.side_label("S", "Новий тиждень\nчартів")
d.task("P1", MK, 3.4, "Прочитати новий\nзріз чартів")
d.task("P2", MK, 5.25, "Знайти нові треки\nв Deezer")
d.task("P3", MK, 7.1, "Записати дані\nв БД")
d.task("P4", MK, 8.95, "Виконати перевірки\nякості DQ1–DQ4")
d.gateway("G", MK, 10.45); d.side_label("G", "Є критичні\nпомилки?", "l")
d.event("E1", MK, 11.85, "end"); d.side_label("E1", "Дані\nоновлено", "l")
d.task("D1", AR, 11.85, "Переглянути\nжурнал незнайдених\nтреків")
d.task("D2", AR, 13.7, "Виправити дані\nі перезапустити\nзавантаження")
d.event("E2", AR, 15.1, "end"); d.side_label("E2", "Помилки\nусунено")
for a, b in [("S", "P1"), ("P1", "P2"), ("P2", "P3"), ("P3", "P4"), ("P4", "G")]:
    d.flow(a, b, "b", "t")
d.path([(MK, 10.93), (MK, 11.85 - ER)], "ні", (MK + 0.12, 11.2))
d.path([(MK + 0.48, 10.45), (AR, 10.45), (AR, 11.85 - TH / 2)], "так", (MK + 0.7, 10.15))
d.flow("D1", "D2", "b", "t"); d.flow("D2", "E2", "b", "t")
d.hmessage("P2", "DZ", True, -0.3, "пошук треку")
d.hmessage("P2", "DZ", False, 0.3, "метадані (JSON)")
d.save("bpmn_update.png")
