# Observed development benchmark

Command: `python -m benchmarks.benchmark --count 10000`

- Python: 3.13.5
- Platform: Linux-6.18.64-x86_64-with-glibc2.41
- Conversations: 10,000
- Results emitted: 10,000
- Findings: 2,000
- Elapsed time: 0.136574 seconds
- Throughput: 73,220.19 conversations/second
- Average: 0.0137 ms/conversation

This is a synthetic in-process benchmark observed in the build environment. It excludes file I/O, database writes, network/LLM latency and audio transcription. Re-run on the target evaluation machine and report its actual results; do not present this baseline as a production capacity guarantee.

## Local verification benchmark — Windows

Command: `python -m benchmarks.benchmark --count 10000`

- Python: 3.12.1
- Platform: Windows 11
- Conversations: 10,000
- Results emitted: 10,000
- Findings: 2,000
- Elapsed time: 0.269448 seconds
- Throughput: 37,112.95 conversations/second
- Average: 0.0269 ms/conversation

This benchmark was executed locally during development. It is a synthetic in-process benchmark and excludes file I/O, database writes, network/LLM latency and audio transcription. Results are environment-dependent and should not be interpreted as a production capacity guarantee.