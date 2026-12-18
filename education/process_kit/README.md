# Process Kit — POP/SOL classroom lab

Minimal 3-process LIFO swapper in C and C++23, faithful to LSX (Lycklama, 1976).

- `pop_sol_c.c` — pure C reference
- `pop_sol_cpp.cpp` — C++23 with `std::expected` / `std::span` style APIs
- `LAB.md` — exercises and discussion questions

Build:

```bash
cc pop_sol_c.c -o pop_sol_c && ./pop_sol_c
c++ -std=c++23 pop_sol_cpp.cpp -o pop_sol_cpp && ./pop_sol_cpp
```
