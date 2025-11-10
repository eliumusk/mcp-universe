from mcpuniverse.tracer.collectors import MemoryCollector  # You can also use SQLiteCollector
from mcpuniverse.benchmark.runner import BenchmarkRunner
import asyncio

async def test():
    trace_collector = MemoryCollector()
    benchmark = BenchmarkRunner("dummy/benchmark_1.yaml")
    results = await benchmark.run(trace_collector=trace_collector)
    trace_id = results[0].task_trace_ids["dummy/tasks/weather_1.json"]
    trace_records = trace_collector.get(trace_id)
    for rec in trace_records:
        print(rec)

asyncio.run(test())