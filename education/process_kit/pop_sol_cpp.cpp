// A 3-process LIFO swapper in C++23. Same semantics as pop_sol_c.c.
// Build: c++ -std=c++23 pop_sol_cpp.cpp -o pop_sol_cpp
#include <array>
#include <cstdint>
#include <cstring>
#include <expected>
#include <iostream>
#include <span>
#include <vector>

constexpr int NPROC = 3;
constexpr int NSWP  = 2;
constexpr std::size_t IMAGE_SIZE = 256;

enum class State : std::uint8_t { Free, Ready, Running };

struct Proc {
    int   pid;
    int   slot;
    State state;
    int   parent;
};

class Sol {
public:
    auto push(int pid, std::span<const std::uint8_t> img) -> int {
        if (img.size() > IMAGE_SIZE) return -1;
        int s = find(pid);
        if (s < 0) {
            for (int i = 0; i < NSWP; ++i)
                if (owner_[i] == -1) { s = i; break; }
            if (s < 0) return -1;
            owner_[s] = pid;
        }
        std::memcpy(slots_[s].data(), img.data(), img.size());
        return s;
    }
    auto pop(int pid, std::span<std::uint8_t> out) const -> bool {
        int s = find(pid);
        if (s < 0 || out.size() < IMAGE_SIZE) return false;
        std::memcpy(out.data(), slots_[s].data(), IMAGE_SIZE);
        return true;
    }
    auto find(int pid) const -> int {
        for (int i = 0; i < NSWP; ++i)
            if (owner_[i] == pid) return i;
        return -1;
    }
private:
    std::array<std::array<std::uint8_t, IMAGE_SIZE>, NSWP> slots_{};
    std::array<int, NSWP> owner_{{-1, -1}};
};

int main() {
    std::array<Proc, NPROC> procs{};
    for (int i = 0; i < NPROC; ++i)
        procs[i] = {i, i, i == 0 ? State::Ready : State::Free, -1};

    int cpid = 0;
    std::cout << "initial: cpid=" << cpid << "\n";

    Sol sol;
    std::array<std::uint8_t, IMAGE_SIZE> img{};
    img.fill(0xAA);
    int slot = sol.push(cpid, img);
    if (slot < 0) { std::cout << "fork failed\n"; return 1; }
    cpid++;
    std::cout << "after fork: cpid=" << cpid
              << " slot_of_parent=" << slot << "\n";

    std::array<std::uint8_t, IMAGE_SIZE> out{};
    if (!sol.pop(cpid - 1, out)) {
        std::cout << "exit failed\n"; return 1;
    }
    cpid--;
    std::cout << "after exit: cpid=" << cpid
              << " restored_first_byte=0x" << std::hex
              << (int)out[0] << "\n";
}
