const API_BASE_URL = "http://localhost:8000";

export async function createConversation(title) {
  const response = await fetch(
    `${API_BASE_URL}/conversations/`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        title,
      }),
    }
  );

  if (!response.ok) {
    throw new Error(
      `Failed to create conversation: ${response.status}`
    );
  }

  return response.json();
}

export async function sendMessage(
  conversationId,
  content
) {
  const response = await fetch(
    `${API_BASE_URL}/conversations/${conversationId}/messages/`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        role: "user",
        content,
      }),
    }
  );

  if (!response.ok) {
    throw new Error(
      `Failed to send message: ${response.status}`
    );
  }

  return response.json();
}

export async function getMessages(
  conversationId
) {
  const response = await fetch(
    `${API_BASE_URL}/conversations/${conversationId}/messages/`
  );

  if (!response.ok) {
    throw new Error(
      `Failed to get messages: ${response.status}`
    );
  }

  return response.json();
}

export async function getConversations() {
  const response = await fetch(
    `${API_BASE_URL}/conversations/`
  );

  if (!response.ok) {
    throw new Error(
      `Failed to get conversations: ${response.status}`
    );
  }

  return response.json();
}