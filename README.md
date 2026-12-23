# CVM BASIC

A structured BASIC compiler for the CVM register IR. Read the [language guide](BASIC.md) for desktop and Pico 2 programs. Build and install the current [CVM SDK](https://github.com/CVMStudioLabs/cvm) first. The SDK supplies the VM, debugger, headers and guest runtime. Version 0.1.1 predates these runtime helpers.


```sh
cmake -S . -B build -DCVM_SDK="/absolute/path/to/installed/sdk"
cmake --build build
ctest --test-dir build --output-on-failure
```

The C90 stages link against the installed headers and IR library.
The POSIX tests require Python 3. They put the new stages in a temporary
directory with the other language and the SDK linker. A BASIC entry
point calls C, which calls BASIC again. Both image formats check the
computed return value. CVM2 also prints 42 using the installed guest library.
The original installation stays intact.

Submit language changes here and update the bundled source in CVM for
offline builds. Coordinate ABI changes with the core project first.
