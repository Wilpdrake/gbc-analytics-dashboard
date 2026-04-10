import os
import httpx
import asyncio
import retailcrm
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

# Инициализация клиентов
crm_client = retailcrm.v5(os.getenv("RETAILCRM_URL"), os.getenv("RETAILCRM_KEY"))
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

async def send_telegram_msg(client, order_id, total):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    text = f"🚀 *Крупный заказ!*\nID: {order_id}\nСумма: {total} ₸"
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        await client.get(url, params={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"})
        print(f"📱 Уведомление отправлено (Заказ #{order_id})")
        return True
    except Exception as e:
        print(f"⚠️ Ошибка Telegram: {e}")
        return False

async def sync_step():
    print("🔎 Проверка новых заказов...")
    try:
        # 1. Получаем заказы из CRM (лимит 50 последних)
        response = crm_client.orders({}, limit=50)
        if not response.is_successful():
            print(f"❌ Ошибка CRM: {response.get_response()}")
            return

        orders = response.get_response().get('orders', [])
        
        async with httpx.AsyncClient() as http_client:
            for o in orders:
                crm_id = o['id']
                total_sum = float(o.get('totalSumm', 0))
                
                # 2. Проверяем, есть ли этот заказ в базе и отправлялось ли уведомление
                res = supabase.table("orders").select("is_notified").eq("crm_id", crm_id).execute()
                
                already_notified = False
                if res.data:
                    already_notified = res.data[0].get('is_notified', False)

                # 3. Логика уведомления
                should_notify = total_sum > 50000 and not already_notified
                notification_sent = already_notified

                if should_notify:
                    notification_sent = await send_telegram_msg(http_client, crm_id, total_sum)

                # 4. Upsert данных в базу (сохраняем статус уведомления)
                supabase.table("orders").upsert({
                    "crm_id": crm_id,
                    "customer_name": f"{o.get('firstName', '')} {o.get('lastName', '')}",
                    "total_sum": total_sum,
                    "city": o.get('delivery', {}).get('address', {}).get('city', 'Не указан'),
                    "is_notified": notification_sent
                }, on_conflict="crm_id").execute()

    except Exception as e:
        print(f"💥 Ошибка в цикле синхронизации: {e}")

async def main():
    print("🚀 Фоновый воркер запущен...")
    while True:
        await sync_step()
        # Ждем 5 минут (300 секунд) перед следующей проверкой
        print("😴 Спим 5 минут...")
        await asyncio.sleep(300)

if __name__ == "__main__":
    asyncio.run(main())