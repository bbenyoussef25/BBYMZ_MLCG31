#!/bin/bash
# Long Pearson screen (design 2) and the uninterrupted interleaved SmallCrush stress tests.
# The stress tests draw an estimated 14.2e6 numbers per stream (from the instrumented serial SmallCrush count,
# 226,633,943 / 16), beyond the MLCG allocations of the CA (L = 6.5e6). This is an estimate, not a per-run measurement.
# They are not tests of nonoverlapping replicate segments. The allocation-bounded tests are in ../cross_stream_guarded.
T=${TESTU01:-/usr/local}; export LD_LIBRARY_PATH=$T/lib
for k in 0 1 2 3 4; do for a in leap block mrg; do ./xstream corr $a $k 4320000; done; done > corr_k0_4.txt
mkdir -p smallcrush_interleaved_uninterrupted
for k in $(seq 0 19); do for a in leap block mrg; do ./xstream smallcrush $a $k > smallcrush_interleaved_uninterrupted/sc_${a}_$k.txt 2>&1; done; done
