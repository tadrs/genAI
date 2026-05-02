import os
import re
import pathlib
import sqlite3

from django.conf import settings
from langchain.tools import tool
from langchain_openai import OpenAIEmbeddings
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from tavily import TavilyClient


vectorstore = None

def get_vectorstore():
    global vectorstore

    if vectorstore:
        return vectorstore

    embeddings = OpenAIEmbeddings(
        model="text-embedding-3-small",
        openai_api_key=settings.OPENAI_API_KEY,
    )

    chroma_dir = str(settings.CHROMA_DIR)

    if os.path.exists(chroma_dir) and os.listdir(chroma_dir):
        vectorstore = Chroma(
            collection_name="chef_knowledge",
            embedding_function=embeddings,
            persist_directory=chroma_dir,
        )
        return vectorstore

    data_dir = settings.DATA_DIR
    paths = list(pathlib.Path(data_dir).glob("**/*.pdf"))

    docs = []
    for path in paths:
        loader = TextLoader(str(path))
        docs.extend(loader.load())

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=120,
    )

    chunks = splitter.split_documents(docs)

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=chroma_dir,
    )

    return vectorstore


@tool
def rag_search_tool(query: str) -> str:
    """search from local files"""
    vs = get_vectorstore()
    docs = vs.similarity_search(query, k=3)

    if not docs:
        return "No data found"

    return "\n".join([d.page_content for d in docs])


@tool
def search_recipes_in_db(query: str) -> str:
    """search recipes from sqlite db"""
    conn = sqlite3.connect(str(settings.BASE_DIR / "db.sqlite3"))
    cursor = conn.cursor()

    query_lower = query.lower()

    sql = "SELECT name, cuisine, difficulty FROM recipes WHERE LOWER(name) LIKE ? LIMIT 5"

    try:
        cursor.execute(sql, (f"%{query_lower}%",))
        rows = cursor.fetchall()
    finally:
        conn.close()

    if not rows:
        return "No recipes found"

    return "\n".join([
        f"{r[0]} - {r[1]} - {r[2]}"
        for r in rows
    ])

@tool
def search_online_tool(query: str) -> str:
    """
    Search for general information online.
    Use when the user asks about anything not found in local data.
    """
    client = TavilyClient()

    try:
        result = client.search(query, max_results=3)

        formatted = []
        for r in result.get("results", []):
            formatted.append(
                f"- {r.get('title', '')}: {r.get('content', '')[:200]}"
            )

        return "\n".join(formatted) if formatted else "No results found."

    except Exception as e:
        return f"Search error: {str(e)}"