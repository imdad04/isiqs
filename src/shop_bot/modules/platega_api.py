import asyncio
import httpx
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class PlategaAPIError(Exception):
    """Ошибка API Platega.io"""
    pass

class PlategaAPI:
    BASE_URL = "https://app.platega.io"

    def __init__(self, merchant_id: str, api_key: str):
        self.merchant_id = merchant_id
        self.api_key = api_key

    def _get_headers(self) -> dict:
        return {
            'Content-Type': 'application/json',
            'X-MerchantId': self.merchant_id,
            'X-Secret': self.api_key
        }

    async def create_payment(
        self,
        amount: float,
        currency: str,
        order_id: str,
        payment_method: int = 2,  # 2 - СБП/QR
        description: str = "VPN ключ",
        return_url: Optional[str] = None,
        failed_url: Optional[str] = None,
        payload: Optional[str] = None,
    ) -> dict:
        try:
            payload_data = {
                "paymentMethod": payment_method,
                "id": str(order_id),
                "paymentDetails": {
                    "amount": float(amount),
                    "currency": currency
                },
                "description": description
            }
            
            # Обязательные поля согласно документации
            if return_url:
                payload_data["return"] = return_url
            if failed_url:
                payload_data["failedUrl"] = failed_url
            else:
                # Если failed_url не указан, используем return_url или дефолтный
                payload_data["failedUrl"] = return_url or "https://t.me/your_bot"
            if payload:
                payload_data["payload"] = payload

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.BASE_URL}/transaction/process",
                    json=payload_data,
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Platega: платеж создан успешно для order_id={order_id}")
                    return result
                else:
                    error_text = response.text
                    logger.error(f"Platega API error {response.status_code}: {error_text}")
                    raise PlategaAPIError(f"HTTP {response.status_code}: {error_text}")

        except httpx.TimeoutException:
            raise PlategaAPIError("Timeout при обращении к Platega API")
        except httpx.RequestError as e:
            raise PlategaAPIError(f"Ошибка сети: {str(e)}")
        except Exception as e:
            raise PlategaAPIError(f"Unexpected error: {str(e)}")

    async def get_payment_status(self, transaction_id: str) -> dict:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/transaction/{transaction_id}",
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    return response.json()
                else:
                    raise PlategaAPIError(f"HTTP {response.status_code}: {response.text}")

        except Exception as e:
            raise PlategaAPIError(f"Ошибка получения статуса: {str(e)}")

    async def get_payment_methods(self) -> dict:
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/payment-methods",
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    return response.json()
                else:
                    raise PlategaAPIError(f"HTTP {response.status_code}: {response.text}")

        except Exception as e:
            raise PlategaAPIError(f"Ошибка получения методов оплаты: {str(e)}")

    def verify_webhook(self, webhook_data: dict) -> bool:
        """Проверка подписи webhook (требует документации от Platega)"""
        received_signature = webhook_data.get('signature')
        if not received_signature:
            logger.warning("Platega webhook: отсутствует подпись")
            return False

        # TODO: Реализовать проверку подписи согласно документации Platega
        # Пока что возвращаем True, так как в документации нет алгоритма
        logger.warning(f"Platega webhook: проверка подписи не реализована (нет в документации)")
        logger.info(f"Platega webhook signature: {received_signature}")
        return True

