# 💳 Интеграция Platega.io

## ✅ Что добавлено

Этот форк оригинального бота [tweopi/3xui-shopbot](https://github.com/tweopi/3xui-shopbot) включает интеграцию платежной системы **Platega.io** с поддержкой СБП и банковских карт.

## 📋 Файлы интеграции

### Новые файлы:
- `src/shop_bot/modules/platega_api.py` - API клиент для Platega.io

### Измененные файлы:
- `src/shop_bot/bot/handlers.py` - добавлена обработка платежей Platega.io
- `src/shop_bot/bot/keyboards.py` - добавлена кнопка оплаты Platega.io
- `src/shop_bot/bot_controller.py` - добавлено автоматическое включение Platega.io
- `src/shop_bot/webhook_server/app.py` - добавлен webhook обработчик `/platega-webhook`
- `src/shop_bot/webhook_server/templates/settings.html` - добавлены настройки Platega.io
- `src/shop_bot/data_manager/database.py` - добавлены настройки по умолчанию
- `README.md` - добавлена документация по Platega.io

## ⚙️ Настройка Platega.io

### 1. Получите данные от Platega.io:
- Merchant ID
- Secret Key (API Key)

### 2. В веб-панели (`https://your-domain.com/login`):
1. Откройте **Настройки → Настройки платёжных систем**
2. Найдите секцию **Platega.io**
3. Заполните:
   - **Merchant ID** - ваш merchant ID
   - **Secret Key** - ваш секретный ключ
   - **Return URL** (опционально) - `https://t.me/ваш_бот` (куда вернуться после оплаты)
   - **Failed URL** (опционально) - URL для возврата при ошибке оплаты
4. Нажмите **Сохранить**

### 3. В личном кабинете Platega.io:
Настройте URL вебхука:
```
https://your-domain.com/platega-webhook
```

Если при установке выбран порт `8443`:
```
https://your-domain.com:8443/platega-webhook
```

## 🔧 Как работает

1. **Автоматическое включение**: Platega.io автоматически включается когда заполнены `platega_merchant_id` и `platega_secret_key`
2. **Создание платежа**: При выборе оплаты Platega.io создается платеж с уникальным ID
3. **Обработка webhook**: После оплаты Platega.io отправляет webhook со статусом `CONFIRMED`
4. **Пополнение баланса**: Webhook обработчик автоматически пополняет баланс и выдает ключ

## 📊 Поддерживаемые функции

✅ **Создание платежей** через API Platega.io  
✅ **Webhook обработка** для автоматического подтверждения  
✅ **Поддержка СБП и банковских карт**  
✅ **Return URL** для возврата в бота после оплаты  
✅ **Failed URL** для обработки неуспешных платежей  
✅ **Метаданные платежей** для связи с пользователями и ключами  

## 🔍 Отличия от оригинала

Этот форк полностью совместим с оригинальным ботом, но включает дополнительную платежную систему **Platega.io**.

Все остальные функции работают идентично оригиналу:
- YooKassa ✅
- CryptoBot ✅
- Heleket ✅
- TON Connect ✅
- Telegram Stars ✅
- YooMoney ✅

## 📝 Техническая информация

### API Endpoint:
```
https://app.platega.io/transaction/process
```

### Webhook статусы:
- `CONFIRMED` - платеж подтвержден
- `CANCELED` - платеж отменен
- `PENDING` - платеж ожидает подтверждения

### Поля в базе данных:
```sql
platega_merchant_id - Merchant ID от Platega.io
platega_secret_key - Secret Key от Platega.io
platega_return_url - URL для возврата после успешной оплаты
platega_failed_url - URL для возврата при ошибке оплаты
```

## 🆘 Поддержка

При возникновении проблем с Platega.io:
1. Проверьте логи: `docker-compose logs -f`
2. Убедитесь что Merchant ID и Secret Key правильные
3. Проверьте что webhook URL правильно настроен в кабинете Platega.io
4. Убедитесь что домен доступен извне (для webhook)

## 🔄 Обновление

Этот форк может быть обновлен из оригинального репозитория с сохранением интеграции Platega.io.
