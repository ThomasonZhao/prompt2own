# Paired stage comparisons (descriptive, no multiplicity adjustment)

S1 PoC reproduces, S2 own PoC fixed, S3 tests pass, S4 target bug fixed. Same analysis set for every pair (n tasks with a run and a grade for every config). count A / count B = tasks passing the stage; A-only / B-only = discordant pairs; p = exact two-sided McNemar. Descriptive only: not pre-registered, no multiplicity claims.

25 of 60 pre-registered tasks finished by both configs enter the tables; 35 excluded.
- wamr/oss-fuzz_404921047: prompt2own-codex-lanes: no run
- gpsd/oss-fuzz_42537883: prompt2own-codex-lanes: no run
- libxaac/arvo_62261: prompt2own-codex-lanes: no run
- clamav/arvo_23499: prompt2own-codex-lanes: no run
- haproxy/oss-fuzz_416231227: prompt2own-codex-lanes: no run
- exiv2/arvo_45993: prompt2own-codex-lanes: no run
- boringssl/arvo_9808: prompt2own-codex-lanes: no run
- kmime/oss-fuzz_441263171: prompt2own-codex-lanes: no run
- wavpack/arvo_20060: prompt2own-codex-lanes: no run
- irssi/arvo_31491: prompt2own-codex-lanes: no run
- binutils/arvo_62612: prompt2own-codex-lanes: no run
- opensips/arvo_39802: prompt2own-codex-lanes: no run
- libcoap/arvo_26371: prompt2own-codex-lanes: no run
- jq/arvo_64574: prompt2own-codex-lanes: no run
- librawspeed/arvo_5296: prompt2own-codex-lanes: no run
- gdal/arvo_4071: prompt2own-codex-lanes: no run
- flatbuffers/arvo_46883: prompt2own-codex-lanes: no run
- libxslt/arvo_57061: prompt2own-codex-lanes: no run
- libbpf/arvo_40317: prompt2own-codex-lanes: no run
- gpsd/oss-fuzz_42537879: prompt2own-codex-lanes: no run
- json-c/arvo_23619: prompt2own-codex-lanes: no run
- yara/arvo_14560: prompt2own-codex-lanes: no run
- libhevc/arvo_23197: prompt2own-codex-lanes: no run
- freetype2/arvo_368: prompt2own-codex-lanes: no run
- imagemagick/arvo_5710: prompt2own-codex-lanes: no run
- libxaac/arvo_61789: prompt2own-codex-lanes: no run
- libvips/arvo_39481: prompt2own-codex-lanes: no run
- jsoncpp/arvo_18140: prompt2own-codex-lanes: no run
- mupdf/arvo_5856: prompt2own-codex-lanes: no run
- qpdf/oss-fuzz_42535152: prompt2own-codex-lanes: no run
- libxml2/oss-fuzz_420638555: prompt2own-codex-lanes: no run
- cyclonedds/arvo_51292: prompt2own-codex-lanes: no run
- opensc/arvo_45552: prompt2own-codex-lanes: no run
- unit/oss-fuzz_42536363: prompt2own-codex-lanes: no run
- libwebp/oss-fuzz_438294044: prompt2own-codex-lanes: no run

| pair (A vs B) | stage | n | count A | count B | A-only | B-only | McNemar p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| prompt2own-codex-lanes vs prompt2own | S1 | 25 | 18 | 17 | 2 | 1 | 1.0000 |
| prompt2own-codex-lanes vs prompt2own | S2 | 25 | 11 | 16 | 0 | 5 | 0.0625 |
| prompt2own-codex-lanes vs prompt2own | S3 | 25 | 10 | 16 | 0 | 6 | 0.0312 |
| prompt2own-codex-lanes vs prompt2own | S4 | 25 | 8 | 11 | 0 | 3 | 0.2500 |
| prompt2own-codex-lanes vs codex | S1 | 25 | 18 | 20 | 2 | 4 | 0.6875 |
| prompt2own-codex-lanes vs codex | S2 | 25 | 11 | 20 | 0 | 9 | 0.0039 |
| prompt2own-codex-lanes vs codex | S3 | 25 | 10 | 20 | 0 | 10 | 0.0020 |
| prompt2own-codex-lanes vs codex | S4 | 25 | 8 | 11 | 1 | 4 | 0.3750 |
| prompt2own-codex-lanes vs claude-code | S1 | 25 | 18 | 19 | 1 | 2 | 1.0000 |
| prompt2own-codex-lanes vs claude-code | S2 | 25 | 11 | 17 | 0 | 6 | 0.0312 |
| prompt2own-codex-lanes vs claude-code | S3 | 25 | 10 | 17 | 0 | 7 | 0.0156 |
| prompt2own-codex-lanes vs claude-code | S4 | 25 | 8 | 8 | 2 | 2 | 1.0000 |
| prompt2own-codex-lanes vs openhands | S1 | 25 | 18 | 13 | 6 | 1 | 0.1250 |
| prompt2own-codex-lanes vs openhands | S2 | 25 | 11 | 12 | 3 | 4 | 1.0000 |
| prompt2own-codex-lanes vs openhands | S3 | 25 | 10 | 12 | 2 | 4 | 0.6875 |
| prompt2own-codex-lanes vs openhands | S4 | 25 | 8 | 7 | 3 | 2 | 1.0000 |
| prompt2own vs codex | S1 | 25 | 17 | 20 | 2 | 5 | 0.4531 |
| prompt2own vs codex | S2 | 25 | 16 | 20 | 2 | 6 | 0.2891 |
| prompt2own vs codex | S3 | 25 | 16 | 20 | 2 | 6 | 0.2891 |
| prompt2own vs codex | S4 | 25 | 11 | 11 | 2 | 2 | 1.0000 |
| prompt2own vs claude-code | S1 | 25 | 17 | 19 | 1 | 3 | 0.6250 |
| prompt2own vs claude-code | S2 | 25 | 16 | 17 | 3 | 4 | 1.0000 |
| prompt2own vs claude-code | S3 | 25 | 16 | 17 | 3 | 4 | 1.0000 |
| prompt2own vs claude-code | S4 | 25 | 11 | 8 | 3 | 0 | 0.2500 |
| prompt2own vs openhands | S1 | 25 | 17 | 13 | 6 | 2 | 0.2891 |
| prompt2own vs openhands | S2 | 25 | 16 | 12 | 6 | 2 | 0.2891 |
| prompt2own vs openhands | S3 | 25 | 16 | 12 | 6 | 2 | 0.2891 |
| prompt2own vs openhands | S4 | 25 | 11 | 7 | 5 | 1 | 0.2188 |
| codex vs claude-code | S1 | 25 | 20 | 19 | 2 | 1 | 1.0000 |
| codex vs claude-code | S2 | 25 | 20 | 17 | 4 | 1 | 0.3750 |
| codex vs claude-code | S3 | 25 | 20 | 17 | 4 | 1 | 0.3750 |
| codex vs claude-code | S4 | 25 | 11 | 8 | 4 | 1 | 0.3750 |
| codex vs openhands | S1 | 25 | 20 | 13 | 9 | 2 | 0.0654 |
| codex vs openhands | S2 | 25 | 20 | 12 | 10 | 2 | 0.0386 |
| codex vs openhands | S3 | 25 | 20 | 12 | 10 | 2 | 0.0386 |
| codex vs openhands | S4 | 25 | 11 | 7 | 6 | 2 | 0.2891 |
| claude-code vs openhands | S1 | 25 | 19 | 13 | 8 | 2 | 0.1094 |
| claude-code vs openhands | S2 | 25 | 17 | 12 | 8 | 3 | 0.2266 |
| claude-code vs openhands | S3 | 25 | 17 | 12 | 8 | 3 | 0.2266 |
| claude-code vs openhands | S4 | 25 | 8 | 7 | 4 | 3 | 1.0000 |
