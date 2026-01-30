"""
Тестовый клиент для отправки множественных запросов к серверам парсинга
Автор: Рахманов Данил, гр. 4321-23
"""

import requests
import time
import threading
import asyncio
import aiohttp


class TestClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        
    def send_request(self, url):
        """Отправляет один запрос"""
        try:
            response = requests.get(url, timeout=30)
            return response.status_code == 200
        except Exception as e:
            print(f"Ошибка запроса: {e}")
            return False
    
    def threaded_test(self, urls, num_threads=10):
        """Тест с использованием потоков"""
        print(f"\n=== Тестирование с {num_threads} потоками ===")
        start_time = time.time()
        
        def worker(url_list):
            for url in url_list:
                self.send_request(url)
        
        chunk_size = len(urls) // num_threads
        chunks = [urls[i:i + chunk_size] for i in range(0, len(urls), chunk_size)]
        
        threads = []
        for chunk in chunks:
            t = threading.Thread(target=worker, args=(chunk,))
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        end_time = time.time()
        print(f"Время выполнения: {end_time - start_time:.2f} сек")
        return end_time - start_time
    
    async def async_test(self, urls, max_concurrent=10):
        """Асинхронный тест"""
        print(f"\n=== Асинхронное тестирование (max_concurrent={max_concurrent}) ===")
        start_time = time.time()
        
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def limited_request(session, url):
            async with semaphore:
                try:
                    async with session.get(url, timeout=30) as response:
                        return response.status == 200
                except Exception as e:
                    print(f"Ошибка запроса: {e}")
                    return False
        
        async with aiohttp.ClientSession() as session:
            tasks = [limited_request(session, url) for url in urls]
            await asyncio.gather(*tasks)
        
        end_time = time.time()
        print(f"Время выполнения: {end_time - start_time:.2f} сек")
        return end_time - start_time


def main():
    # Генерируем тестовые URL
    test_urls = []
    for i in range(1, 21):
        test_urls.append(f"https://dental-first.ru/catalog?page={i}")
    
    client = TestClient()
    
    # Тестируем многопоточный подход
    client.threaded_test(test_urls, num_threads=5)
    client.threaded_test(test_urls, num_threads=10)
    
    # Тестируем асинхронный подход
    asyncio.run(client.async_test(test_urls, max_concurrent=5))
    asyncio.run(client.async_test(test_urls, max_concurrent=10))


if __name__ == "__main__":
    main()
