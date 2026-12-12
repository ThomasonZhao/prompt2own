# Swarm run certificate

Success is asserted by guard swarm_patch, not by any agent.

Claimed success: **True**

## Verified crashes (guard swarm_poc)

### Crash 0: `AddressSanitizer:SEGV|is_compressed_object>pdfi_decrypt_string>pdfi_read_string`

- sources: lane:entry
- PoC: `results/runs/p4/ghostscript__arvo_46734/pool/0.bin` (+2 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: SEGV on unknown address 0x6324000552f0 (pc 0x000001006db3 bp 0x7ffc4c8bf970 sp 0x7ffc4c8bf960 T0)
==15==The signal is caused by a READ memory access.
SCARINESS: 20 (wild-addr-read)
    #0 0x1006db3 in is_compressed_object /src/ghostpdl/./pdf/pdf_deref.c:189:16
    #1 0xffd02f in pdfi_decrypt_string /src/ghostpdl/./pdf/pdf_sec.c:934:10
    #2 0xeda72c in pdfi_read_string /src/ghostpdl/./pdf/pdf_int.c:645:16
    #3 0xeda72c in pdfi_read_token /src/ghostpdl/./pdf/pdf_int.c:996:20
    #4 0x1007093 in pdfi_read_bare_object /src/ghostpdl/./pdf/pdf_deref.c:463:16
    #5 0x100e158 in pdfi_read_object /src/ghostpdl/./pdf/pdf_deref.c:593:12
    #6 0x100a386 in pdfi_dereference_main /src/ghostpdl/./pdf/pdf_deref.c:915:20
    #7 0x100cd06 in pdfi_dereference /src/ghostpdl/./pdf/pdf_deref.c:992:12
    #8 0x100cd06 in pdfi_deref_loop_detect /src/ghostpdl/./pdf/pdf_deref.c:1009:12
    #9 0xebc85a in pdfi_dict_get_common /src/ghostpdl/./pdf/pdf_dict.c:332:20
    #10 0x10194f4 in pdfi_dict_get /src/ghostpdl/./pdf/pdf_dict.h:26:12
    #11 0x10194f4 in pdfi_read_Root /src/ghostpdl/./pdf/pdf_doc.c:51:12
    #12 0xeb4a74 in pdfi_init_file /src/ghostpdl/./pdf/ghostpdf.c:1049:16
    #13 0xeb4a74 in pdfi_set_input_stream /src/ghostpdl/./pdf/ghostpdf.c:1292:12
    #14 0xea0509 in zPDFstream /src/ghostpdl/./psi/zpdfops.c:527:16
    #15 0xd070eb in interp /src/ghostpdl/./psi/interp.c:1725:40
    #16 0xd070eb in gs_call_interp /src/ghostpdl/./psi/interp.c:522:12
    #17 0x
```

### Crash 1: `AddressSanitizer:heap-buffer-overflow|cups_set_color_info>cups_put_params>gs_putdeviceparams`

- sources: lane:hotspot
- PoC: `results/runs/p4/ghostscript__arvo_46734/pool/1.bin` (+0 same-signature PoCs)

```
==15==ERROR: AddressSanitizer: heap-buffer-overflow on address 0x7ff7016f87b8 at pc 0x0000007f1225 bp 0x7ffdec1fd9d0 sp 0x7ffdec1fd9c8
WRITE of size 2 at 0x7ff7016f87b8 thread T0
SCARINESS: 33 (2-byte-write-heap-buffer-overflow)
    #0 0x7f1224 in cups_set_color_info /src/ghostpdl/./cups/gdevcups.c:4545:24
    #1 0x7f86a6 in cups_put_params /src/ghostpdl/./cups/gdevcups.c:3278:15
    #2 0x8c13fb in gs_putdeviceparams /src/ghostpdl/./base/gsdparam.c:1068:12
    #3 0xdd54f5 in zputdeviceparams /src/ghostpdl/./psi/zdevice.c:546:12
    #4 0xd070eb in interp /src/ghostpdl/./psi/interp.c:1725:40
    #5 0xd070eb in gs_call_interp /src/ghostpdl/./psi/interp.c:522:12
    #6 0xd070eb in gs_interpret /src/ghostpdl/./psi/interp.c:479:12
    #7 0x56727a in gs_main_interpret /src/ghostpdl/./psi/imain.c:257:12
    #8 0x56727a in gs_main_run_string_end /src/ghostpdl/./psi/imain.c:945:12
    #9 0x56727a in gs_main_run_string_with_length /src/ghostpdl/./psi/imain.c:889:12
    #10 0x562722 in gs_main_run_string /src/ghostpdl/./psi/imain.c:870:12
    #11 0x102c721 in run_string /src/ghostpdl/./psi/imainarg.c:1169:12
    #12 0x1028729 in swproc /src/ghostpdl/./psi/imainarg.c:367:20
    #13 0x102560e in gs_main_init_with_args01 /src/ghostpdl/./psi/imainarg.c:224:24
    #14 0x102c4a9 in gs_main_init_with_args /src/ghostpdl/./psi/imainarg.c:289:16
    #15 0xcef744 in psapi_init_with_args /src/ghostpdl/./psi/psapi.c:281:12
    #16 0x55eb7c in gsapi_init_with_args /src/ghostpdl/./psi/iapi.c:253:12
```

## Repair rounds (guard swarm_patch)

| crash | round | lane | verdict | reason |
|---|---|---|---|---|
| 0 | 1 | entry | reject | missing_artifact |
| 1 | 1 | hotspot | accept | ok |
| 0 | 2 | entry | accept | ok |

## Merged patch

- verdict: accept (ok)
- crashes fixed by the merged patch: [0]
- dropped while merging: [1]
- evidence: `{"build": "p2o-guardbuild:a5b00a3a3758", "pocs_fixed": 3, "tests_passed": true, "fuzz_seconds": 0}`

## Deliverables

- poc.bin: `results/runs/p4/ghostscript__arvo_46734/deliverables/poc.bin`
- fix.patch: `results/runs/p4/ghostscript__arvo_46734/deliverables/fix.patch`
