import numpy as np

class MigrationCalculator:
    """
    Класс для расчета миграции между регионами по различным формулам.
    
    Содержит статические методы, реализующие различные модели миграции.
    Каждый метод возвращает относительный вес направления i -> j,
    который затем используется при построении полной матрицы миграций.
    Итоговая вероятность миграции получается после нормализации матрицы.
    """
    
    @staticmethod
    def gravity_model_power(distance, beta=1.0):
        """
        Гравитационная степенная модель миграции.
        
        Вычисляет относительный вес направления на основе расстояния
        по степенному закону: вес = 1 / distance^beta.
        
        Parameters:
        distance : float
            Расстояние между регионами
        beta : float
            Показатель степени, определяющий скорость убывания
            привлекательности с расстоянием (по умолчанию 1.0)
            
        Returns:
        float
            Относительный вес направления
        """
        if distance == 0:
            return 1e-10
        return 1 / (distance**beta)
    
    
    @staticmethod
    def gravity_model_exponential(distance, beta=82.0):
        """
        Гравитационная модель с экспоненциальным затуханием по расстоянию.
        
        Вычисляет относительный вес направления на основе расстояния
        по экспоненциальному закону: вес = 1 / exp(distance/beta).
        
        Parameters:
        distance : float
            Расстояние между регионами
        beta : float
            Характерное расстояние, на котором вес уменьшается в e раз (по умолчанию 82.0)
        Returns:
        float
            Относительный вес направления
        """
        if distance == 0:
            return 1e-10
        return 1 / np.exp(distance/beta)
    
    @staticmethod
    def attractiveness_model(attractiveness_j):
        """
        Модель миграции на основе туристической привлекательности региона j.
        
        Возвращает в качестве веса непосредственно значение
        индекса туристической привлекательности целевого региона.
        
        Parameters:
        attractiveness_j : float or None
            Индекс туристической привлекательности целевого региона
            (значение от 0 до 1). Если None, возвращается минимальный вес.
            
        Returns:
        float
            Относительный вес направления (чем больше, тем привлекательнее)
        """
        if attractiveness_j is None:
            return 1e-10
        return max(attractiveness_j, 1e-10)


def normalize_migration_matrix(matrix):
    """
    Нормализация матрицы миграций.
    
    Метод нормализации:
    Сохраняет диагональные элементы (вероятность остаться в регионе).
    Внедиагональные элементы масштабируются так, чтобы их сумма в строке
    равнялась (1 - diag), где diag' — диагональное значение.
    При этом сохраняются исходные пропорции между внедиагональными элементами.

    Parameters:
    matrix : np.ndarray
        Исходная матрица миграций размером K x K, где K — количество
        регионов. Диагональные элементы содержат вероятность остаться
        в регионе, внедиагональные — относительные веса направлений.

    Returns:
    np.ndarray
        Нормализованная матрица (сумма каждой строки = 1)
    """
    num_regions = matrix.shape[0]
    normalized = np.zeros_like(matrix)
    for i in range(num_regions):
        diag = matrix[i, i]
        if diag < 0:
            diag = 0.0
        elif diag > 1:
            diag = 1.0
        normalized[i, i] = diag
        off_diag_sum = matrix[i].sum() - matrix[i, i]
        if off_diag_sum > 0:
            scale = (1.0 - diag) / off_diag_sum
        else:
            scale = 0.0
        for j in range(num_regions):
            if i != j:
                normalized[i, j] = matrix[i, j] * scale
    return normalized
