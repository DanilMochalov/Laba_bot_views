import time
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from collections import defaultdict, deque
import hashlib


class RateLimiter:
    def __init__(self, max_requests: int = 5, window_seconds: int = 10):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(deque)
    
    def is_allowed(self, user_id: int) -> bool:
        now = datetime.now()
        user_requests = self.requests[user_id]
        
        while user_requests and (now - user_requests[0]).total_seconds() > self.window_seconds:
            user_requests.popleft()
        
        if len(user_requests) >= self.max_requests:
            return False
        
        user_requests.append(now)
        return True
    
    def get_remaining_requests(self, user_id: int) -> int:
        now = datetime.now()
        user_requests = self.requests[user_id]
        
        while user_requests and (now - user_requests[0]).total_seconds() > self.window_seconds:
            user_requests.popleft()
        
        return max(0, self.max_requests - len(user_requests))


class BehaviorAnalyzer:
    def __init__(self):
        self.user_profiles = defaultdict(dict)
        self.suspicious_patterns = []
    
    def analyze_view(self, user_id: int, view_data: Dict) -> Dict:
        profile = self.user_profiles[user_id]
        
        if 'views_count' not in profile:
            profile['views_count'] = 0
            profile['total_duration'] = 0
            profile['first_view'] = datetime.now()
            profile['last_view'] = datetime.now()
            profile['view_times'] = []
        
        profile['views_count'] += 1
        profile['total_duration'] += view_data.get('view_duration', 0)
        profile['last_view'] = datetime.now()
        profile['view_times'].append(datetime.now())
        
        suspicion_score = 0.0
        reasons = []
        
        time_span = (profile['last_view'] - profile['first_view']).total_seconds()
        if time_span > 0:
            views_per_second = profile['views_count'] / time_span
            if views_per_second > 1.0:
                suspicion_score += 0.3
                reasons.append("Слишком высокая скорость просмотров")
        
        avg_duration = profile['total_duration'] / profile['views_count']
        if avg_duration < 0.5:
            suspicion_score += 0.3
            reasons.append("Слишком короткие просмотры")
        
        if len(profile['view_times']) >= 3:
            intervals = []
            for i in range(1, len(profile['view_times'])):
                interval = (profile['view_times'][i] - profile['view_times'][i-1]).total_seconds()
                intervals.append(interval)
            
            if len(intervals) > 1:
                avg_interval = sum(intervals) / len(intervals)
                variance = sum((x - avg_interval) ** 2 for x in intervals) / len(intervals)
                if variance < 0.1:
                    suspicion_score += 0.4
                    reasons.append("Равномерные интервалы между просмотрами")
        
        return {
            'suspicion_score': suspicion_score,
            'is_suspicious': suspicion_score > 0.5,
            'reasons': reasons,
            'user_profile': dict(profile)
        }


class IPReputationChecker:
    def __init__(self):
        self.ip_reputation = defaultdict(int)
        self.blocked_ips = set()
        self.suspicious_ips = set()
    
    def check_ip(self, ip_address: str) -> Dict:
        if ip_address in self.blocked_ips:
            return {
                'allowed': False,
                'reason': 'IP заблокирован'
            }
        
        reputation = self.ip_reputation[ip_address]
        
        if reputation < -10:
            self.blocked_ips.add(ip_address)
            return {
                'allowed': False,
                'reason': 'Низкая репутация IP'
            }
        
        if ip_address in self.suspicious_ips:
            return {
                'allowed': True,
                'warning': True,
                'reason': 'IP в списке подозрительных'
            }
        
        return {
            'allowed': True,
            'warning': False
        }
    
    def report_suspicious_activity(self, ip_address: str):
        self.ip_reputation[ip_address] -= 1
        if self.ip_reputation[ip_address] <= -5:
            self.suspicious_ips.add(ip_address)


class DeviceFingerprinting:
    @staticmethod
    def create_fingerprint(user_agent: str, ip_address: str, 
                          additional_data: Optional[Dict] = None) -> str:
        data = f"{user_agent}|{ip_address}"
        if additional_data:
            data += f"|{additional_data}"
        
        fingerprint = hashlib.sha256(data.encode()).hexdigest()
        return fingerprint
    
    @staticmethod
    def check_fingerprint_similarity(fp1: str, fp2: str) -> float:
        return 1.0 if fp1 == fp2 else 0.0


class AntiFraudSystem:
    def __init__(self):
        self.rate_limiter = RateLimiter(max_requests=5, window_seconds=10)
        self.behavior_analyzer = BehaviorAnalyzer()
        self.ip_checker = IPReputationChecker()
        self.blocked_users = set()
        self.allowed_views = []
        self.blocked_views = []
    
    def process_view_request(self, user_id: int, view_data: Dict) -> Dict:
        result = {
            'allowed': False,
            'reasons': [],
            'warnings': []
        }
        
        if user_id in self.blocked_users:
            result['reasons'].append('Пользователь заблокирован')
            self.blocked_views.append({
                'user_id': user_id,
                'timestamp': datetime.now(),
                'reason': 'blocked_user'
            })
            return result
        
        if not self.rate_limiter.is_allowed(user_id):
            result['reasons'].append('Превышен лимит скорости запросов')
            self.blocked_views.append({
                'user_id': user_id,
                'timestamp': datetime.now(),
                'reason': 'rate_limit'
            })
            return result
        
        ip_address = view_data.get('ip_address', '')
        ip_check = self.ip_checker.check_ip(ip_address)
        if not ip_check['allowed']:
            result['reasons'].append(ip_check['reason'])
            self.blocked_views.append({
                'user_id': user_id,
                'timestamp': datetime.now(),
                'reason': 'ip_blocked'
            })
            return result
        
        if ip_check.get('warning'):
            result['warnings'].append('Подозрительный IP-адрес')
        
        behavior_analysis = self.behavior_analyzer.analyze_view(user_id, view_data)
        if behavior_analysis['is_suspicious']:
            result['reasons'].extend(behavior_analysis['reasons'])
            self.ip_checker.report_suspicious_activity(ip_address)
            
            if behavior_analysis['suspicion_score'] > 0.8:
                self.blocked_users.add(user_id)
                result['reasons'].append('Пользователь заблокирован из-за подозрительного поведения')
                self.blocked_views.append({
                    'user_id': user_id,
                    'timestamp': datetime.now(),
                    'reason': 'suspicious_behavior'
                })
                return result
        
        fingerprint = DeviceFingerprinting.create_fingerprint(
            view_data.get('user_agent', ''),
            ip_address
        )
        
        result['allowed'] = True
        result['fingerprint'] = fingerprint
        result['remaining_requests'] = self.rate_limiter.get_remaining_requests(user_id)
        
        self.allowed_views.append({
            'user_id': user_id,
            'timestamp': datetime.now(),
            'fingerprint': fingerprint
        })
        
        return result
    
    def get_statistics(self) -> Dict:
        total_requests = len(self.allowed_views) + len(self.blocked_views)
        blocked_count = len(self.blocked_views)
        
        return {
            'total_requests': total_requests,
            'allowed_views': len(self.allowed_views),
            'blocked_views': blocked_count,
            'block_rate': (blocked_count / total_requests * 100) if total_requests > 0 else 0,
            'blocked_users': len(self.blocked_users),
            'blocked_ips': len(self.ip_checker.blocked_ips),
            'suspicious_ips': len(self.ip_checker.suspicious_ips)
        }
    
    def print_report(self):
        stats = self.get_statistics()
        
        print("\n" + "=" * 60)
        print("ОТЧЕТ СИСТЕМЫ ЗАЩИТЫ ОТ НАКРУТКИ")
        print("=" * 60)
        print(f"\nВсего запросов: {stats['total_requests']}")
        print(f"Разрешено: {stats['allowed_views']}")
        print(f"Заблокировано: {stats['blocked_views']} ({stats['block_rate']:.1f}%)")
        print(f"\nЗаблокированных пользователей: {stats['blocked_users']}")
        print(f"Заблокированных IP: {stats['blocked_ips']}")
        print(f"Подозрительных IP: {stats['suspicious_ips']}")
        
        if self.blocked_views:
            print("\nПричины блокировок:")
            reasons = {}
            for view in self.blocked_views:
                reason = view['reason']
                reasons[reason] = reasons.get(reason, 0) + 1
            
            for reason, count in reasons.items():
                print(f"  {reason}: {count}")


def test_protection_system():
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ СИСТЕМЫ ЗАЩИТЫ ОТ НАКРУТКИ")
    print("=" * 60)
    
    system = AntiFraudSystem()
    
    print("\n1. Тест нормальных просмотров...")
    for i in range(3):
        result = system.process_view_request(
            user_id=1000 + i,
            view_data={
                'view_duration': random.uniform(1.0, 3.0),
                'ip_address': f"192.168.1.{100 + i}",
                'user_agent': 'TelegramAndroid/8.0'
            }
        )
        print(f"  Пользователь {1000 + i}: {'✓ Разрешен' if result['allowed'] else '✗ Заблокирован'}")
        time.sleep(1)
    
    print("\n2. Тест обнаружения накрутки (быстрые просмотры)...")
    for i in range(10):
        result = system.process_view_request(
            user_id=2000,
            view_data={
                'view_duration': 0.1,
                'ip_address': '192.168.1.200',
                'user_agent': 'TelegramBot/1.0'
            }
        )
        print(f"  Попытка {i+1}: {'✓ Разрешен' if result['allowed'] else '✗ Заблокирован'}")
        if not result['allowed']:
            print(f"    Причина: {', '.join(result['reasons'])}")
        time.sleep(0.2)
    
    print("\n3. Тест обнаружения burst attack...")
    for i in range(15):
        result = system.process_view_request(
            user_id=3000 + (i % 3),
            view_data={
                'view_duration': 0.2,
                'ip_address': f"192.168.1.{210 + (i % 3)}",
                'user_agent': 'TelegramBot/1.0'
            }
        )
        if i < 5 or not result['allowed']:
            print(f"  Попытка {i+1}: {'✓ Разрешен' if result['allowed'] else '✗ Заблокирован'}")
        time.sleep(0.1)
    
    system.print_report()


if __name__ == "__main__":
    test_protection_system()
