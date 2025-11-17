import asyncio
import os
import re
import random
from typing import Optional, Tuple

try:
    from telethon import TelegramClient
    from telethon.errors import FloodWaitError
    from telethon.tl.functions.messages import GetMessagesViewsRequest
    from telethon.tl.types import InputChannel, Channel
    TELETHON_AVAILABLE = True
except ImportError:
    TELETHON_AVAILABLE = False
    print("Telethon не установлен. Установите: pip install telethon")


class TelegramViewer:
    def __init__(self, api_id: Optional[int] = None, api_hash: Optional[str] = None, 
                 phone: Optional[str] = None, session_name: str = 'viewer_session'):
        self.api_id = api_id or int(os.getenv('TELEGRAM_API_ID', '0'))
        self.api_hash = api_hash or os.getenv('TELEGRAM_API_HASH', '')
        self.phone = phone or os.getenv('TELEGRAM_PHONE', '')
        self.session_name = session_name
        self.client = None
        
        if not TELETHON_AVAILABLE:
            raise ImportError("Telethon не установлен. Установите: pip install telethon")
        
        if not self.api_id or not self.api_hash:
            raise ValueError("Необходимы API_ID и API_HASH. Получите на https://my.telegram.org/apps")
    
    async def connect(self):
        if not self.client:
            self.client = TelegramClient(self.session_name, self.api_id, self.api_hash)
            await self.client.start(phone=self.phone)
            print("Подключено к Telegram")
    
    async def disconnect(self):
        if self.client:
            await self.client.disconnect()
            print("Отключено от Telegram")
    
    def parse_post_url(self, url: str) -> Tuple[str, int]:
        patterns = [
            r't\.me/([^/]+)/(\d+)',
            r'telegram\.me/([^/]+)/(\d+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                channel = match.group(1)
                message_id = int(match.group(2))
                return channel, message_id
        
        raise ValueError(f"Не удалось распарсить ссылку: {url}")
    
    async def view_post(self, post_url: str, increment_views: bool = True) -> bool:
        try:
            channel, message_id = self.parse_post_url(post_url)
            entity = await self.client.get_entity(channel)
            messages = await self.client.get_messages(entity, ids=message_id)
            
            if not messages:
                print(f"Пост {message_id} не найден")
                return False
            
            if increment_views:
                if isinstance(entity, Channel):
                    channel_id = entity.id
                    access_hash = entity.access_hash
                    
                    try:
                        result = await self.client(GetMessagesViewsRequest(
                            InputChannel(channel_id, access_hash),
                            [message_id],
                            increment=True
                        ))
                        views_count = result.views[0].views if result.views else 'N/A'
                        print(f"Просмотр поста {message_id} в {channel} (просмотров: {views_count})")
                    except Exception as e:
                        await self.client.get_messages(entity, ids=message_id)
                        print(f"Просмотр поста {message_id} в {channel} (альтернативный метод)")
                else:
                    await self.client.get_messages(entity, ids=message_id)
                    print(f"Просмотр поста {message_id} в {channel}")
            
            return True
            
        except Exception as e:
            print(f"Ошибка при просмотре поста: {e}")
            return False
    
    async def view_post_multiple(self, post_url: str, count: int = 1, 
                                 delay_range: tuple = (2, 5), 
                                 use_different_accounts: bool = False):
        print(f"\nНачинаем накрутку просмотров: {count} просмотров")
        print(f"Пост: {post_url}")
        print(f"Задержка между просмотрами: {delay_range[0]}-{delay_range[1]} сек\n")
        
        success_count = 0
        
        for i in range(count):
            try:
                print(f"[{i+1}/{count}] Просмотр поста...")
                success = await self.view_post(post_url, increment_views=True)
                
                if success:
                    success_count += 1
                else:
                    print(f"Просмотр {i+1} не удался")
                
                if i < count - 1:
                    delay = random.uniform(delay_range[0], delay_range[1])
                    print(f"Ожидание {delay:.1f} сек...")
                    await asyncio.sleep(delay)
                    
            except FloodWaitError as e:
                print(f"Telegram требует подождать {e.seconds} секунд")
                await asyncio.sleep(e.seconds)
            except Exception as e:
                print(f"Ошибка: {e}")
        
        print(f"\nЗавершено: {success_count}/{count} успешных просмотров")
        return success_count


async def main():
    print("=" * 60)
    print("РЕАЛЬНЫЙ ПРОСМОТРЩИК ПОСТОВ TELEGRAM")
    print("=" * 60)
    
    if not TELETHON_AVAILABLE:
        print("Telethon не установлен!")
        print("Установите: pip install telethon")
        return
    
    api_id = os.getenv('TELEGRAM_API_ID')
    api_hash = os.getenv('TELEGRAM_API_HASH')
    phone = os.getenv('TELEGRAM_PHONE')
    post_url = os.getenv('TELEGRAM_POST_URL', '')
    
    if not api_id or not api_hash:
        print("\nНеобходимы API_ID и API_HASH!")
        print("\nКак получить:")
        print("1. Перейдите на https://my.telegram.org/apps")
        print("2. Войдите с вашим номером телефона")
        print("3. Создайте приложение")
        print("4. Скопируйте api_id и api_hash")
        print("\nДобавьте в .env файл:")
        print("TELEGRAM_API_ID=ваш_api_id")
        print("TELEGRAM_API_HASH=ваш_api_hash")
        print("TELEGRAM_PHONE=+79991234567")
        print("TELEGRAM_POST_URL=https://t.me/channel/123")
        return
    
    if not post_url:
        print("\nНе указана ссылка на пост!")
        print("Добавьте в .env: TELEGRAM_POST_URL=https://t.me/channel/123")
        return
    
    try:
        viewer = TelegramViewer(
            api_id=int(api_id),
            api_hash=api_hash,
            phone=phone
        )
        
        await viewer.connect()
        
        count = int(os.getenv('VIEWS_COUNT', '5'))
        await viewer.view_post_multiple(
            post_url=post_url,
            count=count,
            delay_range=(3, 6)
        )
        
        await viewer.disconnect()
        
        print("\nГотово! Проверьте счетчик просмотров на посте.")
        
    except Exception as e:
        print(f"\nОшибка: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
