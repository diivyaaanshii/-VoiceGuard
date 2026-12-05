import argparse, concurrent.futures, json, time
from src.ingestion.processor import parse_call
from src.engine.auditor import Auditor

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--calls", type=int, default=1000)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    if args.calls < 1 or args.workers < 1:
        raise SystemExit("calls and workers must be positive")
    auditor = Auditor()
    def run(i):
        raw = {"call_id":f"BENCH-{i}","agent_id":f"AGENT-{i%10}","turns":[
            {"speaker":"customer","text":"Can you help me?"},
            {"speaker":"agent","text":"I can explain the available process and conditions."}]}
        start = time.perf_counter()
        auditor.evaluate(parse_call(raw))
        return (time.perf_counter() - start) * 1000
    start_all = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        latencies = list(pool.map(run, range(args.calls)))
    elapsed = time.perf_counter() - start_all
    ordered = sorted(latencies)
    def pct(p):
        return round(ordered[min(len(ordered)-1, int((len(ordered)-1)*p))], 3)
    print(json.dumps({
        "calls":args.calls, "workers":args.workers,
        "elapsed_seconds":round(elapsed,3),
        "throughput_calls_per_second":round(args.calls/elapsed,2),
        "latency_ms":{"p50":pct(.50),"p95":pct(.95),"p99":pct(.99)},
        "note":"Synthetic in-process evaluation only; not a production capacity claim."
    }, indent=2))
if __name__ == "__main__":
    main()
