"""
Исполняемый файл для построения матрицы миграции между регионами России
и её интеграции с симулятором VGsim.

Загружает данные из CSV, создаёт матрицу миграций по выбранной формуле,
нормализует её и устанавливает в VGsim для дальнейшего эпидемиологического
моделирования.
"""

import numpy as np
import sys
import VGsim

from russia_migration import *

sys.path.insert(0, 'Your_path')


csv_path = '/home/arina/projects/migrations/russia_migration/russian_regions.csv'
region_data = load_region_data_from_csv(csv_path)
formulas = [
    {
        'name': 'gravity_power',
        'label': 'Степенная гравитационная модель (beta=1.0)',
        'params': {'beta': 1.0}
    },
    {
        'name': 'gravity_power',
        'label': 'Степенная гравитационная модель (beta=2.0)',
        'params': {'beta': 2.0}
    },
    {
        'name': 'gravity_exponential',
        'label': 'Экспоненциальная гравитационная модель (beta=500.0)',
        'params': {'beta': 500.0}
    },
    {
        'name': 'gravity_exponential',
        'label': 'Экспоненциальная гравитационная модель (beta=100.0)',
        'params': {'beta': 82.0}
    },
    {
        'name': 'attractiveness',
        'label': 'Модель на основе туристической привлекательности',
        'params': {}
    }
]

def print_full_matrix(matrix, region_names, title):
    """
    Выводит матрицу с подписями регионов.
    
    Parameters:
    matrix : np.ndarray
        Матрица миграций
    region_names : list of str
        Названия регионов
    title : str
        Заголовок для вывода
    """
    num_regions = len(region_names)
    
    print(f" {title}")
    
    header = " {:<20}".format("")
    for j in range(num_regions):
        name = region_names[j]
        header += "{:>15.10}".format(name)
    print(header)
    
    for i in range(num_regions):
        name = region_names[i]
        row_str = " {:<5}".format(name)
        for j in range(num_regions):
            value = matrix[i, j]
            if i == j:
                row_str += " [{:8.4f}]".format(value)
            else:
                row_str += "{:>10.2e}".format(value)
        print(row_str)
    
    print("-" * (10 * num_regions + 6))


all_matrices = {}

for formula in formulas:
    name = formula['name']
    label = formula['label']
    params = formula['params']
    
    print(f"\n>>> Расчёт: {label}")
    
    migration_matrix = create_migration_matrix(
        region_data,
        formula_name=name,
        formula_params=params
    )
    
    all_matrices[label] = migration_matrix
    
    print_full_matrix(migration_matrix, region_data['names'], label)



simulator = VGsim.Simulator(
    number_of_sites=1,
    populations_number=len(region_data['names']),
    number_of_susceptible_groups=1
)

for i in range(len(region_data['names'])):
    simulator.set_population_size(int(region_data['population'][i]), population=i)

print(f"Минимальное значение в матрице: {migration_matrix.min()}")
print(f"Максимальное значение в матрице: {migration_matrix.max()}")

set_migration_matrix_to_vgsim(simulator, migration_matrix)

print("\nПример миграций из VGsim (первые 5 популяций):")
mig_prob = simulator.migration_probability

for i in range(5):
    print(f"{i:10d}", end="")
print()

for i in range(5):
    print(f"{i:5d}   ", end="")
    for j in range(5):
        print(f"{mig_prob[i, j]:10.4f}", end="")
    print()