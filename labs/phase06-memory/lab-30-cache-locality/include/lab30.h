#ifndef LSL_LAB30_H
#define LSL_LAB30_H
#ifndef LSL_NOT_IMPLEMENTED
#define LSL_NOT_IMPLEMENTED 77
#endif
/* CLI: 0 success, 1 resource/runtime error, 2 usage, 77 untouched skeleton.
 * Non-void module APIs return an explicit error, never fabricated success.
 * Inputs/standard streams are borrowed; every acquired resource has one owner.
 * Do not call getters or inspect out parameters after a failed/ENOSYS call. */
#include <stddef.h>
#include <stdint.h>
enum lab30_access { LAB30_SEQUENTIAL,LAB30_RANDOM,LAB30_STRIDE };
enum lab30_layout { LAB30_PACKED,LAB30_PADDED };
struct lab30_result { uint64_t checksum,operations,wall_ns,cpu_ns; };
/* Borrow out, own/release arrays and permutation. Validate CLI bounds from TASK.
 * Every element read once per repeat; deterministic random permutation uses
 * seed and a documented PRNG (CLI seed=2026); stride=17 for power-of-two size.
 * 0=real measurements, -1/errno preserves out; no volatile thread sync. */
int lab30_measure_access(enum lab30_access order,size_t elements,size_t repeats,uint32_t seed,struct lab30_result *out);
/* Own/join threads, use per-thread C atomics; padded slot >=64B is a documented
 * experiment assumption, not a universal CPU cache-line claim. All resources
 * released before success. Error preserves out after partial-create cleanup. */
int lab30_measure_counters(enum lab30_layout layout,size_t threads,size_t iterations,struct lab30_result *out);

#endif
