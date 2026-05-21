const chatBtn = document.getElementById("chat-float-btn");
const chatBox = document.getElementById("chat-box");
const chatClose = document.getElementById("chat-close");
const chatInput = document.getElementById("chat-input");
const chatSend = document.getElementById("chat-send");
const chatMessages = document.getElementById("chat-messages");

// Open chat
chatBtn.onclick = () => {
    chatBox.style.display = "flex";
    chatInput.focus();
};

// Close chat
chatClose.onclick = () => {
    chatBox.style.display = "none";
};

// Send message
chatSend.onclick = sendMessage;
chatInput.addEventListener("keypress", e => {
    if (e.key === "Enter") sendMessage();
});

function sendMessage() {
    const msg = chatInput.value.trim();
    if (!msg) return;

    addMessage(msg, "user-msg");
    chatInput.value = "";

    fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: msg })
    })
    .then(res => res.json())
    .then(data => addMessage(data.reply, "bot-msg"))
    .catch(() => addMessage("Bot is unavailable now.", "bot-msg"));
}

function addMessage(text, cls) {
    const div = document.createElement("div");
    div.className = `chat-msg ${cls}`;
    div.innerText = text;
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}
