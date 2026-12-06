"""
Теперь наши тесты умеют проверять ожидаемое поведение, 
перебирать наборы данных и переиспользовать подготовительный 
код. Но есть одна тонкость, которая рано или поздно встаёт перед 
каждым разработчиком: как тестировать код, который 
взаимодействует с «внешним миром»? 

Представьте, что вы пишете функцию, которая: 
• Ходит по HTTP к платежному шлюзу; 
• Читает конфигурацию из файла на диске; 
• Отправляет запрос в базу данных; 
• Парсит JSON или CSV файл на тысячи строк.


Хотя в повседневной речи эти термины часто смешивают, 
полезно их различать: 
• Заглушка (Stub): Это простой объект, который предоставляет 
предопределенные ("зашитые") ответы на вызовы методов во 
время теста. Заглушки используются, когда тесту нужны какие
то данные от зависимости, но сама зависимость не является 
объектом проверки. 

Пример: Заглушка для сервиса, возвращающего погоду, 
всегда отдает {"temperature": 25, "condition": "sunny"}. 

• Мок (Mock): Это более "умный" объект. Моки не только 
предоставляют ответы (как заглушки), но и позволяют вам 
проверять, как ваш код взаимодействовал с этой 
зависимостью. Вы можете настроить ожидания (например, 
какой метод должен быть вызван, с какими аргументами, 
сколько раз) и затем проверить, были ли эти ожидания 
выполнены. 

Пример: Мок для сервиса отправки email, который 
позволяет проверить, что метод send_email был вызван 
ровно один раз с правильным адресом получателя и темой 
письма.
"""


# МОКИ И ЗАГЛУШКИ 
from unittest.mock import Mock, MagicMock, patch


class PaymentService:
    def debit(self) -> bool:
        """Списание денег со счёта."""
        pass

    def log_transaction(self):
        pass


def process_payment(payment_service: PaymentService, amount: float): 
    # Пытаемся провести операцию по списанию 
    is_success = payment_service.debit(amount) 
 
    if is_success: 
        # Если оплата прошла успешно 
        payment_service.log_transaction(details=f"Debit {amount}") 
        return "SUCCESS" 
    else: 
        # Если оплата не прошла 
        return "FAILED"


def test_process_payment_success(): 
     # Создаём мок для payment_service 
    mock_payment_service = Mock()

    # Настраиваем мок, при вызове метода debit, он должен вернуть True. 
    mock_payment_service.debit.return_value = True

    # Вызываем тестируемую функцию, но с моком 
    result = process_payment(mock_payment_service, 500)
    
    # Проверяем результат выполнения функции 
    assert result == "SUCCESS"  

    # Проверяем, реально ли отработал мок 
    mock_payment_service.debit.assert_called_once_with(500)

def test_process_payment_failure():
    mock_payment_service = Mock()
    mock_payment_service.debit.return_value = False
    result = process_payment(mock_payment_service, 500)
    assert result == "FAILED"

    # Проверяем, реально ли отработал мок 
    mock_payment_service.debit.assert_called_once_with(500) 
    mock_payment_service.log_transaction.assert_not_called() 





"""
Мок очень удобный функционал, если реализация, которую 
нам нужно подменить передаётся через параметр, но это далеко не 
всегда так. Что если «объект подмены» находится внутри 
тестируемой функции и доступа извне мы к нему не имеем. 
Для этого есть универсальный актёр-заплатка patch, который 
представлен в Python в двух видах: контекстный менеджер или 
декоратор. 
"""
import requests

def get_external_data(item_id): 
    response = requests.get(f'https://api.dodopizza.org/items/{item_id}') 
    if response.status_code == 200: 
        return response.json() 
    return None 

@patch("requests.get")
def test_get_external_data(mock_get):
    # mock = Mock()
    # mock.status_code = 200 # Создание атрибута
    # mock.json.return_value = {"id": 1, "name": "Test Dodopizza"}

    # mock_get.return_value = mock

    # Тоже самое, но в одну строку!
    mock_get.return_value = Mock(status_code=200, json=lambda: {"id": 1, "name": "Test Dodopizza"})

    data = get_external_data(1)
    assert data == {"id": 1, "name": "Test Dodopizza"} 
    

def test_get_external_data_with_context_manager(): 
    with patch('requests.get') as mock_request_get: 
        mock_request_get.return_value = Mock(status_code=404) 
 
        data = get_external_data(1) 
        assert data is None 
        
    mock_request_get.assert_called_once_with("https://api.dodopizza.org/items/1")






class GenerateReport: 
    def _get_user_stats(self, user_id): 
        # Имитация сложного/медленного вызова 
        raise NotImplementedError("Не вызывайте реальный метод в тесте.") 

    def generate_report(self, user_id): 
        stats = self._get_user_stats(user_id) 
        return f"User {user_id}: Logins - {stats['logins']}, Spent - {stats['spent']}"


@patch.object(GenerateReport, '_get_user_stats')
def test_generate_report(mock_get_user_stats): 
    mock_get_user_stats.return_value = {"logins": 1, "spent": 1} 

    gr = GenerateReport() 

    report = gr.generate_report(user_id=123) 
    assert report == "User 123: Logins - 1, Spent - 1" 
    mock_get_user_stats.assert_called_once_with(123) 




class MarketingService: 
    def _send_email(self, email, text): 
        # В реальности - подключение к SMTP, отправка письма 
        raise NotImplementedError("Не отправляйте письма в реальных тестах") 
    
    def notify_promotion(self, email): 
        self._send_email(email, "Скидка 20%") 
        return f"Уведомление отправлено на {email}"

@patch.object(MarketingService, '_send_email')
def test_marketing_service(mock_send_email): 
    mock_send_email.return_value = True
    
    ms =  MarketingService()
    email = ms.notify_promotion(email="123@com.ru") 
    assert email == "Уведомление отправлено на 123@com.ru"
    mock_send_email.assert_called_once_with("123@com.ru", "Скидка 20%") 


