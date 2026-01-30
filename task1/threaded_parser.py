"""
Многопоточный сервер для парсинга товаров с сайта dental-first.ru
Автор: Рахманов Данил, гр. 4321-23
"""

import threading
import requests
from bs4 import BeautifulSoup
import time
import psutil
import os


class ThreadedParser:
    def __init__(self, output_file="products_threaded.txt"):
        self.output_file = output_file
        self.lock = threading.Lock()
        self.total_price = 0.0
        self.product_count = 0
        
    def parse_page(self, url):
        """Парсит одну страницу сайта"""
        try:
            response = requests.get(url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            products = []
            # Ищем товары на странице (адаптируем под структуру сайта)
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
    
    def worker(self, urls):
        """Рабочий поток для обработки списка URL"""
        for url in urls:
            products = self.parse_page(url)
            
            with self.lock:
                with open(self.output_file, 'a', encoding='utf-8') as f:
                    for name, price in products:
                        f.write(f"{name} - {price} руб.\n")
                        self.total_price += price
                        self.product_count += 1
    
    def run(self, urls, num_threads=4):
        """Запускает многопоточный парсер"""
        # Очищаем файл перед запуском
        if os.path.exists(self.output_file):
            os.remove(self.output_file)
        
        start_time = time.time()
        process = psutil.Process()
        start_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Разделяем URL между потоками
        chunk_size = len(urls) // num_threads
        chunks = [urls[i:i + chunk_size] for i in range(0, len(urls), chunk_size)]
        
        threads = []
        for chunk in chunks:
            t = threading.Thread(target=self.worker, args=(chunk,))
            threads.append(t)
            t.start()
        
        for t in threads:
            t.join()
        
        end_time = time.time()
        end_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        results = {
            'time': end_time - start_time,
            'memory': end_memory - start_memory,
            'total_price': self.total_price,
            'product_count': self.product_count
        }
        
        return results


if __name__ == "__main__":
    # Тестовые URL для парсинга
    test_urls = [
        "https://dental-first.ru/catalog",
        "https://dental-first.ru/catalog?page=2",
        "https://dental-first.ru/catalog?page=3",
        "https://dental-first.ru/catalog?page=4",
    ]
    
    parser = ThreadedParser()
    results = parser.run(test_urls, num_threads=4)
    
    print(f"\n=== Результаты многопоточного парсера ===")
    print(f"Время выполнения: {results['time']:.2f} сек")
    print(f"Потребление памяти: {results['memory']:.2f} MB")
    print(f"Найдено товаров: {results['product_count']}")
    print(f"Суммарная стоимость: {results['total_price']:.2f} руб.")
