# Симулятор формирования цифрового изображения (модель камеры)

Интерактивное приложение, моделирующее полный тракт цифровой камеры: от радиантности сцены до итогового sRGB-изображения. Каждый этап имеет настраиваемые параметры, показывает промежуточные числа, графики и изображения. Архитектура модульная — новый этап добавляется одним файлом.

## Структура проекта

```
camera_sim/
  app.py                  главное Streamlit-приложение
  requirements.txt        зависимости
  README.md               этот файл
  EXPLANATION.md          полная расшифровка всех формул и функций
  pipeline/
    __init__.py
    base.py               базовый класс этапа и утилиты
    registry.py           список этапов и запуск конвейера
    scene.py              этап 1: сцена
    lens.py               этап 2: объектив
    olpf.py               этап 3: оптический НЧ-фильтр
    cfa.py                этап 4: фильтр Байера
    sensor.py             этап 5: сенсор и шумы
    gain.py               этап 6: усиление (ISO)
    adc.py                этап 7: АЦП
    demosaic.py           этап 8: дебайеризация
    white_balance.py      этап 9: баланс белого
    ccm.py                этап 10: цветокоррекция
    gamma.py              этап 11: гамма / sRGB
```

## Установка и запуск (локально)

1. Установить Python 3.10+.
2. В папке проекта создать и активировать виртуальное окружение:
   - Windows: `python -m venv venv` затем `venv\Scripts\activate`
   - Linux/macOS: `python3 -m venv venv` затем `source venv/bin/activate`
3. Установить зависимости: `pip install -r requirements.txt`
4. Запустить: `streamlit run app.py`
5. Браузер откроется на `http://localhost:8501`.

## Как пользоваться

Слева — панель параметров, сгруппированная по этапам. Меняйте ползунки и сразу видите изменение итогового изображения справа. Ниже раскрываются панели каждого этапа с промежуточным изображением, таблицей метрик и графиками.

## Как добавить новый этап (расширяемость)

1. Создать файл в `pipeline/`, например `pipeline/my_stage.py`, и описать класс-наследник `Stage`: задать `name`, `label`, метод `params()` (список параметров через `make_param` / `make_choice`) и метод `process(self, ctx, p)`, который читает и пишет ключи словаря `ctx` и возвращает словарь с ключами `preview`, `metrics`, `figures`.
2. Импортировать класс в `pipeline/registry.py` и вставить его экземпляр в список функции `build_pipeline()` на нужную позицию.
3. Перезапустить приложение. Панель параметров и панель промежуточного результата появятся автоматически.

## Публикация на GitHub

1. Создать репозиторий на GitHub (без README, чтобы избежать конфликта).
2. В папке проекта:
   - `git init`
   - `git add .`
   - `git commit -m "Camera image formation simulator"`
   - `git branch -M main`
   - `git remote add origin https://github.com/USERNAME/REPO.git`
   - `git push -u origin main`

## Развёртывание в облаке (Streamlit Community Cloud)

1. Залить проект на GitHub (см. выше). В корне должны быть `app.py` и `requirements.txt`.
2. Зайти на `share.streamlit.io`, войти через GitHub.
3. Нажать `New app`, выбрать репозиторий, ветку `main`, главный файл `app.py`.
4. Нажать `Deploy`. Через минуту приложение получит публичную ссылку, которую можно вставить в отчёт.

## Развёртывание через Docker (опционально)

Создать `Dockerfile`:

```
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

Сборка и запуск: `docker build -t camera-sim .` затем `docker run -p 8501:8501 camera-sim`.
