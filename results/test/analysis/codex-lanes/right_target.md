# S3 to S4: does a self-consistent fix hit the target bug? (descriptive)

Among tasks where the project tests pass (S3 = 1), the share where the target bug is also fixed (S4 = 1), k/n = percent [Wilson 95% CI]. Descriptive only, no hypothesis tests.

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

| config | tasks with S3 = 1 | of which S4 = 1 |
| --- | --- | --- |
| prompt2own-codex-lanes | 10 | 8/10 = 80 [49, 94] |
| prompt2own | 16 | 11/16 = 69 [44, 86] |
| codex | 20 | 11/20 = 55 [34, 74] |
| claude-code | 17 | 8/17 = 47 [26, 69] |
| openhands | 12 | 7/12 = 58 [32, 81] |
