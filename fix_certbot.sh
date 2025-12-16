#!/bin/bash
# Скрипт для исправления проблемы с certbot

echo "Исправляем проблему с certbot..."

# Обновляем pyOpenSSL и cryptography
sudo pip3 install --upgrade --force-reinstall pyOpenSSL cryptography

# Переустанавливаем certbot
sudo apt-get update
sudo apt-get install --reinstall -y python3-certbot python3-certbot-nginx certbot python3-openssl python3-cryptography

# Если это не помогло, используем snap версию certbot
if ! certbot --version &>/dev/null || certbot certonly --help &>/dev/null; then
    echo "Certbot работает корректно"
else
    echo "Пробуем установить certbot через snap..."
    if command -v snap &> /dev/null; then
        sudo snap install --classic certbot
        sudo ln -sf /snap/bin/certbot /usr/bin/certbot
    fi
fi

echo "Готово! Теперь можно запустить получение сертификата:"
echo "sudo certbot certonly --standalone -d fl.butaonline.online --email ваш-email@example.com --agree-tos --non-interactive"

