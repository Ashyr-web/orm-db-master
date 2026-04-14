# 📚 Примеры использования и рекомендации

## 1. Базовые CRUD операции

### Создание пользователя
```python
from db import get_session, User

session = get_session()
try:
    # Проверяем, не существует ли уже
    existing = session.query(User).filter_by(username="alice").first()
    if not existing:
        user = User(username="alice", age=25)
        session.add(user)
        session.commit()
        print(f"✅ Created: {user}")
finally:
    session.close()
```

### Получение всех пользователей
```python
session = get_session()
try:
    users = session.query(User).all()
    for user in users:
        print(f"  • {user}")
finally:
    session.close()
```

### Фильтрация
```python
session = get_session()
try:
    # По названию
    user = session.query(User).filter_by(username="alice").first()
    
    # По возрасту
    adults = session.query(User).filter(User.age >= 18).all()
    
    # Сложные условия
    result = session.query(User).filter(
        (User.age > 20) & (User.username.like('%_ali%'))
    ).all()
finally:
    session.close()
```

### Обновление
```python
session = get_session()
try:
    user = session.query(User).filter_by(username="alice").first()
    if user:
        user.age = 26
        session.commit()
        print(f"✅ Updated: {user}")
finally:
    session.close()
```

### Удаление
```python
session = get_session()
try:
    user = session.query(User).filter_by(username="alice").first()
    if user:
        session.delete(user)
        session.commit()
        print(f"✅ Deleted user")
finally:
    session.close()
```

---

## 2. Расширенные примеры

### Сортировка и限制
```python
session = get_session()
try:
    # Топ 5 самых молодых
    youngest = session.query(User).order_by(User.age.asc()).limit(5).all()
    
    # Топ 5 самых старых
    oldest = session.query(User).order_by(User.age.desc()).limit(5).all()
finally:
    session.close()
```

### Агрегация
```python
from sqlalchemy import func

session = get_session()
try:
    # Средний возраст
    avg_age = session.query(func.avg(User.age)).scalar()
    
    # Количество пользователей
    count = session.query(func.count(User.id)).scalar()
    
    # Максимальный возраст
    max_age = session.query(func.max(User.age)).scalar()
finally:
    session.close()
```

### Bulk операции
```python
from sqlalchemy import update, delete

session = get_session()
try:
    # Обновить всех в masse
    session.query(User).filter(User.age > 30).update({User.age: User.age + 1})
    session.commit()
    
    # Удалить всех молодых
    session.query(User).filter(User.age < 18).delete()
    session.commit()
finally:
    session.close()
```

---

## 3. Обработка ошибок

### Try-except паттерн
```python
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

session = get_session()
try:
    user = User(username="alice", age=25)
    session.add(user)
    session.commit()
    
except IntegrityError as e:
    session.rollback()
    print(f"❌ Уже существует: {e}")
    
except SQLAlchemyError as e:
    session.rollback()
    print(f"❌ Ошибка БД: {e}")
    
except Exception as e:
    session.rollback()
    print(f"❌ Неожиданная ошибка: {e}")
    
finally:
    session.close()
```

---

## 4. Context Manager (рекомендуется)

```python
from contextlib import contextmanager

@contextmanager
def get_session_context():
    """Контекст менеджер для безопасной работы с сессией"""
    session = get_session()
    try:
        yield session
        session.commit()
    except Exception as e:
        session.rollback()
        print(f"❌ Error: {e}")
    finally:
        session.close()

# Использование:
with get_session_context() as session:
    user = User(username="bob", age=30)
    session.add(user)
    # Автоматически commit/rollback и close()
```

---

## 5. Async работа

```python
import asyncio
from db import get_session, User

async def async_create_users():
    """Асинхронное создание пользователей"""
    users_data = [
        ("user1", 20),
        ("user2", 25),
        ("user3", 30),
    ]
    
    for username, age in users_data:
        session = get_session()
        try:
            user = User(username=username, age=age)
            session.add(user)
            session.commit()
            print(f"✅ Created: {user}")
        except Exception as e:
            session.rollback()
            print(f"❌ Error: {e}")
        finally:
            session.close()
        
        await asyncio.sleep(0.1)  # Имитируем async операцию

# Запуск:
asyncio.run(async_create_users())
```

---

## 6. Миграции с Alembic

### Создать новую миграцию
```bash
# Auto-generate миграцию (рекомендуется)
alembic revision --autogenerate -m "Добавить поле email в User"

# Или ручная миграция
alembic revision -m "Описание изменения"
```

### Применить миграции
```bash
# Применить все pending миграции
alembic upgrade head

# Откатить на одну версию назад
alembic downgrade -1

# Откатить на конкретную версию
alembic downgrade 9d3f794fbdb1
```

### Посмотреть историю
```bash
# Текущая версия БД
alembic current

# История всех миграций
alembic history
```

---

## 7. Добавление нового поля в модель

### 1. Обновить модель в db.py
```python
from sqlalchemy import Column, String, DateTime
from datetime import datetime

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    age = Column(Integer)
    email = Column(String, unique=True)  # ← Новое поле
    created_at = Column(DateTime, default=datetime.utcnow)  # ← Новое поле
```

### 2. Создать миграцию
```bash
alembic revision --autogenerate -m "Добавить email и created_at в User"
```

### 3. Проверить сгенерированный файл миграции
```python
# alembic/versions/xxx_add_email_and_created_at.py
def upgrade() -> None:
    op.add_column('users', sa.Column('email', sa.String(), nullable=True))
    op.add_column('users', sa.Column('created_at', sa.DateTime(), nullable=True))
    op.create_unique_constraint(None, 'users', ['email'])

def downgrade() -> None:
    op.drop_constraint(None, 'users', type_='unique')
    op.drop_column('users', 'created_at')
    op.drop_column('users', 'email')
```

### 4. Применить миграцию
```bash
alembic upgrade head
```

---

## 8. Типичные ошибки и исправления

### ❌ Ошибка: "UNIQUE constraint failed"
```python
# Неправильно:
existing = session.query(User).filter_by(username="alice")
# Это возвращает Query объект, не проверяет!

# Правильно:
existing = session.query(User).filter_by(username="alice").first()
# .first() вернёт None или объект
```

### ❌ Ошибка: "DetachedInstanceError"
```python
# Неправильно:
session.close()
print(user.username)  # ❌ Сессия закрыта!

# Правильно:
username = user.username
session.close()
print(username)  # ✅ Уже загружено
```

### ❌ Ошибка: "No such table: users"
```python
# Неправильно:
# Забыли вызвать init_db()

# Правильно:
from db import init_db
init_db()  # ✅ Создать таблицы
```

---

## 9. Тестирование

### Простой тест
```python
import pytest
from db import get_session, User, init_db

def setup_test_db():
    init_db()
    
def test_create_user():
    setup_test_db()
    
    session = get_session()
    try:
        user = User(username="test_user", age=25)
        session.add(user)
        session.commit()
        
        fetched = session.query(User).filter_by(username="test_user").first()
        assert fetched is not None
        assert fetched.age == 25
    finally:
        session.close()

def test_duplicate_username():
    setup_test_db()
    
    session = get_session()
    try:
        user1 = User(username="duplicate", age=25)
        session.add(user1)
        session.commit()
        
        user2 = User(username="duplicate", age=30)
        session.add(user2)
        
        with pytest.raises(IntegrityError):
            session.commit()
    finally:
        session.close()
```

---

## 10. Производственные рекомендации

### 1. Используйте PostgreSQL
```python
# Вместо SQLite:
DATABASE_URL = "postgresql://user:password@localhost/orm_db"
```

### 2. Добавьте логирование
```python
import logging

logger = logging.getLogger(__name__)

def create_user(username, age):
    session = get_session()
    try:
        user = User(username=username, age=age)
        session.add(user)
        session.commit()
        logger.info(f"User created: {username}")
        return user
    except Exception as e:
        session.rollback()
        logger.error(f"Failed to create user: {e}")
        raise
    finally:
        session.close()
```

### 3. Используйте connection pooling
```python
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40,
)
```

### 4. Добавьте индексы
```python
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    age = Column(Integer, index=True)  # Индекс для быстрого поиска
```

---

## Заключение

Теперь у вас есть:
✅ Рабочий SQLAlchemy проект  
✅ Примеры всех CRUD операций  
✅ Обработка ошибок  
✅ Async поддержка  
✅ Миграции с Alembic  
✅ Рекомендации для production  

**Проект готов к использованию и расширению!** 🚀
