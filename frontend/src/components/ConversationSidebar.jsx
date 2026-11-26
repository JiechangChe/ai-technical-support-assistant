function ConversationSidebar({
  conversations,
  activeConversationId,
  onNewConversation,
  onSelectConversation,
  isBusy,
  creatingConversation,
}) {
  return (
    <aside className="conversation-sidebar">

      <div className="sidebar-header">
        <h2>AI Support</h2>
        <p>Technical Support Assistant</p>
      </div>

      <button
        type="button"
        className="new-chat-button"
        onClick={onNewConversation}
        disabled={isBusy}
      >
        {creatingConversation
          ? "Creating..."
          : "+ New Chat"}
      </button>

      <div className="sidebar-section-title">
        Recent Conversations
      </div>

      <div className="conversation-list">

        {conversations.length === 0 && (
          <p className="empty-conversations">
            No conversations yet.
          </p>
        )}

        {conversations.map((conversation) => (
          <button
            type="button"
            key={conversation.id}
            className={`conversation-item ${
              conversation.id === activeConversationId
                ? "active"
                : ""
            }`}
            onClick={() =>
              onSelectConversation(conversation.id)
            }
            disabled={isBusy}
            aria-current={
              conversation.id === activeConversationId
                ? "true"
                : undefined
            }
          >
            <span className="conversation-title">
              {conversation.title || "Untitled Chat"}
            </span>

            <span className="conversation-id">
              Conversation #{conversation.id}
            </span>
          </button>
        ))}

      </div>
    </aside>
  );
}

export default ConversationSidebar;