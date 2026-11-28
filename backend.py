from langgraph.graph import END, START, StateGraph
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, BaseMessage
from langgraph.graph.message import add_messages
from typing import TypedDict, Annotated
from langgraph.checkpoint.memory import InMemorySaver


model = ChatOllama(model='qwen3:1.7b', temperature=1)

class State(TypedDict):
    message: Annotated[list[BaseMessage], add_messages]

def chat_node(state: State):
    msg = state['message']
    response = model.invoke(msg)
    return {'message':[response]}


graph = StateGraph(State)

graph.add_node('chat_node', chat_node)
graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

checkpointer = InMemorySaver()
chatbot = graph.compile(checkpointer=checkpointer)


