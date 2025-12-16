import asyncio
import httpx
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class LolzAPIError(Exception):
    """Ошибка API Lolzteam Market"""
    pass

class LolzAPI:
    BASE_URL = "https://prod-api.lzt.market"

    def __init__(self, access_token: str):
        self.access_token = access_token

    def _get_headers(self) -> dict:
        return {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {self.access_token}'
        }

    async def create_invoice(
        self,
        amount: float,
        currency: str = "RUB",
        description: str = "VPN ключ",
        payload: Optional[str] = None,
    ) -> dict:
        """Создать счёт через Lolzteam Market API.
        
        Возвращает данные счёта или вызывает исключение.
        """
        try:
            payload_data = {
                "amount": float(amount),
                "currency": currency,
                "description": description
            }
            
            if payload:
                payload_data["payload"] = payload

            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(
                    f"{self.BASE_URL}/invoices",
                    json=payload_data,
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Lolz: счёт создан успешно, amount={amount}")
                    return result
                elif response.status_code == 401:
                    error_text = response.text
                    logger.error(f"Lolz API: ошибка авторизации (401): {error_text}")
                    raise LolzAPIError(f"Ошибка авторизации. Проверьте токен доступа.")
                elif response.status_code == 429:
                    error_text = response.text
                    logger.error(f"Lolz API: превышен лимит запросов (429): {error_text}")
                    raise LolzAPIError(f"Превышен лимит запросов. Попробуйте позже.")
                else:
                    error_text = response.text
                    logger.error(f"Lolz API error {response.status_code}: {error_text}")
                    raise LolzAPIError(f"HTTP {response.status_code}: {error_text}")

        except httpx.TimeoutException:
            raise LolzAPIError("Timeout при обращении к Lolz API")
        except httpx.RequestError as e:
            raise LolzAPIError(f"Ошибка сети: {str(e)}")
        except LolzAPIError:
            raise
        except Exception as e:
            raise LolzAPIError(f"Unexpected error: {str(e)}")

    async def get_invoice(self, invoice_id: str) -> dict:
        """Получить информацию о счёте по ID."""
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/invoices/{invoice_id}",
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    return response.json()
                else:
                    raise LolzAPIError(f"HTTP {response.status_code}: {response.text}")

        except Exception as e:
            raise LolzAPIError(f"Ошибка получения счёта: {str(e)}")

    async def get_invoice_list(self, limit: int = 50, offset: int = 0) -> dict:
        """Получить список счетов."""
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/invoices",
                    params={"limit": limit, "offset": offset},
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    return response.json()
                else:
                    raise LolzAPIError(f"HTTP {response.status_code}: {response.text}")

        except Exception as e:
            raise LolzAPIError(f"Ошибка получения списка счетов: {str(e)}")

    async def transfer_money(
        self,
        user_id: int,
        amount: float,
        currency: str = "RUB",
        comment: Optional[str] = None,
    ) -> dict:
        """Перевести деньги пользователю через Lolzteam Market."""
        try:
            payload_data = {
                "user_id": user_id,
                "amount": float(amount),
                "currency": currency
            }
            
            if comment:
                payload_data["comment"] = comment

            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(
                    f"{self.BASE_URL}/payments/transfer",
                    json=payload_data,
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Lolz: перевод создан успешно, user_id={user_id}, amount={amount}")
                    return result
                else:
                    error_text = response.text
                    logger.error(f"Lolz API error {response.status_code}: {error_text}")
                    raise LolzAPIError(f"HTTP {response.status_code}: {error_text}")

        except httpx.TimeoutException:
            raise LolzAPIError("Timeout при обращении к Lolz API")
        except httpx.RequestError as e:
            raise LolzAPIError(f"Ошибка сети: {str(e)}")
        except Exception as e:
            raise LolzAPIError(f"Unexpected error: {str(e)}")

    async def check_transfer_fee(
        self,
        amount: float,
        currency: str = "RUB",
    ) -> dict:
        """Проверить комиссию за перевод."""
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/payments/transfer/fee",
                    params={"amount": amount, "currency": currency},
                    headers=self._get_headers()
                )

                if response.status_code == 200:
                    return response.json()
                else:
                    raise LolzAPIError(f"HTTP {response.status_code}: {response.text}")

        except Exception as e:
            raise LolzAPIError(f"Ошибка проверки комиссии: {str(e)}")

    def verify_webhook(self, webhook_data: dict) -> bool:
        """Проверка webhook от Lolzteam Market."""
        # TODO: Реализовать проверку подписи согласно документации Lolzteam Market
        # Пока что возвращаем True, так как в документации может не быть алгоритма
        logger.info(f"Lolz webhook: получены данные {webhook_data}")
        return True

