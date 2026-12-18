#pragma once
#include "runtime.hpp"

namespace conductor {

// Save-state API. The runtime's state is the only thing that needs
// checkpointing in a single-resident-process appliance.
struct Checkpoint {
    int                       slot_pid;
    std::uint64_t             tick_count;
    std::vector<std::uint8_t> state;
};

auto save(Runtime& rt, int slot_pid) -> bool;
auto load(Runtime& rt, int slot_pid) -> bool;

} // namespace conductor
