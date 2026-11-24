# -*- coding: utf-8 -*-
"""Быстрая проверка данных бота без Telegram API."""
import wishes as W

assert set(range(1, 11)) == set(W.TICKET_EMOJIS.keys())

for n in range(1, 11):
    txt = W.RESULT_TEMPLATE.format(number=n, emoji=W.TICKET_EMOJIS[n])
    assert "Поздравляю, Вы зарегистрированы на Новогоднюю Распродажу" in txt
    assert str(n) in txt

# во всех пожеланиях — обращение на Вы с большой буквы
all_wishes = W.HEALTH_WISHES + W.HAPPY_WISHES + W.SUCCESS_WISHES
assert len(all_wishes) >= 15
for w in all_wishes:
    assert "Вы" in w or "Вам" in w or "Ваш" in w or "Вас" in w or "Вами" in w, w

print("ALL OK")
print(W.RESULT_TEMPLATE.format(number=7, emoji=W.TICKET_EMOJIS[7]))
