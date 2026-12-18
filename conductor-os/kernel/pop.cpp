#include "pop.hpp"

namespace conductor {

auto Pop::init() -> void {
    for (int i = 0; i < MAX_PROCS; ++i) {
        procs_[i] = Process{i, -1, ProcState::Unused, 0, 0, 0, 0, -1, ""};
    }
}

auto Pop::spawn(int parent, int priority, std::string_view name)
    -> std::expected<int, int> {
    for (int i = 0; i < MAX_PROCS; ++i) {
        if (procs_[i].state == ProcState::Unused) {
            int pid = next_pid_++;
            procs_[i] = Process{pid, parent, ProcState::Ready, priority,
                                0, 0, 0, -1, name};
            return pid;
        }
    }
    return std::unexpected{-1};   // no free slot
}

auto Pop::terminate(int pid, int code) -> bool {
    for (auto& p : procs_) {
        if (p.pid == pid && p.state != ProcState::Unused) {
            p.exit_code = code;
            p.state = ProcState::Zombie;
            return true;
        }
    }
    return false;
}

auto Pop::get(int pid) -> Process* {
    for (auto& p : procs_)
        if (p.pid == pid) return &p;
    return nullptr;
}

auto Pop::get(int pid) const -> const Process* {
    for (const auto& p : procs_)
        if (p.pid == pid) return &p;
    return nullptr;
}

auto Pop::all() -> std::span<Process> { return procs_; }

auto Pop::count() const noexcept -> int {
    int n = 0;
    for (const auto& p : procs_)
        if (p.state != ProcState::Unused) ++n;
    return n;
}

} // namespace conductor
