import { useEffect, useState } from "react";

import {
  createConversation,
  sendMessage,
  getMessages,
  getConversations,
} from "./api";

import ConversationSidebar from "./components/ConversationSidebar";

import "./App.css";

const STORAGE_KEY = "technical_support_conversation_id";

function App() {
  // ==============================
  // State Management
  // ==============================

  const [conversationId, setConversationId] = useState(null);

  const [conversations, setConversations] = useState([]);

  const [input, setInput] = useState("");

  const [messages, setMessages] = useState([]);

  const [loading, setLoading] = useState(true);

  const [sending, setSending] = useState(false);

  const [creatingConversation, setCreatingConversation] =
    useState(false);

  const [switchingConversation, setSwitchingConversation] =
    useState(false);

  const [error, setError] = useState("");

  // Derived state for asynchronous operation protection.
  const isBusy =
    loading ||
    sending ||
    creatingConversation ||
    switchingConversation;

  // ==============================
  // Initialize Conversation
  // ==============================

  useEffect(() => {
    async function initializeConversation() {
      try {
        // Load all existing conversations.
        const conversationList = await getConversations();

        // Display the newest conversations first.
        const sortedConversations = [
          ...conversationList,
        ].sort((a, b) => b.id - a.id);

        setConversations(sortedConversations);

        // Restore the previously selected conversation.
        const savedConversationId = Number(
          localStorage.getItem(STORAGE_KEY)
        );

        const savedConversation = sortedConversations.find(
          (conversation) =>
            conversation.id === savedConversationId
        );

        // Fall back to the latest conversation if the saved ID
        // is invalid or no longer exists.
        let activeConversation =
          savedConversation || sortedConversations[0];

        // Create a conversation if none exists.
        if (!activeConversation) {
          activeConversation = await createConversation(
            "Technical Support"
          );

          setConversations([activeConversation]);
        }

        // Load messages belonging to the active conversation.
        const previousMessages = await getMessages(
          activeConversation.id
        );

        localStorage.setItem(
          STORAGE_KEY,
          String(activeConversation.id)
        );

        setConversationId(activeConversation.id);

        setMessages(
          previousMessages.map((message) => ({
            role: message.role,
            content: message.content,
          }))
        );

      } catch (error) {
        console.error(error);

        setError("Failed to load conversations.");

      } finally {
        setLoading(false);
      }
    }

    initializeConversation();
  }, []);

  // ==============================
  // Create New Conversation
  // ==============================

  async function handleNewConversation() {
    if (isBusy) {
      return;
    }

    setCreatingConversation(true);
    setError("");

    try {
      const conversation = await createConversation(
        "Technical Support"
      );

      // Persist the newly created conversation ID.
      localStorage.setItem(
        STORAGE_KEY,
        String(conversation.id)
      );

      // Update the conversation history sidebar.
      setConversations((previous) => [
        conversation,
        ...previous,
      ]);

      // Activate the new conversation.
      setConversationId(conversation.id);

      // Reset the chat interface.
      setMessages([]);
      setInput("");

    } catch (error) {
      console.error(error);

      setError("Failed to create a new conversation.");

    } finally {
      setCreatingConversation(false);
    }
  }

  // ==============================
  // Switch Conversation
  // ==============================

  async function handleSwitchConversation(id) {
    if (isBusy || id === conversationId) {
      return;
    }

    setSwitchingConversation(true);
    setError("");

    try {
      // Load the selected conversation before changing
      // the currently active conversation.
      const previousMessages = await getMessages(id);

      localStorage.setItem(
        STORAGE_KEY,
        String(id)
      );

      setConversationId(id);

      setMessages(
        previousMessages.map((message) => ({
          role: message.role,
          content: message.content,
        }))
      );

      setInput("");

    } catch (error) {
      console.error(error);

      // Preserve the current conversation if switching fails.
      setError("Failed to switch conversation.");

    } finally {
      setSwitchingConversation(false);
    }
  }

  // ==============================
  // Send Message
  // ==============================

  async function handleSendMessage() {
    if (
      !input.trim() ||
      !conversationId ||
      isBusy
    ) {
      return;
    }

    const userContent = input.trim();

    setInput("");
    setSending(true);
    setError("");

    // Optimistically display the user's message.
    setMessages((previous) => [
      ...previous,
      {
        role: "user",
        content: userContent,
      },
    ]);

    try {
      const response = await sendMessage(
        conversationId,
        userContent
      );

      const assistantMessage = response.assistant_message;

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: assistantMessage.content,
        },
      ]);

    } catch (error) {
      console.error(error);

      setError("Failed to send message.");

    } finally {
      setSending(false);
    }
  }

  // ==============================
  // Keyboard Interaction
  // ==============================

  function handleKeyDown(event) {
    // Prevent accidental submission when using an IME,
    // such as a Chinese input method.
    if (event.nativeEvent.isComposing) {
      return;
    }

    if (
      event.key === "Enter" &&
      !event.shiftKey
    ) {
      event.preventDefault();

      handleSendMessage();
    }
  }

  // ==============================
  // Initial Loading Screen
  // ==============================

  if (loading) {
    return (
      <div className="app loading-screen">

        <div className="loading-content">

          <h1>
            AI Technical Support Assistant
          </h1>

          <p>
            Loading conversations...
          </p>

        </div>

      </div>
    );
  }

  // ==============================
  // Main Application
  // ==============================

  return (
    <div className="app-layout">

      {/* Conversation History Sidebar */}

      <ConversationSidebar
        conversations={conversations}
        activeConversationId={conversationId}
        onNewConversation={handleNewConversation}
        onSelectConversation={handleSwitchConversation}
        isBusy={isBusy}
        creatingConversation={creatingConversation}
      />

      {/* Main Chat Interface */}

      <div className="app">

        {/* Chat Header */}

        <header className="chat-header">

          <div>

            <h1>
              AI Technical Support Assistant
            </h1>

            <p>
              Intelligent Technical Support
            </p>

          </div>

          <div className="conversation-info">
            {conversationId
              ? `Conversation #${conversationId}`
              : "No active conversation"}
          </div>

        </header>

        {/* Chat Container */}

        <main className="chat-container">

          {/* Message List */}

          <div className="messages">

            {/* Conversation Switching Indicator */}

            {switchingConversation && (
              <div className="conversation-loading">
                Loading conversation...
              </div>
            )}

            {/* New Conversation Indicator */}

            {creatingConversation && (
              <div className="conversation-loading">
                Creating new conversation...
              </div>
            )}

            {/* Welcome Message */}

            {messages.length === 0 &&
              !switchingConversation &&
              !creatingConversation && (
                <div className="welcome-message">

                  <h2>
                    How can I help you?
                  </h2>

                  <p>
                    Describe your technical issue and
                    I will search the knowledge base
                    for a solution.
                  </p>

                </div>
              )}

            {/* Conversation Messages */}

            {messages.map((message, index) => (
              <div
                key={index}
                className={`message-row ${
                  message.role === "user"
                    ? "user-row"
                    : "assistant-row"
                }`}
              >

                <div
                  className={`message-bubble ${
                    message.role === "user"
                      ? "user-bubble"
                      : "assistant-bubble"
                  }`}
                >

                  <div className="message-role">
                    {message.role === "user"
                      ? "You"
                      : "AI Assistant"}
                  </div>

                  <div className="message-content">
                    {message.content}
                  </div>

                </div>

              </div>
            ))}

            {/* AI Typing Indicator */}

            {sending && (
              <div className="message-row assistant-row">

                <div className="message-bubble assistant-bubble">

                  <div className="message-role">
                    AI Assistant
                  </div>

                  <div className="typing-indicator">
                    <span className="dot"></span>
                    <span className="dot"></span>
                    <span className="dot"></span>
                  </div>

                </div>

              </div>
            )}

          </div>

          {/* Error Message */}

          {error && (
            <div className="error-message" role="alert">
              {error}
            </div>
          )}

          {/* Message Input Area */}

          <div className="input-area">

            <textarea
              value={input}
              onChange={(event) =>
                setInput(event.target.value)
              }
              onKeyDown={handleKeyDown}
              placeholder="Describe your technical issue..."
              disabled={
                isBusy ||
                !conversationId
              }
              rows={2}
            />

            <button
              type="button"
              onClick={handleSendMessage}
              disabled={
                isBusy ||
                !conversationId ||
                !input.trim()
              }
            >
              {sending
                ? "Sending..."
                : "Send"}
            </button>

          </div>

          {/* Keyboard Instructions */}

          <div className="input-hint">
            Press Enter to send · Shift + Enter
            for a new line
          </div>

        </main>

      </div>

    </div>
  );
}

export default App;