import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt


class FraudDetector:
    def __init__(self, views_data: List[Dict]):
        self.views = views_data
        self.df = None
        self.fraud_scores = None
        self._prepare_data()
    
    def _prepare_data(self):
        self.df = pd.DataFrame(self.views)
        self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
        self.df['hour'] = self.df['timestamp'].dt.hour
        self.df['minute'] = self.df['timestamp'].dt.minute
        self.df['second'] = self.df['timestamp'].dt.second
    
    def detect_by_timing_patterns(self) -> List[Tuple[int, float]]:
        print("\n1. Анализ временных паттернов...")
        
        scores = []
        timestamps = self.df['timestamp'].values
        
        for i in range(1, len(timestamps)):
            interval = (timestamps[i] - timestamps[i-1]).total_seconds()
            score = 0.0
            
            if interval < 0.5:
                score += 0.4
            
            if i > 1:
                prev_interval = (timestamps[i-1] - timestamps[i-2]).total_seconds()
                if abs(interval - prev_interval) < 0.1:
                    score += 0.3
            
            view_duration = self.df.iloc[i]['view_duration']
            if view_duration < 0.5:
                score += 0.3
            
            scores.append((i, score))
        
        return scores
    
    def detect_by_user_patterns(self) -> List[Tuple[int, float]]:
        print("2. Анализ паттернов пользователей...")
        
        scores = []
        user_ids = self.df['user_id'].values
        
        for i in range(len(user_ids)):
            score = 0.0
            
            if i > 0 and abs(user_ids[i] - user_ids[i-1]) == 1:
                score += 0.3
            
            if 10000 <= user_ids[i] <= 20000:
                score += 0.2
            
            user_agent = self.df.iloc[i]['user_agent']
            if 'Bot' in user_agent:
                score += 0.3
            
            scores.append((i, score))
        
        return scores
    
    def detect_by_statistical_anomalies(self) -> np.ndarray:
        print("3. Статистический анализ аномалий (Isolation Forest)...")
        
        features = self.df[['view_duration', 'hour', 'minute', 'user_id']].copy()
        
        scaler = StandardScaler()
        features_scaled = scaler.fit_transform(features)
        
        isolation_forest = IsolationForest(
            contamination=0.2,
            random_state=42
        )
        anomaly_scores = isolation_forest.fit_predict(features_scaled)
        
        fraud_probabilities = (1 - (anomaly_scores + 1) / 2)
        
        return fraud_probabilities
    
    def detect_by_rate_limiting(self) -> List[Tuple[int, float]]:
        print("4. Анализ скорости просмотров...")
        
        scores = []
        timestamps = self.df['timestamp'].values
        window_seconds = 10
        
        for i in range(len(timestamps)):
            current_time = timestamps[i]
            window_start = current_time - timedelta(seconds=window_seconds)
            
            views_in_window = sum(
                (timestamps >= window_start) & (timestamps <= current_time)
            )
            
            score = 0.0
            if views_in_window > 5:
                score = min(1.0, views_in_window / 10)
            
            scores.append((i, score))
        
        return scores
    
    def comprehensive_detection(self) -> pd.DataFrame:
        print("\n" + "=" * 60)
        print("КОМПЛЕКСНЫЙ АНАЛИЗ НАКРУТКИ")
        print("=" * 60)
        
        timing_scores = dict(self.detect_by_timing_patterns())
        user_scores = dict(self.detect_by_user_patterns())
        statistical_scores = self.detect_by_statistical_anomalies()
        rate_scores = dict(self.detect_by_rate_limiting())
        
        results = []
        for i in range(len(self.df)):
            timing = timing_scores.get(i, 0.0)
            user = user_scores.get(i, 0.0)
            statistical = statistical_scores[i] if i < len(statistical_scores) else 0.0
            rate = rate_scores.get(i, 0.0)
            
            final_score = (
                timing * 0.25 +
                user * 0.25 +
                statistical * 0.3 +
                rate * 0.2
            )
            
            results.append({
                'index': i,
                'user_id': self.df.iloc[i]['user_id'],
                'timestamp': self.df.iloc[i]['timestamp'],
                'view_duration': self.df.iloc[i]['view_duration'],
                'timing_score': timing,
                'user_score': user,
                'statistical_score': statistical,
                'rate_score': rate,
                'final_fraud_score': final_score,
                'is_fraud': final_score > 0.5,
                'actual_type': self.df.iloc[i].get('type', 'unknown')
            })
        
        results_df = pd.DataFrame(results)
        self.fraud_scores = results_df
        
        return results_df
    
    def print_report(self):
        if self.fraud_scores is None:
            self.comprehensive_detection()
        
        print("\n" + "=" * 60)
        print("ОТЧЕТ ОБ ОБНАРУЖЕНИИ НАКРУТКИ")
        print("=" * 60)
        
        total = len(self.fraud_scores)
        detected_fraud = self.fraud_scores['is_fraud'].sum()
        actual_fraud = (self.fraud_scores['actual_type'] == 'fraud').sum()
        
        print(f"\nВсего просмотров: {total}")
        print(f"Обнаружено накрутки: {detected_fraud} ({detected_fraud/total*100:.1f}%)")
        print(f"Реальная накрутка: {actual_fraud} ({actual_fraud/total*100:.1f}%)")
        
        if actual_fraud > 0:
            true_positives = ((self.fraud_scores['is_fraud']) & 
                            (self.fraud_scores['actual_type'] == 'fraud')).sum()
            precision = true_positives / detected_fraud if detected_fraud > 0 else 0
            recall = true_positives / actual_fraud if actual_fraud > 0 else 0
            
            print(f"\nТочность (Precision): {precision:.2%}")
            print(f"Полнота (Recall): {recall:.2%}")
        
        print("\nТоп-10 самых подозрительных просмотров:")
        top_suspicious = self.fraud_scores.nlargest(10, 'final_fraud_score')
        print(top_suspicious[['user_id', 'timestamp', 'final_fraud_score', 'is_fraud']].to_string())
    
    def visualize_results(self, save_path: str = 'fraud_detection_plot.png'):
        if self.fraud_scores is None:
            self.comprehensive_detection()
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        ax1 = axes[0, 0]
        fraud_views = self.fraud_scores[self.fraud_scores['is_fraud']]
        organic_views = self.fraud_scores[~self.fraud_scores['is_fraud']]
        
        ax1.scatter(organic_views['timestamp'], organic_views['final_fraud_score'], 
                   alpha=0.6, label='Органические', color='green')
        ax1.scatter(fraud_views['timestamp'], fraud_views['final_fraud_score'], 
                   alpha=0.6, label='Накрутка', color='red')
        ax1.set_xlabel('Время')
        ax1.set_ylabel('Скоринг накрутки')
        ax1.set_title('Временная линия просмотров')
        ax1.legend()
        ax1.tick_params(axis='x', rotation=45)
        
        ax2 = axes[0, 1]
        ax2.hist(organic_views['view_duration'], bins=20, alpha=0.7, 
                label='Органические', color='green')
        ax2.hist(fraud_views['view_duration'], bins=20, alpha=0.7, 
                label='Накрутка', color='red')
        ax2.set_xlabel('Длительность просмотра (сек)')
        ax2.set_ylabel('Количество')
        ax2.set_title('Распределение длительности просмотров')
        ax2.legend()
        
        ax3 = axes[1, 0]
        ax3.hist(self.fraud_scores['final_fraud_score'], bins=30, alpha=0.7, color='blue')
        ax3.axvline(x=0.5, color='red', linestyle='--', label='Порог')
        ax3.set_xlabel('Скоринг накрутки')
        ax3.set_ylabel('Количество просмотров')
        ax3.set_title('Распределение скоринга накрутки')
        ax3.legend()
        
        ax4 = axes[1, 1]
        components = ['timing_score', 'user_score', 'statistical_score', 'rate_score']
        avg_scores = [self.fraud_scores[comp].mean() for comp in components]
        ax4.bar(components, avg_scores, color=['orange', 'purple', 'cyan', 'pink'])
        ax4.set_ylabel('Средний скоринг')
        ax4.set_title('Вклад различных методов обнаружения')
        ax4.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\nГрафики сохранены в {save_path}")


def main():
    print("=" * 60)
    print("АНАЛИЗАТОР НАКРУТКИ ПРОСМОТРОВ")
    print("=" * 60)
    
    try:
        with open('views_data.json', 'r', encoding='utf-8') as f:
            views_data = json.load(f)
        print(f"\nЗагружено {len(views_data)} просмотров")
    except FileNotFoundError:
        print("\n❌ Файл views_data.json не найден!")
        print("Сначала запустите bot_simulator.py для генерации данных.")
        return
    
    detector = FraudDetector(views_data)
    results = detector.comprehensive_detection()
    detector.print_report()
    detector.visualize_results()
    
    results.to_csv('fraud_detection_results.csv', index=False, encoding='utf-8')
    print("\nРезультаты сохранены в fraud_detection_results.csv")


if __name__ == "__main__":
    main()
