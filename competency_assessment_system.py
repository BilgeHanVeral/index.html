#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Competency Assessment System
Comprehensive employee competency evaluation system with multi-level testing
"""

import json
import random
from typing import Dict, List, Tuple
from datetime import datetime

class CompetencyAssessment:
    def __init__(self):
        # Competency Categories
        self.categories = {
            'YONETSEL': 'Yönetsel Yetkinlikler',
            'FONKSIYONEL': 'Fonksiyonel Yetkinlikler', 
            'TEMEL': 'Temel Yetkinlikler'
        }
        
        # Proficiency Levels
        self.levels = {
            1: 'Basit',
            2: 'Başlangıç',
            3: 'Gelişmekte Olan',
            4: 'Gelişmiş',
            5: 'Profesyonel'
        }
        
        # Result Categories
        self.result_categories = {
            'COK_YETERSIZ': 'Çok Yetersiz (0-5% doğru)',
            'YETERSIZ': 'Yetersiz (6-20% doğru)',
            'YETERLI': 'Yeterli (21-60% doğru)',
            'COK_YETERLI': 'Çok Yeterli (61-100% doğru)'
        }
        
        # Initialize question database
        self.questions = self._initialize_questions()
    
    def _initialize_questions(self):
        """Initialize the comprehensive question database"""
        questions = {}
        
        # Initialize structure
        for category in self.categories.keys():
            questions[category] = {}
            for level in range(1, 6):
                questions[category][level] = []
        
        # Load questions (will be populated by specific methods)
        self._load_yonetsel_questions(questions)
        self._load_fonksiyonel_questions(questions)
        self._load_temel_questions(questions)
        
        return questions
    
    def evaluate_score(self, correct_answers: int, total_questions: int) -> Dict:
        """Evaluate test results and provide recommendations"""
        percentage = (correct_answers / total_questions) * 100
        
        if percentage <= 5:
            category = 'COK_YETERSIZ'
            recommendation = "Acil eğitim ve gelişim programı gerekli. İş başı eğitim öncelikli."
            action = "İşe alınmamalı - Temel eğitim tamamlanmalı"
        elif percentage <= 20:
            category = 'YETERSIZ'
            recommendation = "Eğitim ve gelişim programlarına katılım zorunlu. Yakın takip gerekli."
            action = "Koşullu işe alım - Eğitim programı ile desteklenmeli"
        elif percentage <= 60:
            category = 'YETERLI'
            recommendation = "Performans takibi ve sürekli gelişim programları önerili."
            action = "İşe alınabilir - Gelişim programları ile desteklenmeli"
        else:
            category = 'COK_YETERLI'
            recommendation = "Mükemmel performans. Mentörlük ve liderlik rollerinde değerlendirilebilir."
            action = "İşe alınabilir - Liderlik potansiyeli mevcut"
        
        return {
            'percentage': percentage,
            'category': category,
            'category_name': self.result_categories[category],
            'recommendation': recommendation,
            'action': action,
            'correct_answers': correct_answers,
            'total_questions': total_questions
        }
    
    def generate_test(self, category: str, level: int, question_count: int = 30) -> List[Dict]:
        """Generate a test for specific category and level"""
        if category not in self.questions or level not in self.questions[category]:
            return []
        
        available_questions = self.questions[category][level]
        if len(available_questions) < question_count:
            question_count = len(available_questions)
        
        return random.sample(available_questions, question_count)
    
    def _load_yonetsel_questions(self, questions: Dict):
        """Load Managerial Competency questions"""
        # Level 1 - Basit
        questions['YONETSEL'][1] = [
            {
                "id": "Y1_001",
                "question": "Bir ekip lideri olarak, ekip üyelerinden birinin sürekli geç kalması durumunda ilk yapmanız gereken nedir?",
                "options": {
                    "A": "Hemen disiplin cezası vermek",
                    "B": "Kişiyle birebir konuşarak sebeplerini anlamak",
                    "C": "Diğer ekip üyelerine örnek olması için uyarmak",
                    "D": "Üst yönetime bildirmek"
                },
                "correct_answer": "B",
                "difficulty": "Basit",
                "competency": "Liderlik"
            },
            {
                "id": "Y1_002",
                "question": "Ekibinizde bir çatışma yaşandığında öncelikle ne yaparsınız?",
                "options": {
                    "A": "Tarafları ayrı ayrı dinlerim",
                    "B": "Çatışmayı görmezden gelirim",
                    "C": "En kıdemli kişinin haklı olduğunu varsayarım",
                    "D": "Hemen karar veririm"
                },
                "correct_answer": "A",
                "difficulty": "Basit",
                "competency": "Çatışma Yönetimi"
            },
            {
                "id": "Y1_003",
                "question": "Yeni bir proje başlarken ekip üyelerine ne şekilde yaklaşırsınız?",
                "options": {
                    "A": "Sadece sonucu söylerim, süreç onların sorunu",
                    "B": "Hedefleri net şekilde açıklar, beklentileri belirlerim",
                    "C": "Her şeyi kendim yaparım",
                    "D": "Ekibin kendi kendine çözmesini beklerim"
                },
                "correct_answer": "B",
                "difficulty": "Basit",
                "competency": "Hedef Belirleme"
            }
        ]
        
        # Additional questions for other levels would be added here
        # For brevity, I'll create a representative sample for each level
        
    def _load_fonksiyonel_questions(self, questions: Dict):
        """Load Functional Competency questions"""
        questions['FONKSIYONEL'][1] = [
            {
                "id": "F1_001",
                "question": "İş Sağlığı ve Güvenliği kapsamında, çalışma alanınızda dikkat etmeniz gereken en önemli kural nedir?",
                "options": {
                    "A": "Kişisel Koruyucu Donanım kullanımı",
                    "B": "Hızlı çalışmak",
                    "C": "Fazla mesai yapmak",
                    "D": "Sessiz çalışmak"
                },
                "correct_answer": "A",
                "difficulty": "Basit",
                "competency": "İSG Bilinci"
            }
        ]
    
    def _load_temel_questions(self, questions: Dict):
        """Load Core Competency questions"""
        questions['TEMEL'][1] = [
            {
                "id": "T1_001",
                "question": "İş disiplini açısından, verilen görevleri tamamlamak için en önemli faktör nedir?",
                "options": {
                    "A": "Mükemmel olmaya çalışmak",
                    "B": "Zamanında ve eksiksiz teslim etmek",
                    "C": "En hızlı şekilde bitirmek",
                    "D": "Başkalarından yardım almak"
                },
                "correct_answer": "B",
                "difficulty": "Basit",
                "competency": "İş Disiplini"
            }
        ]

# Example usage and test runner
if __name__ == "__main__":
    assessment = CompetencyAssessment()
    
    # Example test generation
    test_questions = assessment.generate_test('YONETSEL', 1, 3)
    
    print("=== YETKİNLİK DEĞERLENDİRME SİSTEMİ ===")
    print("Örnek Test Soruları:")
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n{i}. {question['question']}")
        for key, value in question['options'].items():
            print(f"   {key}) {value}")
        print(f"   Doğru Cevap: {question['correct_answer']}")
        print(f"   Zorluk: {question['difficulty']}")
        print(f"   Yetkinlik: {question['competency']}")
    
    # Example evaluation
    print("\n=== ÖRNEK DEĞERLENDİRME ===")
    result = assessment.evaluate_score(25, 30)
    print(f"Doğru Cevap: {result['correct_answers']}/{result['total_questions']}")
    print(f"Yüzde: %{result['percentage']:.1f}")
    print(f"Kategori: {result['category_name']}")
    print(f"Öneri: {result['recommendation']}")
    print(f"Aksiyon: {result['action']}")