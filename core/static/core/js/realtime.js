const answersSection = document.querySelector("#answers[data-ws-path]");

if (answersSection?.dataset.wsPath && window.Centrifuge) {
    const { wsPath, tokenUrl, questionId, answerUrl, page } = answersSection.dataset;
    const endpoint = new URL(wsPath, window.location.origin);
    endpoint.protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const list = answersSection.querySelector("[data-answer-list]");
    const count = answersSection.querySelector("[data-answer-count]");
    const notice = answersSection.querySelector("[data-new-answer]");
    const pagination = answersSection.querySelector("[data-answer-pagination]");
    const seen = new Set();

    const client = new window.Centrifuge(endpoint.toString(), {
        getToken: async () => {
            const response = await fetch(tokenUrl, { cache: "no-store" });
            if (!response.ok) throw new Error("Не удалось подключить обновление ответов");
            const { token } = await response.json();
            return token;
        },
    });
    const subscription = client.newSubscription(`answers:${questionId}`);
    let publications = Promise.resolve();

    async function addPublishedAnswer(id) {
        if (!/^\d+$/.test(id) || seen.has(id) || document.getElementById(`answer-${id}`)) return;

        const response = await fetch(answerUrl.replace(/0\/$/, `${id}/`), { cache: "no-store" });
        if (response.status === 404) return;
        if (!response.ok) throw new Error("Не удалось обновить ответы");
        const answer = await response.json();
        seen.add(id);
        count.textContent = Math.max(Number(count.textContent), answer.count);

        if (page !== "1") {
            notice.querySelector("[data-new-answer-link]").href = answer.url;
            notice.hidden = false;
            return;
        }

        list.querySelector("[data-no-answers]")?.remove();
        list.insertAdjacentHTML("beforeend", answer.html);
        pagination.innerHTML = answer.pagination;
    }

    subscription.on("publication", ({ data }) => {
        publications = publications
            .then(() => addPublishedAnswer(String(data.answer_id)))
            .catch((error) => console.error(error));
    });
    subscription.subscribe();
    client.connect();
}
