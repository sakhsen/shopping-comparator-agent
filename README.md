# shopping-comparator-agent
A LangChain ReAct agent that searches Amazon, Flipkart, and Meesho in real time and tells you the best place to buy any product in India.

## Developer Setup
Create a `.env` file in the project root and add the following keys:

```dotenv
TAVILY_API_KEY=your-tavily-api-key-here
ANTHROPIC_API_KEY=your-anthropic-api-key-here

LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_API_KEY=your-langsmith-api-key-here
LANGSMITH_PROJECT=your-langsmith-project-name-here
```

## Note

📢 Disclaimer: This is a learning-purpose project shared as a public repository. It is intended purely for educational reference. Please do not raise issues, submit PRs, or disturb the repo — just read, learn, and build your own! 🙏
