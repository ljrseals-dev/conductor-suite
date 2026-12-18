#include "checkpoint.hpp"

namespace conductor {

auto save(Runtime& rt, int slot_pid) -> bool {
    return rt.checkpoint(slot_pid);
}

auto load(Runtime& rt, int slot_pid) -> bool {
    return rt.restore(slot_pid);
}

} // namespace conductor
