import telebot
import json
from typing import Dict, List, Optional
from openai import OpenAI  # Используем официальную библиотеку OpenAI

class DeepSeekGiftBot:
    def __init__(self, telegram_token: str, deepseek_api_key: str):
        """
        Инициализация бота для подбора подарков с использованием DeepSeek API
        
        Args:
            telegram_token: Токен Telegram бота от @BotFather
            deepseek_api_key: API ключ DeepSeek (НЕ ПОКАЗЫВАЙТЕ ЕГО!)
        """
        self.bot = telebot.TeleBot(telegram_token)
        
        # Инициализация клиента DeepSeek
        self.client = OpenAI(
            api_key=deepseek_api_key,
            base_url="https://api.artemox.com/v1",
        )
        
        # База подарков для быстрого доступа
        self.gift_database = self._create_gift_database()
        
        # Состояния пользователей
        self.user_sessions = {}
        
        # Регистрация обработчиков
        self._register_handlers()
        
        print("🤖 Бот для подбора подарков с DeepSeek AI запущен!")
        print("🔗 Подключено к DeepSeek API через прокси")
    
    def _create_gift_database(self) -> Dict:
        """Создание локальной базы подарков с новыми бюджетными категориями"""
        return {
            "программист": {
                "1000": [
                    "📚 Книга 'Чистый код' Роберта Мартина (букинистика)",
                    "💻 Набор стикеров для ноутбука с прикольными надписями",
                    "☕ Кружка 'Hello World' с термоизменением",
                    "🎮 Недорогой коврик для мыши с RGB подсветкой",
                    "🔌 Органайзер для проводов и кабелей"
                ],
                "1000-3000": [
                    "⌨️ Механическая клавиатура TKL формата (Redragon)",
                    "🎧 Проводные наушники с хорошим звуком",
                    "💡 LED-лента с управлением для рабочего места",
                    "📓 Ежедневник для разработчика Moleskine",
                    "🖱️ Игровая мышь Logitech G102"
                ],
                "3000-5000": [
                    "🎧 Беспроводные наушники JBL Tune",
                    "📚 Подписка на Ozon Premium на год",
                    "🖥️ Портативный монитор 15 дюймов",
                    "⌨️ Клавиатура Logitech MX Keys Mini",
                    "💾 Внешний SSD на 500GB"
                ],
                "5000-10000": [
                    "🎧 Наушники Sony с шумоподавлением",
                    "⌚ Умные часы Xiaomi Mi Band 8",
                    "💡 Умная колонка Яндекс Станция Лайт",
                    "📱 Внешний аккумулятор 20000 mAh",
                    "🎮 Геймпад Xbox для ПК"
                ],
                "10000+": [
                    "💻 MacBook Pro для профессиональной разработки",
                    "🖥️ Монитор 4K 27 дюймов",
                    "🎓 Годовой доступ к платформе LeetCode Premium",
                    "🏢 Эргономичное кресло Ergohuman",
                    "⌨️ Клавиатура Keychron Q1 Pro"
                ]
            },
            "врач": {
                "1000": [
                    "🩺 Стетоскоп Littmann Classic III (базовая модель)",
                    "📓 Карманный анатомический атлас",
                    "💊 Компактный органайзер для лекарств",
                    "☕ Термокружка с медицинской символикой",
                    "📚 Книга 'Записки врача'"
                ],
                "1000-3000": [
                    "🩺 Стетоскоп Littmann с гравировкой",
                    "⌚ Фитнес-браслет Xiaomi Mi Band",
                    "📱 Держатель для телефона в кабинет",
                    "💡 Ночник с датчиком движения",
                    "📚 Профессиональная медицинская литература"
                ],
                "3000-5000": [
                    "⌚ Apple Watch SE (б/у)",
                    "💆‍♂️ Массажер для шеи и плеч",
                    "🎓 Онлайн-курс по медицинской статистике",
                    "🧳 Сумка для врача кожаная",
                    "📖 Подписка на медицинский журнал"
                ],
                "5000-10000": [
                    "⌚ Apple Watch Series 7 (б/у)",
                    "🔬 Портативный микроскоп для диагностики",
                    "💺 Ортопедическое кресло для работы",
                    "🎫 Сертификат на конференцию терапевтов",
                    "💻 Планшет Samsung Tab A"
                ],
                "10000+": [
                    "⌚ Apple Watch Ultra",
                    "🏖️ Путевка в санаторий на 7 дней",
                    "🔬 Профессиональный дерматоскоп",
                    "✈️ Билет на международный медицинский конгресс",
                    "💻 iPad Pro для работы с медкартами"
                ]
            },
            "учитель": {
                "1000": [
                    "✏️ Набор цветных маркеров для доски",
                    "📔 Планировщик уроков",
                    "☕ Кружка с благодарственной надписью",
                    "🌱 Комнатное растение в горшке",
                    "🎨 Набор открыток ручной работы"
                ],
                "1000-3000": [
                    "📱 Стилус для планшета",
                    "🎤 Проводной микрофон для лекций",
                    "📚 Книга по педагогике",
                    "🎫 Билет в театр",
                    "🧩 Набор развивающих игр"
                ],
                "3000-5000": [
                    "📱 Графический планшет Wacom Intuos",
                    "🎤 Беспроводной микрофон-петличка",
                    "📚 Kindle с предустановленными книгами",
                    "🎓 Курс повышения квалификации",
                    "🎫 Абонемент в бассейн на месяц"
                ],
                "5000-10000": [
                    "💻 Chromebook для работы",
                    "📊 Интерактивная ручка для записей",
                    "🎤 Портативная колонка JBL",
                    "🎫 Абонемент в музеи на год",
                    "📱 Планшет Huawei MediaPad"
                ],
                "10000+": [
                    "💻 MacBook Air для подготовки материалов",
                    "📷 Видеокамера для записи уроков",
                    "✈️ Образовательный тур за границу",
                    "🏛️ Экскурсионный тур по Золотому кольцу",
                    "🎓 Магистерская программа (сертификат)"
                ]
            }
        }
    
    def _get_budget_display(self, budget_key: str) -> str:
        """Возвращает отображаемое название бюджета"""
        displays = {
            "1000": "до 1,000 ₽",
            "1000-3000": "1,000 - 3,000 ₽",
            "3000-5000": "3,000 - 5,000 ₽",
            "5000-10000": "5,000 - 10,000 ₽",
            "10000+": "от 10,000 ₽"
        }
        return displays.get(budget_key, budget_key)
    
    def _ask_deepseek(self, profession: str, budget: str, interests: str = "", 
                     age: int = None, gender: str = "") -> Optional[List[str]]:
        """
        Запрос к DeepSeek API для получения персонализированных рекомендаций
        
        Returns:
            Список подарков от AI или None при ошибке
        """
        try:
            # Формируем промпт
            prompt = f"""
            Ты эксперт по подбору подарков. Подбери 5 идеальных подарков для человека со следующими параметрами:
            
            👨‍💼 Профессия: {profession}
            💰 Бюджет: {budget} ({self._get_budget_display(budget)})
            {"🎯 Интересы и хобби: " + interests if interests else ""}
            {"📅 Возраст: " + str(age) if age else ""}
            {"👤 Пол: " + gender if gender else ""}
            
            Требования к ответу:
            1. Предложи 5 разных подарков
            2. Каждый подарок должен быть полезным и уместным для этой профессии
            3. Учитывай бюджетные ограничения: {self._get_budget_display(budget)}
            4. Добавь краткое описание каждого подарка (одно предложение)
            5. Начни каждый пункт с подходящего эмодзи
            6. Будь креативным и современным
            7. По возможности указывай конкретные бренды или модели
            
            Формат ответа (только список подарков, без лишнего текста):
            1. 🎁 [Название подарка] - [Краткое описание, цена примерно в рамках бюджета]
            2. ...
            """
            
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "Ты помогаешь подбирать подарки для людей разных профессий. Отвечай кратко, по делу, используй эмодзи."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            # Парсим ответ
            content = response.choices[0].message.content
            gifts = []
            
            for line in content.split('\n'):
                line = line.strip()
                if line and any(c.isdigit() or c in ['🎁', '🎯', '💡', '✨', '🎨', '📚', '💻', '⌚'] for c in line[:2]):
                    # Убираем номер, если есть
                    if line[0].isdigit() and line[1] in ['.', ')']:
                        line = line[2:].strip()
                    gifts.append(line)
            
            return gifts[:5]  # Возвращаем до 5 подарков
            
        except Exception as e:
            print(f"❌ Ошибка DeepSeek API: {e}")
            return None
    
    def get_gift_recommendations(self, profession: str, budget: str, 
                                use_ai: bool = True, **kwargs) -> List[str]:
        """
        Получение рекомендаций подарков
        
        Args:
            profession: Профессия
            budget: Бюджетная категория (1000, 1000-3000, 3000-5000, 5000-10000, 10000+)
            use_ai: Использовать ли DeepSeek AI
            **kwargs: Дополнительные параметры (интересы, возраст, пол)
        
        Returns:
            Список подарков
        """
        # Пробуем получить от AI
        if use_ai:
            ai_gifts = self._ask_deepseek(
                profession=profession,
                budget=budget,
                interests=kwargs.get('interests', ''),
                age=kwargs.get('age'),
                gender=kwargs.get('gender', '')
            )
            
            if ai_gifts:
                return ai_gifts
        
        # Fallback на локальную базу
        profession_lower = profession.lower()
        
        # Ищем похожую профессию в базе
        for prof_key in self.gift_database:
            if prof_key in profession_lower:
                return self.gift_database[prof_key].get(budget, self._get_universal_gifts(budget))
        
        # Универсальные подарки
        return self._get_universal_gifts(budget)
    
    def _get_universal_gifts(self, budget: str) -> List[str]:
        """Универсальные подарки для любой профессии"""
        universal = {
            "1000": [
                "🎁 Подарочный сертификат Ozon на 1000 рублей",
                "☕ Набор чая в подарочной упаковке",
                "📚 Книга бестселлер в мягкой обложке",
                "🎨 Набор для творчества (скетчбук + карандаши)",
                "🍫 Премиум набор шоколада"
            ],
            "1000-3000": [
                "📱 Внешний аккумулятор Xiaomi на 10000 mAh",
                "🎧 Наушники JBL Tune 510BT",
                "☕ Кофемашина капсульная (б/у)",
                "📚 Серия книг любимого автора",
                "🧩 Настольная игра 'Манчкин' или 'Уно'"
            ],
            "3000-5000": [
                "💡 Умная колонка Яндекс Станция Лайт",
                "🎧 Наушники Marshall Major IV",
                "⌚ Фитнес-браслет Xiaomi Mi Band 8",
                "📱 Подписка на онлайн-кинотеатр на год",
                "🎫 Сертификат на мастер-класс"
            ],
            "5000-10000": [
                "🎧 Наушники Sony WH-CH720N",
                "📱 Электронная книга PocketBook",
                "⌚ Умные часы Amazfit GTS 4",
                "💺 Ортопедическая подушка для сна",
                "🎫 Сертификат на SPA на двоих"
            ],
            "10000+": [
                "📱 Смартфон среднего класса (Redmi Note)",
                "⌚ Apple Watch SE",
                "💻 Планшет Samsung Tab A8",
                "🎧 Наушники Sony WH-1000XM4",
                "✈️ Путевка на двоих на 3 дня"
            ]
        }
        return universal.get(budget, universal["1000-3000"])
    
    def _register_handlers(self):
        """Регистрация обработчиков команд Telegram"""
        
        @self.bot.message_handler(commands=['start'])
        def start(message):
            user_id = message.from_user.id
            self.user_sessions[user_id] = {"step": "main"}
            
            markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
            markup.add("🎁 Подобрать подарок", "🤖 AI Подбор", "📋 Примеры", "ℹ️ Помощь")
            
            welcome = (
                "🎁 *Добро пожаловать в GiftBot с DeepSeek AI!*\n\n"
                "Я помогу найти идеальный подарок, используя искусственный интеллект DeepSeek.\n\n"
                "✨ *Возможности:*\n"
                "• 🤖 Умный подбор от DeepSeek AI\n"
                "• 👨‍💼 Учет профессии и интересов\n"
                "• 💰 Подбор по бюджету (5 категорий)\n"
                "• 🎯 Персонализированные рекомендации\n\n"
                "*Бюджетные категории:*\n"
                "💰 до 1,000 ₽\n"
                "💵 1,000 - 3,000 ₽\n"
                "💶 3,000 - 5,000 ₽\n"
                "💷 5,000 - 10,000 ₽\n"
                "💎 от 10,000 ₽\n\n"
                "Выберите действие ниже 👇"
            )
            
            self.bot.send_message(
                message.chat.id,
                welcome,
                parse_mode="Markdown",
                reply_markup=markup
            )
        
        @self.bot.message_handler(commands=['ai'])
        def ai_gift(message):
            user_id = message.from_user.id
            self.user_sessions[user_id] = {
                "step": "ai_profession",
                "mode": "ai"
            }
            
            self.bot.send_message(
                message.chat.id,
                "🤖 *AI-подбор от DeepSeek*\n\n"
                "Введите профессию человека:\n"
                "*Пример:* программист, врач, учитель, дизайнер",
                parse_mode="Markdown"
            )
        
        @self.bot.message_handler(func=lambda message: True)
        def handle_all_messages(message):
            user_id = message.from_user.id
            text = message.text.strip()
            
            if user_id not in self.user_sessions:
                self.user_sessions[user_id] = {"step": "main"}
            
            step = self.user_sessions[user_id].get("step", "main")
            
            # Главное меню
            if step == "main":
                if "подобрать подарок" in text.lower() or "ai подбор" in text.lower():
                    ai_gift(message)
                elif "примеры" in text.lower():
                    self._send_examples(message)
                elif "помощь" in text.lower():
                    self._send_help(message)
            
            # AI подбор: этап 1 - профессия
            elif step == "ai_profession":
                if len(text) < 2:
                    self.bot.reply_to(message, "Введите профессию подробнее")
                    return
                
                self.user_sessions[user_id]["profession"] = text
                self.user_sessions[user_id]["step"] = "ai_budget"
                
                markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
                markup.add(
                    "💰 до 1,000 ₽",
                    "💵 1,000 - 3,000 ₽",
                    "💶 3,000 - 5,000 ₽",
                    "💷 5,000 - 10,000 ₽",
                    "💎 от 10,000 ₽",
                    "↩️ Назад"
                )
                
                self.bot.send_message(
                    message.chat.id,
                    f"👨‍💼 *Профессия:* {text}\n\n"
                    "💸 *Выберите бюджет:*",
                    parse_mode="Markdown",
                    reply_markup=markup
                )
            
            # AI подбор: этап 2 - бюджет
            elif step == "ai_budget":
                if "назад" in text.lower():
                    self.user_sessions[user_id]["step"] = "ai_profession"
                    ai_gift(message)
                    return
                
                budget_map = {
                    "до 1,000": "1000",
                    "1,000 - 3,000": "1000-3000", 
                    "3,000 - 5,000": "3000-5000",
                    "5,000 - 10,000": "5000-10000",
                    "от 10,000": "10000+"
                }
                
                budget = None
                for key, value in budget_map.items():
                    if key in text:
                        budget = value
                        break
                
                if budget:
                    self.user_sessions[user_id]["budget"] = budget
                    self.user_sessions[user_id]["step"] = "ai_optional"
                    
                    self.bot.send_message(
                        message.chat.id,
                        f"💰 *Бюджет:* {self._get_budget_display(budget)}\n\n"
                        "Хотите уточнить детали для более точного подбора?\n"
                        "Напишите через запятую:\n"
                        "• Интересы (игры, спорт, книги и т.д.)\n"
                        "• Возраст\n"
                        "• Пол\n\n"
                        "*Пример:* видеоигры, путешествия, 30, мужчина\n"
                        "Или просто отправьте 'нет' для продолжения",
                        parse_mode="Markdown"
                    )
                else:
                    self.bot.reply_to(message, "Выберите бюджет из предложенных вариантов")
            
            # AI подбор: этап 3 - дополнительные параметры
            elif step == "ai_optional":
                if "назад" in text.lower():
                    self.user_sessions[user_id]["step"] = "ai_budget"
                    
                    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
                    markup.add(
                        "💰 до 1,000 ₽",
                        "💵 1,000 - 3,000 ₽",
                        "💶 3,000 - 5,000 ₽",
                        "💷 5,000 - 10,000 ₽",
                        "💎 от 10,000 ₽",
                        "↩️ Назад"
                    )
                    
                    self.bot.send_message(
                        message.chat.id,
                        "💸 *Выберите бюджет:*",
                        parse_mode="Markdown",
                        reply_markup=markup
                    )
                    return
                
                # Получаем данные из сессии
                profession = self.user_sessions[user_id].get("profession", "")
                budget = self.user_sessions[user_id].get("budget", "1000-3000")
                
                # Парсим дополнительные параметры
                interests = ""
                age = None
                gender = ""
                
                if text.lower() != "нет" and len(text) > 1:
                    parts = [p.strip() for p in text.split(',')]
                    
                    # Пытаемся извлечь возраст
                    for part in parts:
                        if part.isdigit() and 1 <= int(part) <= 100:
                            age = int(part)
                            parts.remove(part)
                            break
                    
                    # Пытаемся извлечь пол
                    for part in parts:
                        if any(word in part.lower() for word in ["муж", "парень", "мужчина"]):
                            gender = "мужской"
                            parts.remove(part)
                            break
                        elif any(word in part.lower() for word in ["жен", "девушка", "женщина"]):
                            gender = "женский"
                            parts.remove(part)
                            break
                    
                    # Остальное - интересы
                    if parts:
                        interests = ", ".join(parts)
                
                # Показываем что бот думает
                thinking_msg = self.bot.send_message(
                    message.chat.id,
                    "🤔 *DeepSeek AI подбирает идеальные подарки...*\n\n"
                    "⏳ Это займет несколько секунд",
                    parse_mode="Markdown"
                )
                
                try:
                    # Получаем рекомендации от AI
                    gifts = self.get_gift_recommendations(
                        profession=profession,
                        budget=budget,
                        use_ai=True,
                        interests=interests,
                        age=age,
                        gender=gender
                    )
                    
                    # Формируем ответ
                    response = f"🎁 *Подбор подарков для {profession}*\n\n"
                    
                    if interests:
                        response += f"🎯 *Интересы:* {interests}\n"
                    if age:
                        response += f"📅 *Возраст:* {age}\n"
                    if gender:
                        response += f"👤 *Пол:* {gender}\n"
                    
                    response += f"💰 *Бюджет:* {self._get_budget_display(budget)}\n\n"
                    response += "*Рекомендуемые подарки:*\n\n"
                    
                    for i, gift in enumerate(gifts, 1):
                        response += f"{i}. {gift}\n"
                    
                    response += f"\n✨ *Совет:* Подарок с душой всегда ценнее самого дорогого презента!"
                    
                    # Удаляем сообщение "думает"
                    self.bot.delete_message(message.chat.id, thinking_msg.message_id)
                    
                    # Отправляем результат
                    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
                    markup.add("🎁 Еще подарки", "🤖 Новый поиск", "🏠 Главная")
                    
                    self.bot.send_message(
                        message.chat.id,
                        response,
                        parse_mode="Markdown",
                        reply_markup=markup
                    )
                    
                except Exception as e:
                    self.bot.delete_message(message.chat.id, thinking_msg.message_id)
                    self.bot.reply_to(
                        message,
                        f"❌ Ошибка при подключении к DeepSeek AI\n\n"
                        f"Попробуйте еще раз позже."
                    )
                
                # Сбрасываем сессию
                self.user_sessions[user_id] = {"step": "main"}
    
    def _send_examples(self, message):
        """Отправка примеров работы"""
        examples = (
            "📋 *Примеры использования:*\n\n"
            "*Пример 1:*\n"
            "Профессия: программист\n"
            "Бюджет: 3,000 - 5,000 ₽\n"
            "Интересы: видеоигры, технологии\n"
            "Возраст: 28\n\n"
            "*Пример 2:*\n"
            "Профессия: врач-педиатр\n"
            "Бюджет: от 10,000 ₽\n"
            "Интересы: путешествия, литература\n"
            "Возраст: 35\n\n"
            "*Пример 3:*\n"
            "Профессия: учитель математики\n"
            "Бюджет: до 1,000 ₽\n"
            "Интересы: настольные игры, спорт\n"
            "Возраст: 42\n\n"
            "Используйте команду /ai для начала подбора!"
        )
        
        self.bot.send_message(message.chat.id, examples, parse_mode="Markdown")
    
    def _send_help(self, message):
        """Отправка помощи"""
        help_text = (
            "📚 *Помощь по боту:*\n\n"
            "*Команды:*\n"
            "/start - Начать работу\n"
            "/ai - AI-подбор от DeepSeek\n"
            "/help - Эта справка\n\n"
            "*Как работает AI-подбор:*\n"
            "1. Введите профессию\n"
            "2. Выберите бюджет\n"
            "3. Укажите интересы (опционально)\n"
            "4. Получите персонализированные рекомендации!\n\n"
            "*Бюджетные категории:*\n"
            "💰 до 1,000 ₽\n"
            "💵 1,000 - 3,000 ₽\n"
            "💶 3,000 - 5,000 ₽\n"
            "💷 5,000 - 10,000 ₽\n"
            "💎 от 10,000 ₽\n\n"
            "*Примечание:* Бот использует искусственный интеллект DeepSeek для генерации идей."
        )
        
        self.bot.send_message(message.chat.id, help_text, parse_mode="Markdown")
    
    def run(self):
        """Запуск бота"""
        print("=" * 50)
        print("🎁 GiftBot with DeepSeek AI")
        print("🔗 Connected to DeepSeek API")
        print("💰 Бюджетные категории: 5 уровней")
        print("🤖 Telegram bot is running...")
        print("=" * 50)
        
        self.bot.polling(none_stop=True)


# Конфигурация
def main():
    # ⚠️ ВНИМАНИЕ! Никогда не публикуйте свои токены в открытом коде!
    # Лучше использовать переменные окружения или конфигурационные файлы
    
    # Токен вашего Telegram бота (получите у @BotFather)
    TELEGRAM_TOKEN = "" 
    
    # API ключ DeepSeek (берем из безопасного места)
    DEEPSEEK_API_KEY = "" 
    
    # Создаем и запускаем бота
    try:
        bot = DeepSeekGiftBot(TELEGRAM_TOKEN, DEEPSEEK_API_KEY)
        bot.run()
    except Exception as e:
        print(f"❌ Ошибка запуска бота: {e}")
        print("Проверьте токены и подключение к интернету")


if __name__ == "__main__":
    main()