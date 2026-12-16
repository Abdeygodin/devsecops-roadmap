# DevSecOps Roadmap 2026

[Открыть интерактивную карту](https://abdeygodin.github.io/devsecops-roadmap/) · [ИИ-агенты](https://abdeygodin.github.io/devsecops-roadmap/#agents) · [Прогноз на 2027 год](https://abdeygodin.github.io/devsecops-roadmap/#outlook) · [Чек-лист](https://abdeygodin.github.io/devsecops-roadmap/#final-gate) · [Ревью](REVIEW.md)

**v2.1 · 17 декабря 2026**. Один учебный сервис проходит путь от локального API до выпуска и разбора инцидента. В карте 12 этапов, 123 модуля и 7 специализаций. Начать можно с нуля, из разработки, DevOps или SOC.

| Задача | Куда перейти |
| --- | --- |
| Собрать сервис и проверить права на заявки | [P0–P2](https://abdeygodin.github.io/devsecops-roadmap/#phase-0) |
| Настроить проверки CI, Kubernetes и контроль происхождения релиза | [P3–P4](https://abdeygodin.github.io/devsecops-roadmap/#phase-3) |
| Разобрать требования РФ, провести учение и подготовить портфолио | [P5–P6](https://abdeygodin.github.io/devsecops-roadmap/#phase-5) |
| Перейти от сопровождения сервиса к архитектуре и управлению рисками | [M1–S2](https://abdeygodin.github.io/devsecops-roadmap/#growth) |

## Практика с ИИ-агентами

В опросе Stack Overflow 2026 об использовании ИИ на работе сообщили 326 из 385 ответивших DevOps-инженеров. [Расчёт по ролям и источники](analysis/) доступны вместе со скриптом. В [заданиях на 2027 год](https://abdeygodin.github.io/devsecops-roadmap/#outlook) проверь диагноз агента при сбое CI, оцени неофициальное использование ИИ в команде и отрепетируй смену модели.

Сначала [ограничь среду](https://abdeygodin.github.io/devsecops-roadmap/#p1-10) и [проверь патч](https://abdeygodin.github.io/devsecops-roadmap/#p2-9). Затем проверь, что сервер не даст агенту изменить чужую заявку. [Практикум на Python](labs/agent-policy/) работает без сети, модели и API-ключей.

```bash
python3 -B labs/agent-policy/demo.py
python3 -B -m unittest discover -s labs/agent-policy -v
```

## Работа с картой

- Нажми `/` для поиска по модулям и инструментам. `Esc` сбрасывает поиск.
- В чек-листе 12 базовых заданий, 8 заданий по агентам и 20 по специализациям. Номер модуля открывает задание.
- Отметки остаются в браузере. Кнопка копирования создаёт ссылку со снимком прогресса. Ссылки v1.3 поддерживаются, формулировки заданий обновлены.

[![Карта DevSecOps, версия 2.1](docs/roadmap.png)](https://abdeygodin.github.io/devsecops-roadmap/)

## Локальный запуск

Открой `index.html` или запусти из корня репозитория `python3 -m http.server 8000 --bind 127.0.0.1` и перейди на [localhost](http://127.0.0.1:8000/). Сборка не нужна.

Для проверки интерфейса потребуется Node.js и Playwright. Тест читает локальный HTML, запускает браузер с отдельным профилем и не требует запущенного сервера.

```bash
tmp_dir=$(mktemp -d)
npm install --prefix "$tmp_dir" playwright@1.66.0
"$tmp_dir/node_modules/.bin/playwright" install chromium firefox
NODE_PATH="$tmp_dir/node_modules" node tests/roadmap.cjs
NODE_PATH="$tmp_dir/node_modules" BROWSER=firefox node tests/roadmap.cjs
```
