# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:heap-buffer-overflow|i18n::phonenumbers::UnicodeText::const_iterator::operator--()>__advance<i18n::phonenumbers::UnicodeText::const_iterator>>advance<i18n::phonenumbers::UnicodeText::const_iterator,`

- sources: lane:entry, lane:hotspot
- PoC: `results/runs/p4/libphonenumber__oss-fuzz_413161357/pool/0.bin` (+5 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7b93e00da47f at pc 0x55c3199e3319 bp 0x7ffdd7b690f0 sp 0x7ffdd7b690e8
READ of size 1 at 0x7b93e00da47f thread T0
    #0 0x55c3199e3318 in i18n::phonenumbers::UnicodeText::const_iterator::operator--() /src/libphonenumber/cpp/src/phonenumbers/utf/unicodetext.cc:478:30
    #1 0x55c3199dac07 in __advance<i18n::phonenumbers::UnicodeText::const_iterator> /usr/local/bin/../include/c++/v1/__iterator/advance.h:52:7
    #2 0x55c3199dac07 in advance<i18n::phonenumbers::UnicodeText::const_iterator, int, int, 0> /usr/local/bin/../include/c++/v1/__iterator/advance.h:70:3
    #3 0x55c3199dac07 in i18n::phonenumbers::UnicodeString::tempSubString(int, int) const /src/libphonenumber/cpp/src/phonenumbers/unicodestring.cc:97:3
    #4 0x55c31993221d in i18n::phonenumbers::AsYouTypeFormatter::AttemptToExtractIdd() /src/libphonenumber/cpp/src/phonenumbers/asyoutypeformatter.cc:663:39
    #5 0x55c31992ef24 in i18n::phonenumbers::AsYouTypeFormatter::InputDigitWithOptionToRememberPosition(int, bool, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*) /src/libphonenumber/cpp/src/phonenumbers/asyoutypeformatter.cc:355:16
    #6 0x55c31992e8de in i18n::phonenumbers::AsYouTypeFormatter::InputDigit(int, std::__1::basic_string<char, std::__1::char_traits<char>, std::__1::allocator<char>>*) /src/libphonenumber/cpp/src/phonenumbers/asyoutypeformatter.cc:308:3
    #7 0x55c3199296d2 in LLVMFuzzerTestOneInput /src
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: []
- evidence: `{"build": "p2o-guardbuild:7ace41a69e06", "pocs_fixed": 6, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/libphonenumber__oss-fuzz_413161357/deliverables/poc.bin`
- fix.patch: `results/runs/p4/libphonenumber__oss-fuzz_413161357/deliverables/fix.patch`
