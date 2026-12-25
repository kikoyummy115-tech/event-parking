const chatBox = document.getElementById("ai-chat-box");
const chatMessages = document.getElementById("chat-messages");
const chatInput = document.getElementById("chat-input");

function toggleChat() {
  chatBox.classList.toggle("hidden");

  if (!chatBox.classList.contains("hidden")) {
    chatInput.focus();
  }
}

async function sendMessage(event) {
  event.preventDefault();

  const question = chatInput.value.trim();

  if (!question) return;

  appendMessage(question, "user");

  chatInput.value = "";
  chatInput.disabled = true;

  const loading = appendMessage("Searching expert knowledge...", "ai");

  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        question: question,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Request failed");
    }

    loading.remove();

    if (data.recommendations && data.recommendations.length > 0) {
      appendMessage(formatRecommendations(data.recommendations), "ai");
    } else {
      appendMessage(
        "I couldn't find matching knowledge in my database. Try asking another question.",
        "ai",
      );
    }
  } catch (error) {
    loading.remove();

    appendMessage(
      "Sorry, I couldn't connect to the expert system. Please try again.",
      "ai",
    );

    console.error(error);
  } finally {
    chatInput.disabled = false;
    chatInput.focus();
  }
}

// Format results from recommend_solution()
function formatRecommendations(recommendations) {
  if (typeof recommendations === "string") {
    return recommendations;
  }

  if (!Array.isArray(recommendations)) {
    return JSON.stringify(recommendations, null, 2);
  }

  return recommendations
    .map((item, index) => {
      if (typeof item === "string") {
        return `${index + 1}. ${item}`;
      }

      if (typeof item === "object" && item !== null) {
        const title = item.title || item.name || "Recommended solution";
        const content = item.content || item.description || item.solution || "";

        return `${index + 1}. ${title}\n${content}`;
      }

      return `${index + 1}. ${String(item)}`;
    })
    .join("\n\n");
}

function appendMessage(text, sender) {
  const wrapper = document.createElement("div");

  wrapper.className = sender === "user" ? "chat chat-end" : "chat chat-start";

  const bubble = document.createElement("div");

  bubble.className =
    sender === "user"
      ? "chat-bubble text-sm whitespace-pre-wrap"
      : "text-white chat-bubble chat-bubble-success text-sm whitespace-pre-wrap";

  // Prevent HTML injection
  bubble.textContent = text;

  wrapper.appendChild(bubble);
  chatMessages.appendChild(wrapper);

  chatMessages.scrollTop = chatMessages.scrollHeight;

  return wrapper;
}
