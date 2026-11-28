import streamlit as st
from backend import chatbot
from langchain_core.messages import HumanMessage
import uuid

def gen_thread():
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = gen_thread()
    st.session_state['thread_id']=thread_id
    st.session_state['msg_history']=[]
    st.session_state['thread_list'].append(thread_id)

def get_msg(thread_id):
    return chatbot.get_state(config={'configurable': {'thread_id':thread_id}}).values['message']

if 'msg_history' not in st.session_state:
    st.session_state['msg_history']=[]

if 'thread_list' not in st.session_state:
    st.session_state['thread_list']=[]

if 'thread_id' not in st.session_state:
    id = gen_thread()
    st.session_state['thread_id'] = id
    if id not in st.session_state['thread_list']:
        st.session_state['thread_list'].append(id)


st.sidebar.title("My Bot")

if st.sidebar.button('New Chat'):
    reset_chat()

st.sidebar.header('My Conversation')

for id in st.session_state['thread_list'][::-1]:
    if st.sidebar.button(str(id)):
        st.session_state['thread_id'] = id
        messages = get_msg(id)

        temp_msg = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                role='user'
            else:
                role = 'assistant'

            temp_msg.append({'role': role, 'content': msg.content})
        st.session_state['msg_history'] = temp_msg


CONFIG = {
    'configurable' : {'thread_id': st.session_state['thread_id']}
}

for msg in st.session_state['msg_history']:
    with st.chat_message(msg['role']):
        st.text(msg['content'])

user_inp = st.chat_input('Type Here')

if user_inp:
    st.session_state['msg_history'].append({'role': 'user', 'content':user_inp})
    with st.chat_message('user'):
        st.text(user_inp)

    # response = chatbot.invoke({'message':[HumanMessage(content = user_inp)]}, config=CONFIG)
    
    with st.chat_message('assistant'):
        response = st.write_stream(
            message_chunk for message_chunk, metadata in chatbot.stream(
                {'message': [HumanMessage(content=user_inp)]}, config=CONFIG, stream_mode='messages'
            )
        )
        st.session_state['msg_history'].append({'role': 'assistant', 'content':response})
