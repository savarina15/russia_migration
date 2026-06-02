import numpy as np
import pandas as pd
from VGsim import Simulator

from .migration_formulas import MigrationCalculator, normalize_migration_matrix
from .region_data_loader import load_region_data_from_csv

def calculate_migration_rate(region_i, region_j, region_data, 
                           formula_name='gravity_power', 
                           formula_params=None):
    """
    Расчет миграции между двумя регионами с использованием выбранной формулы.
    
    Parameters:
    region_i : int
        Индекс исходного региона
    region_j : int
        Индекс целевого региона
    region_data : dict
        Данные по регионам
    formula_name : str
        Название формулы для расчета:
        - 'gravity_power': степенная гравитационная модель
        - 'gravity_exponential': экспоненциальная гравитационная модель
        - 'attractiveness': модель на основе туристической привлекательности
    formula_params : dict
        Параметры для выбранной формулы
        
    Returns:
    float
        Относительный вес направления i -> j
    """
    distance = region_data['distances'][region_i][region_j]
    
    if distance == 0:
        return 1e-10
    
    if formula_params is None:
        formula_params = {}
    
    if formula_name == 'gravity_power':
        beta = formula_params.get('beta', 1.0)
        return MigrationCalculator.gravity_model_power(distance, beta=beta)
    
    elif formula_name == 'gravity_exponential':
        beta = formula_params.get('beta', 1.0)
        return MigrationCalculator.gravity_model_exponential(distance, beta=beta)
    
    elif formula_name == 'attractiveness':
        attractiveness_j = region_data['tourist_attractiveness_index'][region_j]
        return MigrationCalculator.attractiveness_model(attractiveness_j)
    
    else:
        print(f"Предупреждение: неизвестная формула '{formula_name}'. Используем степенную гравитационную модель.")
        return MigrationCalculator.gravity_model_power(distance, beta=beta)


def set_migration_matrix_to_vgsim(simulator, migration_matrix, source=None, target=None):
    """
    Устанавливает матрицу миграций в симулятор VGsim.
    
    Parameters:
    simulator : VGsim.Simulator
        Экземпляр симулятора VGsim
    migration_matrix : np.ndarray
        Матрица миграций (K x K, где K - количество популяций)
    source : int or list or None
        Исходная популяция или список популяций (None для всех)
    target : int or list or None
        Целевая популяция или список популяций (None для всех)
    
    Raises:
    ValueError
        Если размеры матрицы не совпадают с количеством популяций
    """
    
    pop_num = simulator.populations_number
    if migration_matrix.shape[0] != pop_num or migration_matrix.shape[1] != pop_num:
        raise ValueError(f"Размер матрицы миграций {migration_matrix.shape} не совпадает с количеством популяций {pop_num}")
    
    if isinstance(source, int):
        populations_1 = [source]
    elif source is not None:
        populations_1 = source
    else:
        populations_1 = range(pop_num)
    
    if isinstance(target, int):
        populations_2 = [target]
    elif target is not None:
        populations_2 = target
    else:
        populations_2 = range(pop_num)
    
    for pn1 in populations_1:
        for pn2 in populations_2:
            mig_prob = migration_matrix[pn1, pn2]
            simulator.set_migration_probability(mig_prob, pn1, pn2)
 

def create_migration_matrix(region_data,
                          formula_name='gravity_power',
                          formula_params=None):
    """
    Создает полную матрицу миграций для всех регионов.
    
    Parameters:
    region_data : dict
        Данные по регионам
    formula_name : str
        Название формулы для расчета
    formula_params : dict
        Параметры для выбранной формулы
        
    Returns:
    np.ndarray
        Матрица миграций
    """
    num_regions = len(region_data['population'])
    migration_matrix = np.zeros((num_regions, num_regions))
    leave_probs = np.zeros(num_regions)
    for i in range(num_regions):
        if region_data['tourists_sent_2024'][i] is not None:
            leave_probs[i] = region_data['tourists_sent_2024'][i] / region_data['population'][i]
        else:
            leave_probs[i] = 0.0
    
    for i in range(num_regions):
        for j in range(num_regions):
            if i != j:
                migration_matrix[i][j] = calculate_migration_rate(
                    i, j, region_data, 
                    formula_name=formula_name,
                    formula_params=formula_params
                )
            if i == j:
                migration_matrix[i][j] = 1.0 - leave_probs[i]
    
    migration_matrix = normalize_migration_matrix(migration_matrix)
    return migration_matrix
