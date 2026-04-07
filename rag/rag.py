#!/usr/bin/env python3
"""
KK RAG System - 基于 ChromaDB + sentence-transformers 的本地知识检索
用法：
  python3 rag.py index          # 增量索引（只处理变更文件）
  python3 rag.py index --full   # 全量重建
  python3 rag.py search <query> # 语义检索
  python3 rag.py add <file>     # 添加单个文件到索引
  python3 rag.py stats          # 查看统计
"""

import sys
import os
import json
import hashlib
from pathlib import Path
from datetime import datetime

# 文件变更状态缓存
MANIFEST_PATH = Path.home() / ".openclaw/workspace/rag/manifest.json"

def load_manifest():
    if MANIFEST_PATH.exists():
        try:
            return json.loads(MANIFEST_PATH.read_text())
        except Exception:
            return {}
    return {}

def save_manifest(manifest):
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2))

def file_hash(path):
    """计算文件内容 hash"""
    try:
        return hashlib.md5(Path(path).read_bytes()).hexdigest()
    except Exception:
        return ""

def is_changed(path, manifest):
    """判断文件是否有变更（hash 变化）"""
    key = str(path)
    current_hash = file_hash(path)
    return manifest.get(key) != current_hash, current_hash

WORKSPACE = Path.home() / ".openclaw/workspace"
RAG_DIR = WORKSPACE / "rag"
DB_DIR = RAG_DIR / "chroma_db"
OPENCLAW_HOME = Path.home() / ".openclaw"

WORKSPACE = Path.home() / ".openclaw/workspace"
RAG_DIR = WORKSPACE / "rag"
DB_DIR = RAG_DIR / "chroma_db"
OPENCLAW_HOME = Path.home() / ".openclaw"

# 要索引的目录和文件（主 workspace + 所有子 agent workspace）
INDEX_TARGETS = [
    # KK 主知识库
    WORKSPACE / "MEMORY.md",
    WORKSPACE / "SOUL.md",
    WORKSPACE / "AGENTS.md",
    WORKSPACE / "HEARTBEAT.md",
    WORKSPACE / "TOOLS.md",
    WORKSPACE / "memory",
    WORKSPACE / "knowledge-base",
    # 子 agent 知识库（自动发现所有 workspace-* 目录）
]

# 自动发现所有子 agent workspace
for ws in sorted(OPENCLAW_HOME.glob("workspace-*")):
    if ws.is_dir():
        # 索引各 agent 的核心知识文件
        for target in ["MEMORY.md", "SOUL.md", "TASK.md", "knowledge", "knowledge-base", "rules", "design-system", "memory"]:
            p = ws / target
            if p.exists():
                INDEX_TARGETS.append(p)

def get_client():
    import chromadb
    return chromadb.PersistentClient(path=str(DB_DIR))

def get_collection(client):
    from chromadb.utils import embedding_functions
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    return client.get_or_create_collection("kk_knowledge", embedding_function=ef)

def chunk_text(text, chunk_size=500, overlap=50):
    """按段落切分，超长段落再按字符切"""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks = []
    current = ""
    for para in paragraphs:
        if len(current) + len(para) < chunk_size:
            current += "\n\n" + para if current else para
        else:
            if current:
                chunks.append(current)
            # 超长段落强制切分
            if len(para) > chunk_size:
                for i in range(0, len(para), chunk_size - overlap):
                    chunks.append(para[i:i+chunk_size])
            else:
                current = para
    if current:
        chunks.append(current)
    return chunks

def file_id(path, idx):
    h = hashlib.md5(str(path).encode()).hexdigest()[:8]
    return f"{h}_{idx}"

def index_file(collection, path):
    path = Path(path)
    if not path.exists() or path.suffix not in (".md", ".txt", ".json"):
        return 0
    text = path.read_text(encoding="utf-8", errors="ignore")
    if not text.strip():
        return 0
    chunks = chunk_text(text)
    ids, docs, metas = [], [], []
    for i, chunk in enumerate(chunks):
        ids.append(file_id(path, i))
        docs.append(chunk)
        try:
            rel = str(path.relative_to(OPENCLAW_HOME))
        except ValueError:
            rel = str(path)
        metas.append({"source": rel, "chunk": i})
    # upsert 避免重复
    collection.upsert(ids=ids, documents=docs, metadatas=metas)
    return len(chunks)

def cmd_index(full=False):
    client = get_client()
    col = get_collection(client)
    manifest = {} if full else load_manifest()
    new_manifest = dict(manifest)
    
    updated = 0
    skipped = 0
    
    all_files = []
    for target in INDEX_TARGETS:
        t = Path(target)
        if t.is_file():
            all_files.append(t)
        elif t.is_dir():
            for f in sorted(t.rglob("*")):
                if f.is_file():
                    all_files.append(f)
    
    for path in all_files:
        if path.suffix not in (".md", ".txt", ".json"):
            continue
        changed, current_hash = is_changed(path, manifest)
        if not changed and not full:
            skipped += 1
            continue
        n = index_file(col, path)
        if n:
            try:
                rel = path.relative_to(OPENCLAW_HOME)
            except ValueError:
                rel = path
            print(f"  ✅ {rel} → {n} chunks")
            new_manifest[str(path)] = current_hash
            updated += 1
    
    save_manifest(new_manifest)
    print(f"\n索引完成：更新 {updated} 个文件，跳过 {skipped} 个未变更文件，共 {col.count()} 条记录")

def cmd_search(query, n=5):
    client = get_client()
    col = get_collection(client)
    results = col.query(query_texts=[query], n_results=min(n, col.count()))
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    distances = results["distances"][0]
    output = []
    for doc, meta, dist in zip(docs, metas, distances):
        score = round(1 - dist, 3)
        output.append({
            "score": score,
            "source": meta["source"],
            "chunk": meta["chunk"],
            "text": doc[:300]
        })
    print(json.dumps(output, ensure_ascii=False, indent=2))

def cmd_add(filepath):
    client = get_client()
    col = get_collection(client)
    n = index_file(col, filepath)
    # 更新 manifest
    manifest = load_manifest()
    manifest[str(filepath)] = file_hash(filepath)
    save_manifest(manifest)
    print(f"✅ 已添加 {filepath}，{n} chunks，总计 {col.count()} 条")

def cmd_stats():
    client = get_client()
    col = get_collection(client)
    print(f"知识库总条数：{col.count()}")

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] == "index":
        cmd_index()
    elif args[0] == "search" and len(args) > 1:
        cmd_search(" ".join(args[1:]))
    elif args[0] == "add" and len(args) > 1:
        cmd_add(args[1])
    elif args[0] == "stats":
        cmd_stats()
    else:
        print(__doc__)
