import os

print("embeddings.npy exists:", os.path.exists("embeddings.npy"))
try:
    import fastembed
    print("fastembed installed: yes")
except Exception as e:
    print("fastembed installed: NO ->", e)

import engine
print("embeddings loaded in engine:", engine.EMB is not None)
if engine.EMB is not None:
    print(engine.ai_search("romance between two guys", 5))