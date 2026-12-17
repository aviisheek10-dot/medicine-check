
const messages = document.getElementById("messages");
const input = document.getElementById("userInput");
const sendButton = document.getElementById("sendButton");
const inputArea = document.querySelector(".input-area");

const chatUrl = inputArea.dataset.chatUrl;

function addMessage(text, sender) {
    const div = document.createElement("div");

    div.className = "message " + sender;
    div.textContent = text;

    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;

    return div;
}

function getCookie(name) {
    const cookies = document.cookie.split(";");

    for (let cookie of cookies) {
        cookie = cookie.trim();

        if (cookie.startsWith(name + "=")) {
            return decodeURIComponent(
                cookie.substring(name.length + 1)
            );
        }
    }

    return "";
}

async function sendMessage() {
    const question = input.value.trim();

    if (!question || sendButton.disabled) return;

    addMessage(question, "user");

    input.value = "";
    sendButton.disabled = true;

    const loading = addMessage("Thinking...", "bot");

    try {
        const response = await fetch(chatUrl, {
            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCookie("csrftoken")
            },

            body: JSON.stringify({
                message: question
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Request failed.");
        }

        loading.textContent =
            data.answer || "Sorry, I could not generate an answer.";

    } catch (error) {
        loading.textContent =
            error.message || "Unable to connect. Please try again.";

    } finally {
        sendButton.disabled = false;
        input.focus();
    }
}

sendButton.addEventListener("click", sendMessage);

input.addEventListener("keydown", function(event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});
