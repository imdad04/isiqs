#!/usr/bin/env python3
"""
Скрипт для очистки осиротевших клиентов из X-UI панелей
"""

import sys
import os
import re
import logging

# Добавляем путь к модулям проекта
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from shop_bot.data_manager import database
from shop_bot.modules import xui_api

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

def is_bot_client(email: str) -> bool:
    """
    Проверяет, является ли клиент созданным через бота
    """
    # Паттерны клиентов бота
    bot_patterns = [
        r"user\d+",  # user12345
        r"\d+@",     # 12345@
        r"\d+-",     # 12345-
        r"\d+_",     # 12345_
    ]
    
    for pattern in bot_patterns:
        if re.search(pattern, email):
            return True
    
    # Проверяем, есть ли такой email в БД бота
    existing_key = database.get_key_by_email(email)
    if existing_key:
        return True
    
    return False

def cleanup_orphan_clients():
    """
    Очищает осиротевших клиентов из всех X-UI панелей
    """
    logger.info("Начинаю очистку осиротевших клиентов...")
    
    hosts = database.get_all_hosts()
    total_cleaned = 0
    
    for host in hosts:
        host_name = host['name']
        logger.info(f"Проверяю хост: {host_name}")
        
        try:
            # Получаем клиентов с сервера
            clients = xui_api.get_inbound_clients_from_host(host)
            
            if not clients:
                logger.warning(f"Не удалось получить клиентов с хоста {host_name}")
                continue
            
            orphan_clients = []
            
            for client_email, client_data in clients.items():
                if not is_bot_client(client_email):
                    orphan_clients.append(client_email)
                    logger.info(f"Найден осиротевший клиент: {client_email}")
            
            # Удаляем осиротевших клиентов (опционально)
            if orphan_clients:
                logger.info(f"Найдено {len(orphan_clients)} осиротевших клиентов на {host_name}")
                
                # Раскомментируйте следующие строки для автоматического удаления
                # ВНИМАНИЕ: Это удалит клиентов из X-UI панели!
                """
                for orphan_email in orphan_clients:
                    try:
                        if xui_api.delete_client_from_host(host, orphan_email):
                            logger.info(f"Удален клиент: {orphan_email}")
                            total_cleaned += 1
                        else:
                            logger.error(f"Не удалось удалить клиент: {orphan_email}")
                    except Exception as e:
                        logger.error(f"Ошибка при удалении клиента {orphan_email}: {e}")
                """
                
                logger.info(f"Для удаления {len(orphan_clients)} клиентов раскомментируйте код в скрипте")
            
        except Exception as e:
            logger.error(f"Ошибка при обработке хоста {host_name}: {e}")
    
    logger.info(f"Очистка завершена. Обработано хостов: {len(hosts)}")

def list_orphan_clients():
    """
    Показывает список осиротевших клиентов без их удаления
    """
    logger.info("Поиск осиротевших клиентов...")
    
    hosts = database.get_all_hosts()
    
    for host in hosts:
        host_name = host['name']
        logger.info(f"Хост: {host_name}")
        
        try:
            clients = xui_api.get_inbound_clients_from_host(host)
            
            if not clients:
                logger.warning(f"Не удалось получить клиентов с хоста {host_name}")
                continue
            
            orphan_count = 0
            for client_email, client_data in clients.items():
                if not is_bot_client(client_email):
                    orphan_count += 1
                    logger.info(f"  Осиротевший клиент: {client_email}")
            
            if orphan_count == 0:
                logger.info(f"  Осиротевших клиентов не найдено")
            else:
                logger.info(f"  Всего осиротевших клиентов: {orphan_count}")
                
        except Exception as e:
            logger.error(f"Ошибка при обработке хоста {host_name}: {e}")
        
        logger.info("")  # Пустая строка для разделения

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Управление осиротевшими клиентами X-UI")
    parser.add_argument("--list", action="store_true", help="Показать список осиротевших клиентов")
    parser.add_argument("--cleanup", action="store_true", help="Очистить осиротевших клиентов")
    
    args = parser.parse_args()
    
    if args.list:
        list_orphan_clients()
    elif args.cleanup:
        cleanup_orphan_clients()
    else:
        print("Использование:")
        print("  python cleanup_orphan_clients.py --list     # Показать список осиротевших клиентов")
        print("  python cleanup_orphan_clients.py --cleanup  # Очистить осиротевших клиентов")
        print("")
        print("ВНИМАНИЕ: Опция --cleanup удалит клиентов из X-UI панели!")
        print("Сначала используйте --list для просмотра списка.")



