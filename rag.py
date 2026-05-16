from langchain_text_splitters import CharacterTextSplitter

from langchain_community.vectorstores import FAISS

from langchain_community.embeddings import FakeEmbeddings

def setup_rag():

    with open(
        "data.txt",
        "r",
        encoding="utf-8"
    ) as file:

        text = file.read()

    splitter = CharacterTextSplitter(
        chunk_size=300,
        chunk_overlap=50
    )

    chunks = splitter.split_text(text)

    docs = []

    for chunk in chunks:

        docs.append({
            "page_content": chunk
        })

    texts = []

    for doc in docs:

        texts.append(
            doc["page_content"]
        )

    embeddings = FakeEmbeddings(
        size=1352
    )

    vectorstore = FAISS.from_texts(
        texts,
        embeddings
    )

    return vectorstore