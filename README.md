# User Service: Custom RBAC & JWT System

Система управления пользователями с самописной реализацией **RBAC** (Role-Based Access Control) и **JWT-аутентификации** на базе Django 6.0 и Python 3.13+.

## 🚀 Быстрый запуск

1. **Создайте файл `.env`** (на основе примера).
2. **Запустите проект:**
   ```bash
   docker-compose up -d --build
   ```

Проект будет доступен по адресу: `http://localhost:8000`

---

## 🏗 Структура базы данных (RBAC)

В отличие от стандартных групп Django, здесь реализована гибкая структура прав на уровне ресурсов.

```mermaid
erDiagram
    USER ||--o{ ROLE : belongs_to
    ROLE ||--o{ PERMISSION : has
    PERMISSION }|--|| RESOURCE : applies_to
    PERMISSION }|--|| ACTION : defines
    
    USER {
        string email
        string password
        boolean is_superuser
    }
    ROLE {
        string name
    }
    RESOURCE {
        string name
    }
    ACTION {
        string name
    }
    PERMISSION {
        int role_id
        int resource_id
        int action_id
    }
```

- **Resource**: Объект системы (например, `Report`, `User`, `Billing`).
- **Action**: Действие над объектом (`READ`, `WRITE`, `DELETE`).
- **Permission**: Связующее звено, определяющее, какое действие над каким ресурсом разрешено конкретной роли.

---

## 🔐 Ядро системы безопасности

Основная ценность проекта — кастомные механизмы обработки доступа, написанные без использования сторонних библиотек вроде `djangorestframework-simplejwt`.

### 1. CustomJWTAuthentication
Находится в `apps/security/authentication.py`.
- **Механика**: Класс наследуется от `BaseAuthentication`. Он извлекает токен из заголовка `Authorization: Bearer <token>`, валидирует подпись с использованием `settings.SECRET_KEY` и алгоритма `HS256`.
- **Зачем это нужно**: Это дает полный контроль над `payload` токена и исключает зависимость от сторонних плагинов. При валидации токена система автоматически загружает пользователя в `request.user`.

### 2. IsAuthorizedForResource (Permission Class)
Находится в `apps/security/permissions.py`.
- **Механика**: Вместо проверки простых флагов (`is_staff`), этот класс динамически проверяет права текущего пользователя на основе атрибутов View:
  - `required_resource`: Имя ресурса.
  - `required_action`: Тип действия.
- **Логика**: Класс делает запрос в БД (или кэш) через связи `User -> Roles -> Permissions`, проверяя, разрешено ли данному пользователю выполнять запрашиваемое действие над конкретным ресурсом.

---

## 🛠 Примеры запросов для проверки (API Guide)

Все запросы ниже можно импортировать в Postman/Insomnia или запустить прямо в терминале через `curl`.

### 1. Взаимодействие с пользователем

#### **Регистрация (Sign Up)**
Создает нового пользователя. По умолчанию у него не будет ролей (доступ только к публичным эндпоинтам).
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
     -H "Content-Type: application/json" \
     -d '{
        "email": "newuser@example.com", 
        "password": "password123", 
        "password_repeat": "password123",
        "first_name": "Иван", 
        "last_name": "Иванов",
        "patronymic": "Иванович"
     }'
```

#### **Вход в систему (Login)**
Возвращает JWT-токен. Сохраните его для последующих запросов.
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
     -H "Content-Type: application/json" \
     -d '{"email": "newuser@example.com", "password": "password123"}'
```
*Ответ: `{"access": "eyJhbG..."}`*

#### **Выход из системы (Logout)**
```bash
curl -X POST http://localhost:8000/api/auth/logout/ \
     -H "Authorization: Bearer <ВАШ_ТОКЕН>"

#### **Мягкое удаление (Soft Delete)**
Пользователь инициирует удаление своего аккаунта. Аккаунт остается в базе (`is_active=False`), но вход блокируется.
```bash
curl -X DELETE http://localhost:8000/api/auth/profile/delete/ \
     -H "Authorization: Bearer <ВАШ_ТОКЕН>"
```

---

### 2. Система разграничения прав (RBAC)

Для проверки используйте токен пользователя `manager@test.com` (создается во время инициализации):
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
     -H "Content-Type: application/json" \
     -d '{"email": "manager@test.com", "password": "password123"}'
```

#### **Доступ разрешен (200 OK)**
У менеджера есть право `READ` на ресурс `Report`.
```bash
curl -X GET http://localhost:8000/api/business/report/ \
     -H "Authorization: Bearer <ВАШ_ТОКЕН>"
```

#### **Доступ запрещен (403 Forbidden)**
У менеджера **нет** права `WRITE` на ресурс `User` (это право есть только у админа).
```bash
curl -X POST http://localhost:8000/api/business/users/create/ \
     -H "Authorization: Bearer <ВАШ_ТОКЕН>" \
     -d '{"username": "somebody"}'
```

#### **Ошибка аутентификации (401 Unauthorized)**
Попытка доступа без токена или с невалидным токеном.
```bash
curl -X GET http://localhost:8000/api/business/report/
```

---

### 3. Управление правами (Для Администратора)

Эти эндпоинты позволяют динамически менять правила доступа (пункт 2 задания). Доступны только пользователям с ролью `Admin`.
#### **Создание администратора через системный запрос**
Пока работает контейнер:
```bash
docker-compose exec web python manage.py createsuperuser
```

#### **Получение всех правил доступа**
```bash
curl -X GET http://localhost:8000/api/auth/admin/permissions/ \
     -H "Authorization: Bearer <ТОКЕН_АДМИНА>"
```

#### **Создание нового правила**
Например, разрешить определенной роли удалять отчеты.
1. Создаем Action:

```bash
curl -X POST http://localhost:8000/api/auth/admin/actions/ \
     -H "Authorization: Bearer <ТОКЕН>" \
     -H "Content-Type: application/json" \
     -d '{"name": "DELETE"}'
```

2. Создаем Resource:

```bash
curl -X POST http://localhost:8000/api/auth/admin/resources/ \
     -H "Authorization: Bearer <ТОКЕН>" \
     -H "Content-Type: application/json" \
     -d '{"name": "REPORTS"}'
```
3. Создаем Role:

```bash
curl -X POST http://localhost:8000/api/auth/admin/roles/ \
     -H "Authorization: Bearer <ТОКЕН>" \
     -H "Content-Type: application/json" \
     -d '{"name": "MANAGER"}'
```
4. И только теперь создаем Permission, используя реальные ID из ответов выше:

```bash
# Допустим, MANAGER=3, REPORTS=3, DELETE=3
curl -X POST http://localhost:8000/api/auth/admin/permissions/ \
     -H "Authorization: Bearer <ТОКЕН>" \
     -H "Content-Type: application/json" \
     -d '{"role": 3, "resource": 3, "action": 3}'
```
---

* Удалить все данные в случае ошибки:
```bash
docker-compose exec web python manage.py flush --no-input
```

### 4. Вымышленные бизнес-объекты (Mock-Views)

Система проверяет права на "виртуальные" ресурсы, описанные в коде.
* **Ресурсы в базе:** `Report` (id:1), `User` (id:2), `Billing` (id:3).
* **Действия:** `READ` (id:1), `WRITE` (id:2), `DELETE` (id:3).

Вы можете изменить привязку ролей к этим ресурсам через API администратора, и доступ к Mock-View изменится мгновенно без перезагрузки сервера.
```

## Тестирование
Для запуска автоматизированных тестов (включая проверку RBAC и JWT):
```bash
docker-compose exec web python manage.py test security.tests
```
