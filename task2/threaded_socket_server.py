"""
Многопоточный сокет-сервер для подсчета строк в файлах
Автор: Рахманов Данил, гр. 4321-23
"""

import socket
import threading
import os
import time
import psutil


class ThreadedSocketServer:
    def __init__(self, host='localhost', port=5000, directory='test_files'):
        self.host = host
        self.port = port
        self.directory = directory
        self.running = False
        
    def count_lines(self, filepath):
        """Подсчитывает количество строк в файле"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return sum(1 for _ in f)
        except Exception as e:
            return f"Ошибка: {e}"
    
    def handle_client(self, client_socket, client_address):
        """Обрабатывает запрос клиента"""
        try:
            # Получаем имя файла от клиента
            filename = client_socket.recv(1024).decode('utf-8').strip()
            
            if not filename:
                client_socket.send("Ошибка: пустое имя файла".encode('utf-8'))
                return
            
            filepath = os.path.join(self.directory, filename)
            
            if not os.path.exists(filepath):
                client_socket.send(f"Ошибка: файл {filename} не найден".encode('utf-8'))
                return
            
            # Подсчитываем строки
            line_count = self.count_lines(filepath)
            response = f"Файл {filename}: {line_count} строк"
            
            client_socket.send(response.encode('utf-8'))
            print(f"[{client_address}] Обработан файл {filename}: {line_count} строк")
            
        except Exception as e:
            client_socket.send(f"Ошибка: {e}".encode('utf-8'))
        finally:
            client_socket.close()
    
    def start(self):
        """Запускает сервер"""
        self.running = True
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((self.host, self.port))
        server_socket.listen(5)
        
        print(f"Многопоточный сервер запущен на {self.host}:{self.port}")
        print(f"Рабочая директория: {self.directory}")
        
        try:
            while self.running:
                client_socket, client_address = server_socket.accept()
                print(f"Новое соединение от {client_address}")
                
                # Создаем новый поток для каждого клиента
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, client_address)
                )
                client_thread.start()
                
        except KeyboardInterrupt:
            print("\nОстановка сервера...")
        finally:
            server_socket.close()


def main():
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
    
    server = ThreadedSocketServer(directory=test_dir)
    server.start()


if __name__ == "__main__":
    main()
