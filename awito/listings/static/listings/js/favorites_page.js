(() => {
    'use strict';

    const list = document.getElementById('favorites-list');
    const empty = document.getElementById('favorites-empty');
    const status = document.getElementById('favorites-status');
    const template = document.getElementById('favorite-card-template');

    if (!list || !empty || !status || !template) {
        return;
    }

    const endpoint = list.dataset.url;
    let requestId = 0;

    function render(items) {
        list.replaceChildren();

        items.forEach((item) => {
            const node = template.content.firstElementChild.cloneNode(true);
            const link = node.querySelector('[data-field="link"]');
            link.href = item.url;
            link.textContent = item.title;

            node.querySelector('[data-field="date"]').textContent = item.date;
            node.querySelector('[data-field="price"]').textContent = item.price;
            node.querySelector('[data-favorite-id]').dataset.favoriteId = String(item.id);

            list.appendChild(node);
        });

        if (window.AwitoFavorites) {
            window.AwitoFavorites.sync();
        }

        const hasItems = items.length > 0;
        list.classList.toggle('d-none', !hasItems);
        empty.classList.toggle('d-none', hasItems);
    }

    async function load() {
        const ids = window.AwitoFavorites ? window.AwitoFavorites.read() : [];

        if (!ids.length) {
            status.textContent = '';
            render([]);
            return;
        }

        const currentRequest = ++requestId;
        status.textContent = 'Загрузка…';

        try {
            const response = await fetch(`${endpoint}?ids=${encodeURIComponent(ids.join(','))}`);
            if (!response.ok) {
                throw new Error('Не удалось загрузить избранное');
            }

            const data = await response.json();
            if (currentRequest !== requestId) {
                return;
            }

            status.textContent = '';
            render(Array.isArray(data.items) ? data.items : []);
        } catch (error) {
            if (currentRequest !== requestId) {
                return;
            }
            status.textContent = 'Не удалось загрузить избранное.';
        }
    }

    document.addEventListener('favorites:changed', load);
    load();
})();
