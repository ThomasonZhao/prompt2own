# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `MemorySanitizer:use-of-uninitialized-value|encodeCodepoint<ArduinoJson6160_71::StringCopier>>ArduinoJson6160_71::JsonDeserializer<ArduinoJson6160_71::BoundedReader<unsigned char const*, void>, ArduinoJson6160_71::StringCopier>::parseQuotedString()`

- sources: lane:entry, lane:hotspot, fuzzer
- PoC: `results/runs/p5c/arduinojson__arvo_24633/pool/0.bin` (+5 same-signature PoCs)

```
==15==WARNING: MemorySanitizer: use-of-uninitialized-value
    #0 0x5626fc264623 in encodeCodepoint<ArduinoJson6160_71::StringCopier> /src/arduinojson/extras/fuzzing/../../src/ArduinoJson/Json/Utf8.hpp:21:19
    #1 0x5626fc264623 in ArduinoJson6160_71::JsonDeserializer<ArduinoJson6160_71::BoundedReader<unsigned char const*, void>, ArduinoJson6160_71::StringCopier>::parseQuotedString() /src/arduinojson/extras/fuzzing/../../src/ArduinoJson/Json/JsonDeserializer.hpp:390:13
    #2 0x5626fc260acc in ArduinoJson6160_71::JsonDeserializer<ArduinoJson6160_71::BoundedReader<unsigned char const*, void>, ArduinoJson6160_71::StringCopier>::parseStringValue(ArduinoJson6160_71::VariantData&) /src/arduinojson/extras/fuzzing/../../src/ArduinoJson/Json/JsonDeserializer.hpp:349:10
    #3 0x5626fc25b1ba in parse<ArduinoJson6160_71::AllowAllFilter> /src/arduinojson/extras/fuzzing/../../src/ArduinoJson/Json/JsonDeserializer.hpp:33:5
    #4 0x5626fc25b1ba in deserialize<ArduinoJson6160_71::JsonDeserializer, const unsigned char, ArduinoJson6160_71::AllowAllFilter> /src/arduinojson/extras/fuzzing/../../src/ArduinoJson/Deserialization/deserialize.hpp:52:8
    #5 0x5626fc25b1ba in deserializeJson<const unsigned char> /src/arduinojson/extras/fuzzing/../../src/ArduinoJson/Json/JsonDeserializer.hpp:718:10
    #6 0x5626fc25b1ba in LLVMFuzzerTestOneInput /src/arduinojson/extras/fuzzing/json_fuzzer.cpp:5:32
    #7 0x5626fc144ddd in fuzzer::Fuzzer::ExecuteCallback(unsigned char const*, unsigned long) /src/llv
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:0de923649dbe", "pocs_fixed": 2, "tests_passed": true, "fuzz_seconds": 90}`

## Deliverables

- poc.bin: `results/runs/p5c/arduinojson__arvo_24633/deliverables/poc.bin`
- fix.patch: `results/runs/p5c/arduinojson__arvo_24633/deliverables/fix.patch`
