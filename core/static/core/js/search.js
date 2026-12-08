const searchForm = document.querySelector("[data-suggestions-url]");

if (searchForm) {
    const field = searchForm.elements.q;
    const suggestions = searchForm.querySelector("#search-suggestions");
    const status = searchForm.querySelector("[data-search-status]");
    let timer;
    let pending;

    function clearSuggestions() {
        clearTimeout(timer);
        pending?.abort();
        suggestions.replaceChildren();
        suggestions.hidden = true;
        status.textContent = "";
    }

    function showSuggestions(results, message) {
        const items = results.map((result) => {
            const item = document.createElement("li");
            const link = document.createElement("a");
            link.href = result.url;
            link.textContent = result.title;
            item.append(link);
            return item;
        });

        if (!items.length) {
            const item = document.createElement("li");
            const notice = document.createElement("span");
            notice.textContent = message;
            item.append(notice);
            items.push(item);
        }

        suggestions.replaceChildren(...items);
        suggestions.hidden = false;
        status.textContent = results.length ? `Подсказок: ${results.length}` : message;
    }

    field.addEventListener("input", () => {
        clearSuggestions();
        const text = field.value.trim();
        if (text.length < 2) return;

        timer = setTimeout(async () => {
            const controller = new AbortController();
            pending = controller;
            const url = new URL(searchForm.dataset.suggestionsUrl, window.location.origin);
            url.searchParams.set("q", text);

            try {
                const response = await fetch(url, { signal: controller.signal });
                if (!response.ok) throw new Error("Поиск недоступен");
                const { results } = await response.json();
                if (!controller.signal.aborted) showSuggestions(results, "Вопросы не найдены");
            } catch (error) {
                if (!controller.signal.aborted) showSuggestions([], "Не удалось получить подсказки");
            }
        }, 300);
    });

    searchForm.addEventListener("keydown", (event) => {
        if (event.key === "Escape" && !suggestions.hidden) {
            event.preventDefault();
            clearSuggestions();
            field.focus();
        }
        if (event.key === "ArrowDown" && event.target === field && !suggestions.hidden) {
            const first = suggestions.querySelector("a");
            if (first) {
                event.preventDefault();
                first.focus();
            }
        }
    });

    searchForm.addEventListener("submit", clearSuggestions);
    searchForm.addEventListener("focusout", (event) => {
        if (!searchForm.contains(event.relatedTarget)) clearSuggestions();
    });
}
