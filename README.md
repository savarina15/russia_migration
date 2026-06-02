Название: Russia Migration — построение матрицы миграций для VGsim

Краткое описание:
Утилиты для расчёта матриц миграции между регионами России и экспорта их в симулятор VGsim.
Поддерживаемые формулы: степенная и экспоненциальная гравитационные модели, модель туристической привлекательности 

Файлы и модульная структура:
region_data_loader.py — загрузка данных регионов из CSV; возвращает dict с ключами names, population, coords и т.д.
migration_formulas.py — реализации формул расчёта потоков (функции: gravity_power, gravity_exponential, attractiveness).
create_migration_matrix.py — собирает матрицу по выбранной формуле, нормализирует матрицу.
run_migration.py — пример запуска: вычисление матрицы и установка её в VGsim.
russian_regions.csv — исходные данные регионов (Формат CSV).

Быстрый расчёт и печать матрицы:
python run_migration.py

Параметры:
formula_name — строка; имя формулы (см. migration_formulas.py)
formula_params — dict с параметрами (например, {'beta':2.0})

Выводы:
Скрипты печатают базовые статистики: форма матрицы, min/max/mean, примеры подматриц.
После set_migration_matrix_to_vgsim можно смотреть simulator.migration_probability.


Автор: Савельева Арина
