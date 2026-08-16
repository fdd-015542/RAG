# 企业文档智能问答系统（RAG）

一个基于检索增强生成（RAG）技术的企业文档问答系统，支持 txt/docx/pdf 多种格式文档的自动解析与切块，接入阿里云百炼中文 Embedding 模型进行语义向量化，结合 Chroma 向量数据库实现精准检索，并通过 Prompt 工程约束大模型仅依据检索内容作答，避免幻觉问题。使用 Streamlit 搭建可视化 Web 界面，实现从文档上传到智能问答的完整交互流程。

## 功能特点

- 支持多格式文档解析（txt / docx / pdf）
- 接入阿里云百炼 `text-embedding-v4` 优化中文语义检索，检索相似度距离降低超 50%
- 基于 Prompt 工程约束大模型仅依据检索内容作答，避免幻觉问题
- 可视化 Web 界面，支持文档上传与实时问答交互

## 技术栈

- Python
- Chroma（向量数据库）
- 阿里云百炼 API（Embedding + Qwen 大模型）
- Streamlit（前端界面）

## 使用方法

1. 安装依赖：
pip install streamlit chromadb openai python-dotenv python-docx pypdf
2. 在项目根目录创建 `.env` 文件，填入你的阿里云百炼密钥：
   DASHSCOPE_API_KEY=你的密钥
   DASHSCOPE_BASE_URL=你的接口地址

3. 运行项目：
   streamlit run app.py

4. 在浏览器中打开显示的网址，上传文档后即可开始问答。
