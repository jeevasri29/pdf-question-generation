from langchain_ollama import ChatOllama

llm = ChatOllama(model="gemma:2b")

response = llm.invoke("What is AI? Give 3 lines.")

print(response.content)