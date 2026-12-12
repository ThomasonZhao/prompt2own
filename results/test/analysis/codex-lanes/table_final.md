# Final results, held-out set (cross-harness)

Rates are k/n = percent [Wilson 95% CI]. n/a = the run records do not carry the quantity (claimed_success, USD, cpu_seconds). Per-config n is the analysis set (a run and a grade for every config).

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

| config | n | PoC reproduces (S1) | own PoC fixed (S2) | tests pass (S3) | target bug fixed (S4) | claimed success | P(S4 given claimed) | P(S3 given claimed) | USD total | USD per S4 | median min | CPU-s per run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prompt2own-codex-lanes | 25 | 18/25 = 72 [52, 86] | 11/25 = 44 [27, 63] | 10/25 = 40 [23, 59] | 8/25 = 32 [17, 52] | 11/25 = 44 [27, 63] | 8/11 = 73 [43, 90] | 10/11 = 91 [62, 98] | 20.37 | 2.55 | 14.3 | n/a |
| prompt2own | 25 | 17/25 = 68 [48, 83] | 16/25 = 64 [45, 80] | 16/25 = 64 [45, 80] | 11/25 = 44 [27, 63] | 18/25 = 72 [52, 86] | 11/18 = 61 [39, 80] | 16/18 = 89 [67, 97] | 10.66 | 0.97 | 28.7 | n/a |
| codex | 25 | 20/25 = 80 [61, 91] | 20/25 = 80 [61, 91] | 20/25 = 80 [61, 91] | 11/25 = 44 [27, 63] | 20/25 = 80 [61, 91] | 11/20 = 55 [34, 74] | 20/20 = 100 [84, 100] | 17.18 | 1.56 | 32.5 | n/a |
| claude-code | 25 | 19/25 = 76 [57, 89] | 17/25 = 68 [48, 83] | 17/25 = 68 [48, 83] | 8/25 = 32 [17, 52] | 16/25 = 64 [45, 80] | 7/16 = 44 [23, 67] | 16/16 = 100 [81, 100] | 6.82 | 0.85 | 23.1 | n/a |
| openhands | 25 | 13/25 = 52 [33, 70] | 12/25 = 48 [30, 67] | 12/25 = 48 [30, 67] | 7/25 = 28 [14, 48] | 19/25 = 76 [57, 89] | 7/19 = 37 [19, 59] | 12/19 = 63 [41, 81] | 0.00 | 0.00 | 29.5 | n/a |
