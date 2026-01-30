"""
Сравнение производительности многопоточного и асинхронного сокет-серверов
Автор: Рахманов Данил, гр. 4321-23
"""

import socket
import threading
import asyncio
import time
import psutil
import os


class SocketTester:
    def __init__(self):
        self.test_files = [f"file_{i}.txt" for i in range(1, 11)]
        
    def test_threaded_server(self, num_requests=100, num_threads=10):
        """Тестирует многопоточный сервер"""
        print(f"\n--- Тестирование многопоточного сервера ---")
        print(f"Запросов: {num_requests}, Потоков: {num_threads}")
        
        start_time = time.time()
        process = psutil.Process()
        start_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        def worker(requests_per_thread):
            for _ in range(requests_per_thread):
                try:
                    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    client_socket.connect(('localhost', 5000))
                    filename = self.test_files[_ % len(self.test_files)]
                    client_socket.send(filename.encode('utf-8'))
                    client_socket.recv(1024)
                    client_socket.close()
                except:
                    pass
        
        requests_per_thread = num_requests // num_threads
        threads = []
        for _ in range(num_threads):
            t = threading.Thread(target=worker, args=(requests_per_thread,))
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        end_time = time.time()
        end_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        results = {
            'time': end_time - start_time,
            'memory': end_memory - start_memory,
            'requests': num_requests
        }
        
        print(f"Время: {results['time']:.2f} сек")
        print(f"Память: {results['memory']:.2f} MB")
        print(f"Запросов/сек: {results['requests'] / results['time']:.2f}")
        
        return results
    
    async def test_async_server(self, num_requests=100, max_concurrent=10):
        """Тестирует асинхронный сервер"""
        print(f"\n--- Тестирование асинхронного сервера ---")
        print(f"Запросов: {num_requests}, Max concurrent: {max_concurrent}")
        
        start_time = time.time()
        process = psutil.Process()
        start_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def send_request(request_num):
            async with semaphore:
                try:
                    reader, writer = await asyncio.open_connection('localhost', 5001)
                    filename = self.test_files[request_num % len(self.test_files)]
                    writer.write(filename.encode('utf-8'))
                    await writer.drain()
                    await reader.read(1024)
                    writer.close()
                    await writer.wait_closed()
                except:
                    pass
        
        tasks = [send_request(i) for i in range(num_requests)]
        await asyncio.gather(*tasks)
        
        end_time = time.time()
        end_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        results = {
            'time': end_time - start_time,
            'memory': end_memory - start_memory,
            'requests': num_requests
        }
        
        print(f"Время: {results['time']:.2f} сек")
        print(f"Память: {results['memory']:.2f} MB")
        print(f"Запросов/сек: {results['requests'] / results['time']:.2f}")
        
        return results
    
    def calculate_min_memory(self, results):
        """Рассчитывает минимальную память для 1000 одновременных запросов"""
        print("\n" + "=" * 60)
        print("РАСЧЕТ МИНИМАЛЬНОЙ ПАМЯТИ ДЛЯ 1000 ОДНОВРЕМЕННЫХ ЗАПРОСОВ")
        print("=" * 60)
        
        # Берем результаты с наибольшей нагрузкой
        max_memory = max(results['threaded']['memory'], results['async']['memory'])
        max_requests = 100  # максимальное количество запросов в тесте
        
        # Экстраполируем на 1000 запросов
        memory_per_request = max_memory / max_requests
        min_memory_1000 = memory_per_request * 1000
        
        print(f"Максимальное потребление памяти: {max_memory:.2f} MB")
        print(f"Память на запрос: {memory_per_request:.4f} MB")
        print(f"Минимальная память для 1000 запросов: {min_memory_1000:.2f} MB")
        
        # Добавляем запас 20%
        recommended_memory = min_memory_1000 * 1.2
        print(f"Рекомендуемая память (с запасом 20%): {recommended_memory:.2f} MB")
        
        return recommended_memory


def main():
    print("=" * 60)
    print("СРАВНЕНИЕ МНОГОПОТОЧНОГО И АСИНХРОННОГО СОКЕТ-СЕРВЕРОВ")
    print("=" * 60)
    
    tester = SocketTester()
    results = {}
    
    # Тестируем с разным количеством запросов
    test_configs = [
        (50, 5),
        (100, 10),
        (200, 20),
    ]
    
    for num_requests, concurrency in test_configs:
        print(f"\n{'=' * 60}")
        print(f"ТЕСТ: {num_requests} запросов, {concurrency} потоков/соединений")
        print(f"{'=' * 60}")
        
        results['threaded'] = tester.test_threaded_server(num_requests, concurrency)
        results['async'] = asyncio.run(tester.test_async_server(num_requests, concurrency))
        
        # Сравнительная таблица
        print(f"\n{'Параметр':<20} {'Многопоточный':<15} {'Асинхронный':<15}")
        print("-" * 60)
        print(f"{'Время (сек)':<20} {results['threaded']['time']:<15.2f} {results['async']['time']:<15.2f}")
        print(f"{'Память (MB)':<20} {results['threaded']['memory']:<15.2f} {results['async']['memory']:<15.2f}")
        print(f"{'Запросов/сек':<20} {results['threaded']['requests'] / results['threaded']['time']:<15.2f} {results['async']['requests'] / results['async']['time']:<15.2f}")
    
    # Рассчитываем минимальную память
    tester.calculate_min_memory(results)
    
    print("\n" + "=" * 60)
    print("ВЫВОДЫ")
    print("=" * 60)
    
    # Определяем лучший вариант
    if results['threaded']['time'] < results['async']['time']:
        print("По времени выполнения быстрее: Многопоточный сервер")
    else:
        print("По времени выполнения быстрее: Асинхронный сервер")
    
    if results['threaded']['memory'] < results['async']['memory']:
        print("По потреблению памяти эффективнее: Многопоточный сервер")
    else:
        print("По потреблению памяти эффективнее: Асинхронный сервер")


if __name__ == "__main__":
    print("\nВНИМАНИЕ: Перед запуском убедитесь, что серверы запущены!")
    print("Многопоточный сервер: python threaded_socket_server.py")
    print("Асинхронный сервер: python async_socket_server.py")
    print()
    
    input("Нажмите Enter для продолжения...")
    main()
