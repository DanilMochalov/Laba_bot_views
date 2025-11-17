import random
import time
import os
from datetime import datetime
from typing import List, Dict, Optional
import json

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


class ViewSimulator:
    def __init__(self, post_url: Optional[str] = None, bot_token: Optional[str] = None):
        self.post_url = post_url or os.getenv('TELEGRAM_POST_URL', 'https://t.me/channel/123')
        self.bot_token = bot_token or os.getenv('TELEGRAM_BOT_TOKEN')
        self.views = []
        self.start_time = datetime.now()
        
    def generate_fake_view(self, user_id: int) -> Dict:
        return {
            'user_id': user_id,
            'timestamp': datetime.now().isoformat(),
            'view_duration': random.uniform(0.5, 2.0),
            'ip_address': f"192.168.1.{random.randint(1, 255)}",
            'user_agent': random.choice([
                'TelegramBot/1.0',
                'TelegramAndroid/8.0',
                'TelegramiOS/9.0'
            ])
        }
    
    def simulate_organic_views(self, count: int, delay_range: tuple = (1, 5)):
        print(f"Симуляция {count} органических просмотров...")
        for i in range(count):
            view = self.generate_fake_view(user_id=random.randint(1000, 9999))
            view['type'] = 'organic'
            self.views.append(view)
            time.sleep(random.uniform(delay_range[0], delay_range[1]))
        print(f"Органические просмотры завершены. Всего: {len(self.views)}")
    
    def simulate_fraud_views(self, count: int, delay_range: tuple = (0.1, 0.5)):
        print(f"\nДЕМОНСТРАЦИЯ МЕХАНИЗМА НАКРУТКИ: {count} просмотров\n")
        
        for i in range(count):
            view = self.generate_fake_view(user_id=10000 + i)
            view['type'] = 'fraud'
            view['view_duration'] = random.uniform(0.1, 0.3)
            self.views.append(view)
            time.sleep(random.uniform(delay_range[0], delay_range[1]))
        print(f"Накрученные просмотры завершены. Всего: {len(self.views)}")
    
    def simulate_burst_attack(self, count: int, burst_size: int = 10):
        print(f"\nДЕМОНСТРАЦИЯ BURST ATTACK: {count} просмотров группами по {burst_size}")
        
        for burst in range(count // burst_size):
            for i in range(burst_size):
                view = self.generate_fake_view(user_id=20000 + burst * burst_size + i)
                view['type'] = 'fraud'
                view['view_duration'] = random.uniform(0.05, 0.2)
                self.views.append(view)
            time.sleep(random.uniform(2, 5))
        print(f"Burst attack завершен. Всего: {len(self.views)}")
    
    def get_statistics(self) -> Dict:
        total = len(self.views)
        organic = len([v for v in self.views if v.get('type') == 'organic'])
        fraud = len([v for v in self.views if v.get('type') == 'fraud'])
        
        avg_duration_organic = sum([v['view_duration'] for v in self.views 
                                   if v.get('type') == 'organic']) / max(organic, 1)
        avg_duration_fraud = sum([v['view_duration'] for v in self.views 
                                 if v.get('type') == 'fraud']) / max(fraud, 1)
        
        return {
            'total_views': total,
            'organic_views': organic,
            'fraud_views': fraud,
            'fraud_percentage': (fraud / total * 100) if total > 0 else 0,
            'avg_duration_organic': avg_duration_organic,
            'avg_duration_fraud': avg_duration_fraud,
            'time_span': (datetime.now() - self.start_time).total_seconds()
        }
    
    def save_views(self, filename: str = 'views_data.json'):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.views, f, ensure_ascii=False, indent=2)
        print(f"\nДанные сохранены в {filename}")


def main():
    print("=" * 60)
    print("ДЕМОНСТРАЦИЯ МЕХАНИЗМА НАКРУТКИ ПРОСМОТРОВ")
    print("=" * 60)
    
    post_url = os.getenv('TELEGRAM_POST_URL', 'https://t.me/channel/123')
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN', None)
    
    print(f"\nСсылка на пост: {post_url}")
    if bot_token:
        print(f"Токен бота: задан (длина: {len(bot_token)})")
    else:
        print("Токен бота: не задан (используется симуляция)\n")
    
    simulator = ViewSimulator(post_url=post_url, bot_token=bot_token)
    
    print("\n1. Симуляция органических просмотров...")
    simulator.simulate_organic_views(count=5, delay_range=(0.5, 1.5))
    
    print("\n2. Демонстрация механизма накрутки...")
    simulator.simulate_fraud_views(count=10, delay_range=(0.1, 0.3))
    
    print("\n3. Демонстрация burst attack...")
    simulator.simulate_burst_attack(count=10, burst_size=3)
    
    print("\n" + "=" * 60)
    print("СТАТИСТИКА")
    print("=" * 60)
    stats = simulator.get_statistics()
    for key, value in stats.items():
        print(f"{key}: {value}")
    
    simulator.save_views('views_data.json')
    
    print("\n✅ Демонстрация завершена!")
    print("Используйте fraud_detector.py для анализа данных.")


if __name__ == "__main__":
    main()
