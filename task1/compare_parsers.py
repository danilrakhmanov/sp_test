"""
Сравнение производительности многопоточного и асинхронного парсеров
Автор: Рахманов Данил, гр. 4321-23
"""

import time
import psutil
from threaded_parser import ThreadedParser
from async_parser import AsyncParser
import asyncio


def compare_parsers():
    """Сравнивает многопоточный и асинхронный парсеры"""
    
    # Тестовые URL
    test_urls = [
        "https://dental-first.ru/catalog",
        "https://dental-first.ru/catalog?page=2",
        "https://dental-first.ru/catalog?page=3",
        "https://dental-first.ru/catalog?page=4",
        "https://dental-first.ru/catalog?page=5",
    ]
    
    print("=" * 60)
    print("СРАВНЕНИЕ МНОГОПОТОЧНОГО И АСИНХРОННОГО ПАРСЕРОВ")
    print("=" * 60)
    
    # Тестируем многопоточный парсер
    print("\n--- Многопоточный парсер ---")
    threaded_parser = ThreadedParser()
    threaded_results = threaded_parser.run(test_urls, num_threads=4)
    
    # Тестируем асинхронный парсер
    print("\n--- Асинхронный парсер ---")
    async def run_async():
        async_parser = AsyncParser()
        return await async_parser.run(test_urls, max_concurrent=10)
    
    async_results = asyncio.run(run_async())
    
    # Выводим сравнительную таблицу
    print("\n" + "=" * 60)
    print("РЕЗУЛЬТАТЫ СРАВНЕНИЯ")
    print("=" * 60)
    print(f"{'Параметр':<25} {'Многопоточный':<15} {'Асинхронный':<15}")
    print("-" * 60)
    print(f"{'Время (сек)':<25} {threaded_results['time']:<15.2f} {async_results['time']:<15.2f}")
    print(f"{'Память (MB)':<25} {threaded_results['memory']:<15.2f} {async_results['memory']:<15.2f}")
    print(f"{'Товаров найдено':<25} {threaded_results['product_count']:<15} {async_results['product_count']:<15}")
    print(f"{'Суммарная стоимость':<25} {threaded_results['total_price']:<15.2f} {async_results['total_price']:<15.2f}")
    
    # Определяем победителя
    print("\n" + "=" * 60)
    print("ВЫВОДЫ")
    print("=" * 60)
    
    if threaded_results['time'] < async_results['time']:
        time_winner = "Многопоточный"
        time_diff = (async_results['time'] - threaded_results['time']) / async_results['time'] * 100
    else:
        time_winner = "Асинхронный"
        time_diff = (threaded_results['time'] - async_results['time']) / threaded_results['time'] * 100
    
    if threaded_results['memory'] < async_results['memory']:
        memory_winner = "Многопоточный"
        memory_diff = (async_results['memory'] - threaded_results['memory']) / async_results['memory'] * 100
    else:
        memory_winner = "Асинхронный"
        memory_diff = (threaded_results['memory'] - async_results['memory']) / threaded_results['memory'] * 100
    
    print(f"По времени выполнения быстрее: {time_winner} на {time_diff:.1f}%")
    print(f"По потреблению памяти эффективнее: {memory_winner} на {memory_diff:.1f}%")
    
    print("\nОптимальный вариант для асинхронного кода:")
    print("- Использование asyncio.Semaphore для ограничения одновременных запросов")
    print("- aiohttp.ClientSession для повторного использования соединений")
    print("- asyncio.gather для параллельного выполнения задач")


if __name__ == "__main__":
    compare_parsers()
