# chatbot.py
# Author: Elijah Willie

HANDOFF_WORDS = ["injury", "pain", "medical", "hurt"]
MAX_TOOL_ROUNDS = 3
WITHHELD = "(This message was passed to a human agent and not saved.)"


class SupportChatbot:
    """A support chatbot. The model decides. The toolbox checks every tool request."""

    def __init__(self, name, instructions, tools, model):
        """Set up one chatbot with its own name, instructions, tools, model, and history."""
        self.name = name
        self.instructions = instructions
        self.tools = tools
        self.model = model
        self.history = []

    def respond(self, user_message):
        """Record the user's message, choose a reply, record it, and return it.

        A message that needs a human may hold health information, so it is
        never recorded: a placeholder is saved in its place, and the model
        never sees the real text, now or on a later turn.
        """
        if self.needs_human(user_message.lower()):
            self.history.append({"role": "user", "content": WITHHELD})
            reply = "I can't help with that here. I'm passing you to a human agent."
        else:
            self.history.append({"role": "user", "content": user_message})
            reply = self.model_reply()
        self.history.append({"role": "assistant", "content": reply})
        return reply

    def needs_human(self, text):
        """Return True if the message is about injury, pain or medical matters."""
        for word in HANDOFF_WORDS:
            if word in text:
                return True
        return False

    def model_reply(self):
        """Ask the model. Run each tool it asks for, then ask again, up to a limit."""
        rounds = 0
        while rounds < MAX_TOOL_ROUNDS:
            tool_list = self.tools.tool_list()
            decision = self.model.decide(self.instructions, self.history, tool_list)
            if decision is None:
                return "Sorry, I can't answer that right now. Please try again in a moment."
            if "text" in decision:
                return decision["text"]
            name = decision["tool"]
            arguments = decision["arguments"]
            result = self.tools.run(name, arguments, self.history)
            self.history.append(
                {
                    "role": "tool",
                    "tool_name": name,
                    "arguments": arguments,
                    "content": result,
                }
            )
            rounds += 1
        return "Sorry, I couldn't finish that. I'm passing you to a human agent."

    def count_user_messages(self):
        """Return how many messages the user has sent so far."""
        count = 0
        for message in self.history:
            if message["role"] == "user":
                count += 1
        return count
