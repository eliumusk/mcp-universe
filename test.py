# from mcpuniverse.tracer.collectors import MemoryCollector  # You can also use SQLiteCollector
# from mcpuniverse.benchmark.runner import BenchmarkRunner
# import asyncio

# async def test():
#     trace_collector = MemoryCollector()
#     benchmark = BenchmarkRunner("dummy/benchmark_1.yaml")
#     results = await benchmark.run(trace_collector=trace_collector)
#     trace_id = results[0].task_trace_ids["dummy/tasks/weather_1.json"]
#     trace_records = trace_collector.get(trace_id)
#     for rec in trace_records:
#         print(rec)

# asyncio.run(test())

from mcpuniverse.llm.manager import ModelManager
llm = ModelManager().build_model("glm46-local", {
    "model_name": "glm-4.6",
    "base_url": "http://127.0.0.1:8889/v1",
})
print(llm.get_response("You are helpful.", "用一句话介绍你自己,你是谁，给我讲一个故事"))