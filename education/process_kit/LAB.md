# Lab — Build a 3-Process LIFO Swapper

## Goal
Understand why LSX (Lycklama, 1976) fits 3 processes + 2 swap slots
into 16 KB of kernel, and why the LIFO discipline means the child
runs first.

## Steps
1. Compile and run `pop_sol_c.c`. Note that `cpid` increments on fork
   and decrements on exit.
2. Modify `NPROC` to 4 and `NSWP` to 3. What breaks? What does not?
3. Add a third operation `sleep` that marks the current process
   "blocked" but does not free its slot.
4. Add a `wake` that brings the parent back to ready without
   touching its swap slot.
5. Now re-implement in C++23 (already in `pop_sol_cpp.cpp`). Use
   `std::expected` for the error path. Add a `Proc::terminate` method.

## Discussion
- Why is LIFO correct for a single-user system?
- What happens if you swap out a *running* process?
- Why is there no MMU in LSX? What does removing it buy you?
- Compare with the `Pop`/`Sol` in `conductor-os/kernel/` — the API
  is the same, the implementation is more production-shaped.
