# User Service: Custom RBAC & JWT System

Система управления пользователями с самописной реализацией **RBAC** (Role-Based Access Control) и **JWT-аутентификации** на базе Django 6.0 и Python 3.13+.

## 🚀 Быстрый запуск

1. **Создайте файл `.env`** (на основе примера).
2. **Запустите проект:**
   ```bash
   docker-compose up -d --build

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

## 🛠 Примеры API (Mock-объекты)

Для проверки системы реализованы эндпоинты в `apps/business_mock/views.py`:

- **GET `/api/business/report/`**:
  - Требует роль с правом `READ` на ресурс `Report`.
  - Доступно для созданного через `setup_rbac` менеджера.
- **POST `/api/business/users/create/`**:
  - Требует роль с правом `WRITE` на ресурс `User`.
  - Вернет `403 Forbidden` для менеджера, так как у него нет прав на изменение пользователей.

## 🧪 Тестирование
Для запуска автоматизированных тестов (включая проверку RBAC и JWT):
```bash
docker-compose exec web python manage.py test security.tests
```
