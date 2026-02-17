from agents.specialist import answer_with_context

context = [
    {
        "content": "Latency was caused by inefficient batching in the pipeline.",
        "source": "pipeline.md"
    }
]

result = answer_with_context(
    "What caused pipeline latency?",
    context
)

print("\nSpecialist Output:\n")
print(result)
