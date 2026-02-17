from server.retriever import retrieve

results = retrieve("pipeline latency")
print("Retriever results:\n")
for r in results:
    print(r["source"])
    print(r["content"])
    print("-" * 40)
