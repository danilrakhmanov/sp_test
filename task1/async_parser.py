"""
Асинхронный сервер для парсинга товаров с сайта dental-first.ru
Автор: Рахманов Данил, гр. 4321-23
"""

import asyncio
import aiohttp
from bs4 import BeautifulSoup
import time
import psutil
import os


class AsyncParser:
    def __init__(self, output_file="products_async.txt"):
        self.output_file = output_file
        self.lock = asyncio.Lock()
        self.total_price = 0.0
        self.product_count = 0
        
    async def parse_page(self, session, url):
        """Асинхронно парсит одну страницу сайта"""
        try:
            async with session.get(url, timeout=10) as response:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                
                products = []
                # Ищем товары на странице
                product_elements = soup.find_all('div', class_='product-item')
                
                for item in product_elements:
                    name_elem = item.find('a', class_='product-item-title')
                    price_elem = item.find('span', class_='price')
                    
                    if name_elem and price_elem:
                        name = name_elem.text.strip()
                        price_text = price_elem.text.strip()
                        # Извлекаем цену из текста
                        price = float(''.join(filter(str.isdigit, price_text.split()[0])))
                        
                        products.append((name, price))
                
                return products
        except Exception as e:
            print(f"Ошибка при парсинге {url}: {e}")
            return []
    
    async def worker(self, session, urls):
        """Асинхронный воркер для обработки списка URL"""
        for url in urls:
            products = await self.parse_page(session, url)
            
            async with self.lock:
                with open(self.output_file, 'a', encoding='utf-8') as f:
                    for name, price in products:
                        f.write(f"{name} - {price} руб.\n")
                        self.total_price += price
                        self.product_count += 1
    
    async def run(self, urls, max_concurrent=10):
        """Запускает асинхронный парсер"""
        # Очищаем файл перед запуском
        if os.path.exists(self.output_file):
            os.remove(self.output_file)
        
        start_time = time.time()
        process = psutil.Process()
        start_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Оптимальный вариант: используем Semaphore для ограничения одновременных запросов
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def limited_worker(session, url):
            async with semaphore:
                products = await self.parse_page(session, url)
                
                async with self.lock:
                    with open(self.output_file, 'a', encoding='utf-8') as f:
                        for name, price in products:
                            f.write(f"{name} - {price} руб.\n")
                            self.total_price += price
                            self.product_count += 1
        
        async with aiohttp.ClientSession() as session:
            tasks = [limited_worker(session, url) for url in urls]
            await asyncio.gather(*tasks)
        
        end_time = time.time()
        end_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        results = {
            'time': end_time - start_time,
            'memory': end_memory - start_memory,
            'total_price': self.total_price,
            'product_count': self.product_count
        }
        
        return results


async def main():
    # Тестовые URL для парсинга
    test_urls = [
        "https://dental-first.ru/catalog",
        "https://dental-first.ru/catalog?page=2",
        "https://dental-first.ru/catalog?page=3",
        "https://dental-first.ru/catalog?page=4",
    ]
    
    parser = AsyncParser()
    results = await parser.run(test_urls, max_concurrent=10)
    
    print(f"\n=== Результаты асинхронного парсера ===")
    print(f"Время выполнения: {results['time']:.2f} сек")
    print(f"Потребление памяти: {results['memory']:.2f} MB")
    print(f"Найдено товаров: {results['product_count']}")
    print(f"Суммарная стоимость: {results['total_price']:.2f} руб.")


if __name__ == "__main__":
    asyncio.run(main())
