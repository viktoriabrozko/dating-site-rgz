function showMessage(id, message) {
    document.getElementById(id).textContent = message;
}


function escapeHTML(text) {
    return String(text).replace(/[&<>"']/g, function (symbol) {
        return {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        }[symbol];
    });
}


let currentOffset = 0;


async function registerUser(event) {
    event.preventDefault();

    let login = document.getElementById('register-login').value;
    let password = document.getElementById('register-password').value;

    let response = await fetch('/api/register', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            login: login,
            password: password
        })
    });

    let data = await response.json();

    if (response.ok) {
        window.location.href = '/profile';
    } else {
        showMessage('register-message', data.error);
    }
}


async function loginUser(event) {
    event.preventDefault();

    let login = document.getElementById('login').value;
    let password = document.getElementById('password').value;

    let response = await fetch('/api/login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            login: login,
            password: password
        })
    });

    let data = await response.json();

    if (response.ok) {
        window.location.href = '/profile';
    } else {
        showMessage('login-message', data.error);
    }
}


async function logoutUser() {
    await fetch('/api/logout', {
        method: 'POST'
    });

    window.location.href = '/';
}


async function loadProfile() {
    let response = await fetch('/api/profile');
    let data = await response.json();

    if (!response.ok) {
        showMessage('profile-message', data.error);
        return;
    }

    if (data.profile) {
        document.getElementById('name').value = data.profile.name;
        document.getElementById('age').value = data.profile.age;
        document.getElementById('sex').value = data.profile.sex;
        document.getElementById('looking_for').value = data.profile.looking_for;
        document.getElementById('about').value = data.profile.about || '';

        if (data.profile.is_hidden) {
            document.getElementById('visibility-button').textContent = 'Показать анкету';
        } else {
            document.getElementById('visibility-button').textContent = 'Скрыть анкету';
        }
    }
}


async function saveProfile(event) {
    event.preventDefault();

    let form = document.getElementById('profile-form');
    let formData = new FormData(form);

    let response = await fetch('/api/profile', {
        method: 'PUT',
        body: formData
    });

    let data = await response.json();

    if (response.ok) {
        showMessage('profile-message', 'Анкета сохранена');
        loadProfile();
    } else {
        showMessage('profile-message', data.error);
    }
}


async function changeVisibility() {
    let response = await fetch('/api/profile', {
        method: 'GET'
    });

    let data = await response.json();

    if (!response.ok || !data.profile) {
        showMessage('profile-message', 'Сначала заполните анкету');
        return;
    }

    let newStatus = !data.profile.is_hidden;

    response = await fetch('/api/profile/visibility', {
        method: 'PATCH',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            is_hidden: newStatus
        })
    });

    data = await response.json();

    if (response.ok) {
        showMessage('profile-message', data.message);
        loadProfile();
    } else {
        showMessage('profile-message', data.error);
    }
}


async function deleteAccount() {
    let answer = confirm('Вы действительно хотите удалить аккаунт?');

    if (!answer) {
        return;
    }

    let response = await fetch('/api/account', {
        method: 'DELETE'
    });

    if (response.ok) {
        window.location.href = '/';
    }
}


async function loadProfiles(offset) {
    let name = document.getElementById('search-name').value;
    let ageFrom = document.getElementById('age-from').value;
    let ageTo = document.getElementById('age-to').value;

    let params = new URLSearchParams();

    params.append('name', name);
    params.append('age_from', ageFrom);
    params.append('age_to', ageTo);
    params.append('offset', offset);

    let response = await fetch('/api/profiles?' + params.toString());
    let data = await response.json();

    if (!response.ok) {
        showMessage('search-message', data.error);
        document.getElementById('profiles-list').innerHTML = '';
        document.getElementById('next-button').style.display = 'none';
        return;
    }

    showMessage('search-message', '');

    let list = document.getElementById('profiles-list');

    if (offset === 0) {
        list.innerHTML = '';
    }

    if (data.profiles.length === 0 && offset === 0) {
        showMessage('search-message', 'Анкеты не найдены');
    }

    for (let profile of data.profiles) {
        let photo = '';

        if (profile.photo) {
            photo = '<img src="/static/uploads/' + escapeHTML(profile.photo) + '" alt="Фотография">';
        }

        list.innerHTML += `
            <div class="profile-card">
                ${photo}
                <h3>${escapeHTML(profile.name)}, ${escapeHTML(profile.age)}</h3>
                <p>Пол: ${escapeHTML(profile.sex)}</p>
                <p>${escapeHTML(profile.about || 'Описание отсутствует')}</p>
            </div>
        `;
    }

    currentOffset = data.next_offset;

    if (data.has_next) {
        document.getElementById('next-button').style.display = 'inline-block';
    } else {
        document.getElementById('next-button').style.display = 'none';
    }
}


let registerForm = document.getElementById('register-form');

if (registerForm) {
    registerForm.addEventListener('submit', registerUser);
}


let loginForm = document.getElementById('login-form');

if (loginForm) {
    loginForm.addEventListener('submit', loginUser);
}


let logoutButton = document.getElementById('logout-button');

if (logoutButton) {
    logoutButton.addEventListener('click', logoutUser);
}


let profileForm = document.getElementById('profile-form');

if (profileForm) {
    profileForm.addEventListener('submit', saveProfile);
    loadProfile();
}


let visibilityButton = document.getElementById('visibility-button');

if (visibilityButton) {
    visibilityButton.addEventListener('click', changeVisibility);
}


let deleteAccountButton = document.getElementById('delete-account-button');

if (deleteAccountButton) {
    deleteAccountButton.addEventListener('click', deleteAccount);
}


let searchForm = document.getElementById('search-form');

if (searchForm) {
    searchForm.addEventListener('submit', function (event) {
        event.preventDefault();
        loadProfiles(0);
    });

    loadProfiles(0);
}


let nextButton = document.getElementById('next-button');

if (nextButton) {
    nextButton.addEventListener('click', function () {
        loadProfiles(currentOffset);
    });
}