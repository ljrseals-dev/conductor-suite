#pragma once
#include "loader.hpp"
#include "pop.hpp"
#include "sol.hpp"
#include <cstdint>
#include <vector>

namespace conductor {

// The runtime is the single resident "process" in the appliance.
// It executes the FSM of the loaded game at the configured fps.
class Runtime {
public:
    Runtime(Pop& pop, Sol& sol, const ConductorGame& game);

    auto start() -> std::expected<int, std::string>;
    auto tick(std::uint64_t dt_ms) -> void;
    auto stop(int code) -> void;
    auto checkpoint(int slot_pid) -> bool;
    auto restore(int slot_pid) -> bool;

    auto ticks() const noexcept -> std::uint64_t { return tick_count_; }

private:
    Pop&            pop_;
    Sol&            sol_;
    ConductorGame   game_;
    int             pid_ = -1;
    std::uint64_t   tick_count_ = 0;
    std::vector<std::uint8_t> state_buffer_;  // serialized game state

    auto serialize() -> std::span<const std::uint8_t>;
    auto deserialize(std::span<const std::uint8_t>) -> void;
};

} // namespace conductor
