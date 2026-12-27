#!/bin/sh
# compila src/ para WebAssembly com o Zig (pip install ziglang)
cd "$(dirname "$0")/src" || exit 1
CC="python3 -m ziglang cc -target wasm32-wasi"
CF="-O3 -ffast-math -fno-sanitize=all -std=gnu89 -DNORMALUNIX -DLINUX -w -ferror-limit=0"
N="r_hi.c web.c opl3.c"
ls *.c | grep -vxF "$(echo $N | tr ' ' '\n')" | xargs -P 2 -I{} $CC $CF -c {} -o {}.o
for f in $N; do $CC $CF -std=gnu99 -c $f -o $f.o; done
$CC -mexec-model=reactor -O3 -Wl,--export-memory -Wl,-z,stack-size=1048576 -Wl,--strip-all -o ../jogo.wasm *.o -lm
