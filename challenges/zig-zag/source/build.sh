#!/bin/sh

set -e

zig build-exe main.zig -O Debug -target x86_64-linux-none
strip -S main

mv main zig-zag
rm main.o
