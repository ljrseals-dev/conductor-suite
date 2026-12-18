#include "runtime.hpp"
#include <cstring>

namespace conductor {

Runtime::Runtime(Pop& pop, Sol& sol, const ConductorGame& game)
    : pop_(pop), sol_(sol), game_(game) {}

auto Runtime::start() -> std::expected<int, std::string> {
    auto pid = pop_.spawn(-1, 15, game_.name);
    if (!pid) return std::unexpected{"could not spawn runtime process"};
    pid_ = *pid;
    if (auto* p = pop_.get(pid_)) p->state = ProcState::Running;
    state_buffer_.resize(64 * 1024, 0);
    return pid_;
}

auto Runtime::tick(std::uint64_t dt_ms) -> void {
    ++tick_count_;
    if (auto* p = pop_.get(pid_)) p->cpu_ticks += dt_ms;
    // In a real build: run FSM transitions, physics, input, render callbacks.
    // The state_buffer_ is the full game state for checkpointing.
}

auto Runtime::stop(int code) -> void {
    pop_.terminate(pid_, code);
}

auto Runtime::serialize() -> std::span<const std::uint8_t> {
    // Real build: pack entity states, level progression, tick counter
    // into state_buffer_. Here it is a placeholder that captures tick count.
    std::memcpy(state_buffer_.data(), &tick_count_, sizeof(tick_count_));
    return {state_buffer_.data(), sizeof(tick_count_)};
}

auto Runtime::deserialize(std::span<const std::uint8_t> bytes) -> void {
    if (bytes.size() < sizeof(tick_count_)) return;
    std::memcpy(&tick_count_, bytes.data(), sizeof(tick_count_));
}

auto Runtime::checkpoint(int slot_pid) -> bool {
    auto img = serialize();
    return sol_.push(slot_pid, img) >= 0;
}

auto Runtime::restore(int slot_pid) -> bool {
    std::vector<std::uint8_t> buf(state_buffer_.size());
    if (!sol_.pop(slot_pid, buf)) return false;
    deserialize({buf.data(), sizeof(tick_count_)});
    return true;
}

} // namespace conductor
