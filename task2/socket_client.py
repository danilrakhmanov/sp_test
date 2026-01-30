"""
Клиент для сокет-серверов (многопоточного и асинхронного)
Автор: Рахманов Данил, гр. 4321-23
"""

import socket
import threading
import asyncio
import time


class SocketClient:
    def __init__(self, host='localhost', port=5000):
        self.host = host
        self.port = port
        
    def send_request(self, filename):
        """Отправляет запрос на сервер и получает ответ"""
        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect((self.host, self.port))
            client_socket.send(filename.encode('utf-8'))
            
            response = client_socket.recv(1024).decode('utf-8')
            client_socket.close()
            return response
        except Exception as e:
            return f"Ошибка соединения: {e}"
    
    def threaded_test(self, filenames, num_threads=10):
        """Тест с использованием потоков"""
        print(f"\n=== Тестирование клиента с {num_threads} потоками ===")
        start_time = time.time()
        
        def worker(file_list):
            for filename in file_list:
                response = self.send_request(filename)
                print(response)
        
        chunk_size = len(filenames) // num_threads
        chunks = [filenames[i:i + chunk_size] for i in range(0, len(filenames), chunk_size)]
        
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
    
    async def async_send_request(self, filename):
        """Асинхронно отправляет запрос на сервер"""
        try:
            reader, writer = await asyncio.open_connection(self.host, self.port)
            writer.write(filename.encode('utf-8'))
            await writer.drain()
            
            response = await reader.read(1024)
            writer.close()
            await writer.wait_closed()
            return response.decode('utf-8')
        except Exception as e:
            return f"Ошибка соединения: {e}"
    
    async def async_test(self, filenames, max_concurrent=10):
        """Асинхронный тест"""
        print(f"\n=== Асинхронное тестирование клиента (max_concurrent={max_concurrent}) ===")
        start_time = time.time()
        
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def limited_request(filename):
            async with semaphore:
                response = await self.async_send_request(filename)
                print(response)
        
        tasks = [limited_request(filename) for filename in filenames]
        await asyncio.gather(*tasks)
        
        end_time = time.time()
        print(f"Время выполнения: {end_time - start_time:.2f} сек")
        return end_time - start_time


def main():
    # Тестовые имена файлов
    test_files = [f"file_{i}.txt" for i in range(1, 11)]
    
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ КЛИЕНТА ДЛЯ МНОГОПОТОЧНОГО СЕРВЕРА")
    print("=" * 60)
    
    # Тестируем многопоточный сервер (порт 5000)
    client_threaded = SocketClient(port=5000)
    client_threaded.threaded_test(test_files, num_threads=5)
    client_threaded.threaded_test(test_files, num_threads=10)
    
    print("\n" + "=" * 60)
    print("ТЕСТИРОВАНИЕ КЛИЕНТА ДЛЯ АСИНХРОННОГО СЕРВЕРА")
    print("=" * 60)
    
    # Тестируем асинхронный сервер (порт 5001)
    client_async = SocketClient(port=5001)
    asyncio.run(client_async.async_test(test_files, max_concurrent=5))
    asyncio.run(client_async.async_test(test_files, max_concurrent=10))


if __name__ == "__main__":
    main()
