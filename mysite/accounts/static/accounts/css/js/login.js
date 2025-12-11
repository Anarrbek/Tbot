// Получаем элементы
const eyes = document.querySelectorAll('.eye');
const pupils = document.querySelectorAll('.pupil');
const email = document.getElementById('email');
const password = document.getElementById('password');
const mouth = document.getElementById('mouth');
const loginBtn = document.getElementById('loginBtn');
const character = document.getElementById('character');
const msg = document.getElementById('msg');

// Функция: переместить зрачок в пределах глаза в направлении курсора
document.addEventListener('mousemove', (e) => {
    eyes.forEach((eye, idx) => {
        const pupil = pupils[idx];
        const rect = eye.getBoundingClientRect();
        const eyeCenterX = rect.left + rect.width / 2;
        const eyeCenterY = rect.top + rect.height / 2;

        // вектор от центра глаза к курсору
        const dx = e.clientX - eyeCenterX;
        const dy = e.clientY - eyeCenterY;

        // максимальное смещение зрачка (не выходить за границы)
        const max = 8; // px

        // нормализуем и ограничиваем
        const angle = Math.atan2(dy, dx);
        const dist = Math.min(Math.hypot(dx, dy), 20);

        const px = Math.cos(angle) * Math.min(dist, max);
        const py = Math.sin(angle) * Math.min(dist, max);

        pupil.style.transform = `translate(${px}px, ${py}px)`;
    });
});

// Удобная функция проверки email (простая)
function isValidEmail(value) {
    // простая регэксп валидация
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(value);
}

// Обновление эмоции рта в зависимости от полей
function updateEmotion() {
    if (email.value.length === 0 && password.value.length === 0) {
        mouth.className = 'mouth neutral';
        msg.textContent = '';
        return;
    }

    if (!isValidEmail(email.value)) {
        mouth.className = 'mouth sad';
        msg.textContent = 'Проверь email';
        return;
    }

    if (password.value.length < 6) {
        mouth.className = 'mouth sad';
        msg.textContent = 'Пароль слишком короткий (мин. 6)';
        return;
    }

    // всё ок
    mouth.className = 'mouth happy';
    msg.textContent = '';
}

// Привязываем события ввода
email.addEventListener('input', updateEmotion);
password.addEventListener('input', updateEmotion);

// Логика кнопки "Войти"
loginBtn.addEventListener('click', () => {
    // Простая проверка
    if (!isValidEmail(email.value)) {
        // ошибка — тряска, грусть
        mouth.className = 'mouth sad';
        character.classList.remove('shake');
        void character.offsetWidth; // перезапустить анимацию
        character.classList.add('shake');
        msg.textContent = 'Неверный email';
        return;
    }

    if (password.value.length < 6) {
        mouth.className = 'mouth sad';
        character.classList.remove('shake');
        void character.offsetWidth;
        character.classList.add('shake');
        msg.textContent = 'Пароль должен быть не меньше 6 символов';
        return;
    }

    // Если всё валидно — показываем успех (потом можно отправить форму)
    mouth.className = 'mouth happy';
    msg.style.color = '#b7f5c9';
    msg.textContent = 'Успешный вход (здесь можно делать submit)';
    // TODO: здесь можно отправить запрос на сервер через fetch или вызвать form.submit()
    // Например: document.getElementById('loginForm').submit();
});

