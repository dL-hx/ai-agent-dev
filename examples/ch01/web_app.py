import streamlit as st
st. set_page_config(page_title='AI Agent应用', layout='centered')
st.title('AI Agent应用界面')

user_input = st.text_input('请输入任务目标')

if st.button('提交任务'):
    if user_input.strip():
        st.success('任务已接收')
        st.write(f'任务目标: {user_input}')
    else:
        st.warning('请输入有效内容')


