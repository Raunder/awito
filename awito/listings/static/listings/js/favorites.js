(() => {
    'use strict';

    const STORAGE_KEY = 'awito-favorites';

    function read() {
        try {
            const value = JSON.parse(window.localStorage.getItem(STORAGE_KEY) || '[]');
            if (!Array.isArray(value)) {
                return [];
            }
            return [...new Set(value.map(Number).filter(Number.isInteger))];
        } catch (error) {
            return [];
        }
    }

    function write(ids) {
        try {
            window.localStorage.setItem(STORAGE_KEY, JSON.stringify(ids));
        } catch (error) {
            // localStorage может быть недоступен — избранное просто не сохранится.
        }
    }

    function sync() {
        const ids = read();

        document.querySelectorAll('[data-favorite-id]').forEach((button) => {
            const active = ids.includes(Number(button.dataset.favoriteId));
            button.setAttribute('aria-pressed', String(active));
            button.textContent = active ? 'В избранном' : 'В избранное';
            button.classList.toggle('btn-primary', active);
            button.classList.toggle('btn-outline-primary', !active);
        });

        const counter = document.getElementById('favorites-count');
        if (counter) {
            counter.textContent = String(ids.length);
            counter.classList.toggle('d-none', ids.length === 0);
        }
    }

    document.addEventListener('click', (event) => {
        if (!(event.target instanceof Element)) {
            return;
        }
        const button = event.target.closest('[data-favorite-id]');
        if (!button) {
            return;
        }

        event.preventDefault();
        const id = Number(button.dataset.favoriteId);
        if (!Number.isInteger(id)) {
            return;
        }

        const ids = read();
        const nextIds = ids.includes(id)
            ? ids.filter((item) => item !== id)
            : [...ids, id];

        write(nextIds);
        sync();
        document.dispatchEvent(new CustomEvent('favorites:changed'));
    });

    window.addEventListener('storage', (event) => {
        if (event.key === STORAGE_KEY) {
            sync();
        }
    });

    window.AwitoFavorites = { read, sync };
    sync();
})();
