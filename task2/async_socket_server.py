"""
Асинхронный сокет-сервер для подсчета строк в файлах
Автор: Рахманов Данил, гр. 4321-23
"""

import asyncio
import os
import time
import psutil


class AsyncSocketServer:
    def __init__(self, host='localhost', port=5001, directory='test_files'):
        self.host = host
        self.port = port
        self.directory = directory
        self.running = False
        
    async def count_lines(self, filepath):
        """Асинхронно подсчитывает количество строк в файле"""
        try:
            # Для асинхронности используем run_in_executor
            loop = asyncio.get_event_loop()
            with open(filepath, 'r', encoding='utf-8') as f:
                line_count = await loop.run_in_executor(None, sum, (1 for _ in f))
            return line_count
        except Exception as e:
            return f"Ошибка: {e}"
    
    async def handle_client(self, reader, writer):
        """Асинхронно обрабатывает запрос клиента"""
        try:
            # Получаем имя файла от клиента
            data = await reader.read(1024)
            filename = data.decode('utf-8').strip()
            
            if not filename:
                writer.write("Ошибка: пустое имя файла".encode('utf-8'))
                await writer.drain()
                writer.close()
                return
            
            filepath = os.path.join(self.directory, filename)
            
            if not os.path.exists(filepath):
                response = f"Ошибка: файл {filename} не найден"
                writer.write(response.encode('utf-8'))
                await writer.drain()
                writer.close()
                return
            
            # Подсчитываем строки
            line_count = await self.count_lines(filepath)
            response = f"Файл {filename}: {line_count} строк"
            
            writer.write(response.encode('utf-8'))
            await writer.drain()
            
            client_address = writer.get_extra_info('peername')
            print(f"[{client_address}] Обработан файл {filename}: {line_count} строк")
            
        except Exception as e:
            writer.write(f"Ошибка: {e}".encode('utf-8'))
            await writer.drain()
        finally:
            writer.close()
    
    async def start(self):
        """Запускает сервер"""
        self.running = True
        server = await asyncio.start_server(
            self.handle_client,
            self.host,
            self.port
        )
        
        print(f"Асинхронный сервер запущен на {self.host}:{self.port}")
        print(f"Рабочая директория: {self.directory}")
        
        async with server:
            await server.serve_forever()


async def main():
    # Создаем тестовую директорию и файлы
    test_dir = "test_files"
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)
        
        # Создаем тестовые файлы
        for i in range(1, 11):
            filepath = os.path.join(test_dir, f"file_{i}.txt")
            with open(filepath, 'w', encoding='utf-8') as f:
                for j in range(100 * i):
                    f.write(f"Строка {j} в файле {i}\n")
    
    server = AsyncSocketServer(directory=test_dir)
    await server.start()


if __name__ == "__main__":
    asyncio.run(main())
