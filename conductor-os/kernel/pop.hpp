#pragma once
#include <array>
#include <cstdint>
#include <expected>
#include <span>
#include <string_view>

namespace conductor {

enum class ProcState : uint8_t { Unused, Ready, Running, Blocked, Zombie };

struct Process {
    int             pid;
    int             parent_pid;
    ProcState       state;
    int             priority;
    std::uint64_t   cpu_ticks;
    std::uint64_t   wake_tick;
    int             exit_code;
    int             swap_slot;
    std::string_view name;
};

inline constexpr int MAX_PROCS = 8;

class Pop {
public:
    Pop() = default;

    auto init() -> void;
    auto spawn(int parent, int priority, std::string_view name)
        -> std::expected<int, int>;
    auto terminate(int pid, int code) -> bool;
    auto get(int pid) -> Process*;
    auto get(int pid) const -> const Process*;
    auto all() -> std::span<Process>;
    auto count() const noexcept -> int;

private:
    std::array<Process, MAX_PROCS> procs_{};
    int next_pid_ = 1;
};

} // namespace conductor
