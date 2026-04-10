import json
import os
import retailcrm
from dotenv import load_dotenv

load_dotenv()

# Инициализируем клиент
# Если будет снова зависать на SSL, проверь правильность URL (должен быть https)
client = retailcrm.v5(os.getenv("RETAILCRM_URL"), os.getenv("RETAILCRM_KEY"))

def upload_orders():
    if not os.path.exists("mock_orders.json"):
        print("❌ Файл mock_orders.json не найден!")
        return

    with open("mock_orders.json", "r", encoding="utf-8") as f:
        mock_orders = json.load(f)

    for order_data in mock_orders:
        # Формируем заказ согласно документации v5
        order = {
            'firstName': order_data.get('firstName'),
            'lastName': order_data.get('lastName'),
            'phone': order_data.get('phone'),
            'email': order_data.get('email'),
            'orderMethod': 'shopping-cart',
            'items': [
                {
                    'initialPrice': item['initialPrice'],
                    'quantity': item['quantity'],
                    'productName': item['productName']
                } for item in order_data['items']
            ],
            'delivery': {
                'address': {
                    'city': order_data['delivery']['address']['city'],
                    'text': order_data['delivery']['address']['text']
                }
            }
        }

        try:
            # В v5 часто нужно указывать код магазина (site), по умолчанию обычно совпадает с поддоменом
            # Если не знаешь код магазина, можно попробовать без него или создать в CRM
            response = client.order_create(order)
            
            # ПРАВИЛЬНЫЙ МЕТОД: is_successful()
            if response.is_successful():
                result = response.get_response()
                print(f"✅ Заказ создан! ID: {result.get('id')}")
            else:
                result = response.get_response()
                print(f"❌ Ошибка API: {result.get('errors')}")
                
        except Exception as e:
            print(f"💥 Ошибка: {e}")

if __name__ == "__main__":
    upload_orders()