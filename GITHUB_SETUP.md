# 🚀 GitHub Setup Instructions

Пошаговая инструкция для публикации проекта на GitHub.

## Шаг 1: Проверка Git

Проверьте, установлен ли git:

```bash
git --version
```

Если git не установлен:
- **macOS**: `brew install git` или скачайте с https://git-scm.com
- **Linux**: `sudo apt-get install git` или `sudo yum install git`
- **Windows**: скачайте с https://git-scm.com

## Шаг 2: Настройка Git (если ещё не настроен)

```bash
# Укажите ваше имя
git config --global user.name "Your Name"

# Укажите ваш email (тот же, что на GitHub)
git config --global user.email "your.email@example.com"

# Проверьте настройки
git config --list
```

## Шаг 3: Создание репозитория на GitHub

1. Откройте https://github.com
2. Войдите в свой аккаунт
3. Нажмите "+" в правом верхнем углу → "New repository"
4. Заполните:
   - **Repository name**: `webseal-log-analyzer` (или другое имя)
   - **Description**: `Production-grade parser and visualizer for IBM WebSEAL pdweb.debug logs`
   - **Public** или **Private** (на ваш выбор)
   - ❌ НЕ ставьте галочки на "Add README" и "Add .gitignore" (у нас уже есть)
5. Нажмите "Create repository"

## Шаг 4: Инициализация локального репозитория

Выполните команды в директории проекта:

```bash
# Инициализация git репозитория
git init

# Добавление всех файлов
git add .

# Первый коммит
git commit -m "Initial commit: WebSEAL Log Parser & Viewer"

# Переименование ветки в main (если нужно)
git branch -M main
```

## Шаг 5: Подключение к GitHub

Замените `YOUR_USERNAME` и `REPO_NAME` на ваши значения:

```bash
# Добавление remote репозитория
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Проверка
git remote -v
```

## Шаг 6: Отправка кода на GitHub

```bash
# Первая отправка
git push -u origin main
```

При первой отправке GitHub может запросить аутентификацию:

### Вариант A: Personal Access Token (рекомендуется)

1. Откройте https://github.com/settings/tokens
2. "Generate new token" → "Generate new token (classic)"
3. Выберите срок действия и права доступа (минимум `repo`)
4. Скопируйте токен (он больше не будет показан!)
5. При запросе пароля вставьте токен вместо пароля

### Вариант B: SSH ключ

```bash
# Генерация SSH ключа
ssh-keygen -t ed25519 -C "your.email@example.com"

# Копирование публичного ключа
cat ~/.ssh/id_ed25519.pub

# Добавьте ключ на GitHub:
# Settings → SSH and GPG keys → New SSH key
```

Затем измените remote URL:

```bash
git remote set-url origin git@github.com:YOUR_USERNAME/REPO_NAME.git
git push -u origin main
```

## Шаг 7: Проверка

Откройте ваш репозиторий на GitHub и убедитесь, что все файлы загружены:

- ✅ README.md
- ✅ USAGE_EXAMPLES.md
- ✅ LICENSE
- ✅ .gitignore
- ✅ webseal_parser.py
- ✅ webseal_viewer.html
- ❌ files/pdweb.debug.log (должен быть исключён)

## Дальнейшая работа

### Добавление изменений

```bash
# Посмотреть статус
git status

# Добавить изменённые файлы
git add filename.py
# или все файлы
git add .

# Создать коммит
git commit -m "Описание изменений"

# Отправить на GitHub
git push
```

### Создание веток

```bash
# Создать новую ветку
git checkout -b feature-name

# Переключиться на main
git checkout main

# Слить ветку
git merge feature-name
```

### Полезные команды

```bash
# История коммитов
git log --oneline

# Отменить изменения в файле
git checkout -- filename

# Посмотреть изменения
git diff

# Клонировать репозиторий
git clone https://github.com/YOUR_USERNAME/REPO_NAME.git
```

## Настройка GitHub Pages (опционально)

Если хотите разместить визуализатор онлайн:

1. В настройках репозитория → Pages
2. Source: Deploy from a branch
3. Branch: main, folder: / (root)
4. Save

Визуализатор будет доступен по адресу:
`https://YOUR_USERNAME.github.io/REPO_NAME/webseal_viewer.html`

## Добавление бейджей в README

Можете добавить в начало README.md:

```markdown
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![Status](https://img.shields.io/badge/status-production-green.svg)
```

## Troubleshooting

### Ошибка: "remote origin already exists"

```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
```

### Ошибка: "failed to push some refs"

```bash
# Сначала получите изменения с GitHub
git pull origin main --rebase
git push
```

### Ошибка аутентификации

- Убедитесь, что используете правильный токен или SSH ключ
- Проверьте права доступа токена
- Попробуйте SSH вместо HTTPS или наоборот

---

**Готово!** Ваш проект теперь на GitHub 🎉