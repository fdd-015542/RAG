import streamlit as st
import chromadb
from chromadb import Documents, EmbeddingFunction, Embeddings
from openai import OpenAI
from dotenv import load_dotenv
import os
import docx
import pypdf

# ========== 读取密钥，跟之前一样 ==========
load_dotenv()
api_key = os.getenv("DASHSCOPE_API_KEY")
base_url = os.getenv("DASHSCOPE_BASE_URL")
client_ai = OpenAI(api_key=api_key, base_url=base_url)

# ========== 中文Embedding类，跟之前一样 ==========
class MyEmbeddingFunction(EmbeddingFunction):
    def __call__(self, input: Documents) -> Embeddings:
        response = client_ai.embeddings.create(model="text-embedding-v4", input=input)
        return [item.embedding for item in response.data]
    @staticmethod
    def name():
        return "dashscope-text-embedding-v4"

# ========== 读取文档函数，改动一点：接收"上传的文件"而不是文件路径 ==========
def read_document(uploaded_file):
    if uploaded_file.name.endswith(".docx"):
        doc = docx.Document(uploaded_file)
        return "\n".join([para.text for para in doc.paragraphs])
    elif uploaded_file.name.endswith(".pdf"):
        reader = pypdf.PdfReader(uploaded_file)
        full_text = ""
        for page in reader.pages:
            full_text += page.extract_text()
        return full_text
    elif uploaded_file.name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8")
    else:
        raise ValueError("不支持的文件格式")

# ========== 网页标题 ==========
st.title("公司制度问答助手")

# ========== 文件上传按钮，网页上会显示一个"选择文件"框 ==========
uploaded_file = st.file_uploader("上传文档（支持txt/docx/pdf）", type=["txt", "docx", "pdf"])

if uploaded_file is not None:
    # ========== 读取 + 切块 ==========
    content = read_document(uploaded_file)
    chunks = content.split('\n\n')
    chunks = [a.strip() for a in chunks if a.strip() != '']

    # ========== 建立向量数据库，存进去 ==========
    # st.session_state是Streamlit用来"记住上一次状态"的地方
    # 这里用它确保同一份文件不会每次都重复存一遍
    if "collection" not in st.session_state:
        client = chromadb.Client()
        collection = client.get_or_create_collection(
            'app_collection',
            embedding_function=MyEmbeddingFunction()
        )
        ids = [str(b) for b in range(len(chunks))]
        collection.add(documents=chunks, ids=ids)
        st.session_state["collection"] = collection
        st.success(f"文档已处理完成，共切分成{len(chunks)}段")

    collection = st.session_state["collection"]

    # ========== 提问输入框 ==========
    user_question = st.text_input("请输入你的问题：")

    # ========== 点击按钮后执行查询+生成回答 ==========
    if st.button("提问") and user_question:
        results = collection.query(query_texts=[user_question], n_results=2)
        retrieved_docs = results['documents'][0]
        context = "\n".join(retrieved_docs)

        prompt = f"""你是一个公司制度问答助手。请根据以下资料，用完整、自然的语言回答问题。只根据资料内容作答，如果资料中没有相关信息，请直接说不知道，不要编造。

资料：
{context}

问题：{user_question}
"""
        chat_response = client_ai.chat.completions.create(
            model="qwen-plus",
            messages=[{"role": "user", "content": prompt}]
        )
        answer = chat_response.choices[0].message.content

        st.write("**AI回答：**")
        st.write(answer)