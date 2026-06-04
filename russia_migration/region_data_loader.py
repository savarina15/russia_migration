import os
import numpy as np
import pandas as pd

def load_region_data_from_csv():
    """
    Загружает данные по регионам из CSV файла. 
    
    Колонки в CSV:
    - region_id: идентификатор региона
    - region_name: название региона
    - population: численность населения
    - latitude: широта административного центра (в градусах)
    - longitude: долгота административного центра (в градусах)
    - tourists_sent_2024: число туристов, отправленных турфирмами из региона
      в туры по России в 2024 году (человек)
    - tourist_attractiveness_index: индекс туристической привлекательности
      региона (значение от 0 до 1)

    Расстояния между регионами вычисляются по формуле гаверсинусов,
    которая учитывает сферичность Земли и даёт расстояние
    по кратчайшему пути между двумя точками на сфере.
    Радиус Земли принимается равным 6371 км.
    
    Returns:
    dict
        Словарь с данными по регионам
    """
    module_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(module_dir, 'russian_regions.csv')
    df = pd.read_csv(csv_path)
    
    region_data = {
        'ids': df['region_id'].values,
        'names': df['region_name'].values.tolist(),
        'population': df['population'].values,
        'coordinates': np.column_stack([df['latitude'].values, df['longitude'].values]),
        'tourists_sent_2024' : df['tourists_sent_2024'].replace({pd.NA: None, np.nan: None}).tolist(),
        'tourist_attractiveness_index' : df['tourist_attractiveness_index'].replace({pd.NA: None, np.nan: None}).tolist()
    }
    
    num_regions = len(df)
    distances = np.zeros((num_regions, num_regions))
    
    for i in range(num_regions):
        for j in range(num_regions):
            if i != j:
                lat1, lon1 = np.radians(region_data['coordinates'][i])
                lat2, lon2 = np.radians(region_data['coordinates'][j])
                dlon = lon2 - lon1
                dlat = lat2 - lat1
                a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
                c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
                distance = 6371 * c 
                distances[i][j] = distance
    
    region_data['distances'] = distances
    return region_data