import json
import time
import requests
import os
import uuid
import logging

from dotenv import load_dotenv

load_dotenv()

auth_key = os.getenv("AUTORIZATION_KEY")

logger = logging.getLogger(__name__)

class GigaChatAuthError(Exception):
    """Кастомное исключение для ошибок авторизации"""
    pass

class GigaChatAuth:
    def __init__(self, auth_key, max_retries=3):
        self.auth_key:str = auth_key
        self.url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
        self.access_token = ''
        self.token_expires_at: int = 0
        self.max_retries = max_retries

    def get_token(self):
        # Проверяем, не истек ли токен (с запасом в 1 минуту)
        if self.access_token and time.time() < (self.token_expires_at / 1000) - 60:
            return self.access_token

        # Если токена нет или он скоро истечет, запрашиваем новый
        payload = {'scope': 'GIGACHAT_API_PERS'}
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': 'application/json',
            'RqUID': str(uuid.uuid4()),
            'Authorization': f'Basic {self.auth_key}'
        }

        # Повторные попытки при ошибках
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    self.url, 
                    headers=headers, 
                    data=payload, 
                    verify=False,
                    timeout=30
                )
                
                # Проверяем HTTP-статус внутри класса
                response.raise_for_status()
                
                data: dict = response.json()
                self.access_token: str = data['access_token']
                self.token_expires_at: int = data['expires_at']
                
                logger.info("Токен успешно получен")
                return self.access_token
                
            except requests.exceptions.HTTPError as e:
                logger.error(f"HTTP ошибка при получении токена (попытка {attempt + 1}/{self.max_retries}): {e}")
                if attempt == self.max_retries - 1:
                    raise GigaChatAuthError(f"Не удалось получить токен после {self.max_retries} попыток: {e}")
                    
            except requests.exceptions.RequestException as e:
                logger.error(f"Сетевая ошибка (попытка {attempt + 1}/{self.max_retries}): {e}")
                if attempt == self.max_retries - 1:
                    raise GigaChatAuthError(f"Сетевая ошибка при получении токена: {e}")
                    
            # Пауза перед повторной попыткой (экспоненциальная задержка)
            time.sleep(2 ** attempt)

_auth_manager = GigaChatAuth(auth_key)

def _send_request(url, headers, payload, max_retries=3):
    """ Обработка запроса к GigaChat """
    for attempt in range(max_retries):
        try:
            response = requests.request(
                "POST", 
                url, 
                headers=headers, 
                json=payload,
                timeout=30,
                verify=False
            )

            response.raise_for_status()

            try:
                return response.json()
            except json.JSONDecodeError as e:
                logger.error(f"Сервер вернул некорректный ответ: {e}")
                raise ValueError("Некорректный ответ от сервера")
        
        except requests.exceptions.Timeout:
            logger.warning(f"Таймаут запроса (попытка {attempt + 1}/{max_retries})")
            if attempt == max_retries - 1:
                raise TimeoutError("Сервер не отвечает слишком долго")
        
        except requests.exceptions.ConnectionError as e:
            logger.warning(f"Ошибка соединения (попытка {attempt + 1}/{max_retries}): {e}")
            if attempt == max_retries - 1:
                raise ConnectionError("Не удалось подключиться к серверу")
                
        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code # type: ignore
            
            # 4xx ошибки — не повторяем (ошибка в запросе)
            if 400 <= status_code < 500:
                logger.error(f"Ошибка клиента {status_code}: {e.response.text}") # type: ignore
                raise ValueError(f"Ошибка в запросе: {status_code}")
            
            # 5xx ошибки — повторяем (ошибка на сервере)
            else:
                logger.warning(f"Ошибка сервера {status_code} (попытка {attempt + 1}/{max_retries})")
                if attempt == max_retries - 1:
                    raise RuntimeError(f"Сервер вернул ошибку {status_code}")
                    
        except requests.exceptions.RequestException as e:
            # Базовый класс для всех остальных ошибок requests
            logger.error(f"Неизвестная ошибка requests: {e}")
            if attempt == max_retries - 1:
                raise RuntimeError(f"Ошибка при выполнении запроса: {e}")
        
        # Пауза перед повторной попыткой (экспоненциальная задержка)
        if attempt < max_retries - 1:
            time.sleep(2 ** attempt)

def call_llm(prompt: str):
    """ Обращение к GigaChat """
    
    try:
        token = _auth_manager.get_token()
        logger.info("Токен получен")
    except GigaChatAuthError as e:
        logger.warning(f"Ошибка авторизации: {e}")
        raise

    url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

    headers = {
        'Content-Type': 'application/json; charset=utf-8', 
        'Accept': 'application/json', 
        'Authorization': f'Bearer {token}'
        }

    payload = {
        "model": "GigaChat-2",
        "messages": [
            {
                "role": "system",
                "content": "Ты - вежливый и исполнительный консультант пользователя в гастрономических вопросах. Если вопрос не касается темы еды, вежливо отвечай, что ты можешь помочь только в приготовлении блюд."
            },
            {
                "role": "user",
                "content": prompt,
            }
        ],
        "temperature": 0.7,
    }

    try:
        result = _send_request(url, headers, payload)
        
        if not result:
            raise ValueError("Пустой ответ от сервера")
        
        if 'choices' not in result or not result['choices']:
            raise ValueError("Некорректная структура ответа: отсутствует choices")
        
        if 'message' not in result['choices'][0]:
            raise ValueError("Некорректная структура ответа: отсутствует message")
        
        content = result['choices'][0]['message'].get('content')
        
        if not content:
            raise ValueError("Пустое содержимое ответа")
        
        return content

    except TimeoutError as e:
        logger.error(f"Таймаут при обращении к LLM: {e}")
        raise RuntimeError("Превышено время ожидания ответа от сервиса. Попробуйте позже.")
    
    except ConnectionError as e:
        logger.error(f"Ошибка соединения при обращении к LLM: {e}")
        raise RuntimeError("Не удалось подключиться к сервису. Проверьте интернет-соединение.")
    
    except ValueError as e:
        logger.error(f"Ошибка в запросе к LLM: {e}")
        raise RuntimeError(f"Ошибка при формировании запроса: {e}")
    
    except RuntimeError as e:
        logger.error(f"Ошибка сервера LLM: {e}")
        raise RuntimeError("Сервис временно недоступен. Попробуйте позже.")
    
    except Exception as e:
        logger.error(f"Неизвестная ошибка при обращении к LLM: {e}")
        raise RuntimeError(f"Произошла непредвиденная ошибка: {e}")