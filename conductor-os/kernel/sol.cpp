#include "sol.hpp"
#include <algorithm>

namespace conductor {

auto Sol::find_slot(int pid) const noexcept -> int {
    for (std::size_t i = 0; i < SWAP_SLOTS; ++i)
        if (used_[i] && owner_[i] == pid) return static_cast<int>(i);
    return -1;
}

auto Sol::push(int pid, std::span<const std::uint8_t> image) -> int {
    if (image.size() > IMAGE_SIZE) return -1;
    int existing = find_slot(pid);
    if (existing >= 0) {
        std::copy(image.begin(), image.end(),
                  slots_[existing].begin());
        sizes_[existing] = image.size();
        return existing;
    }
    for (std::size_t i = 0; i < SWAP_SLOTS; ++i) {
        if (!used_[i]) {
            std::copy(image.begin(), image.end(), slots_[i].begin());
            used_[i] = true;
            owner_[i] = pid;
            sizes_[i] = image.size();
            return static_cast<int>(i);
        }
    }
    return -1;
}

auto Sol::pop(int pid, std::span<std::uint8_t> image) const -> bool {
    int s = find_slot(pid);
    if (s < 0) return false;
    if (image.size() < sizes_[s]) return false;
    std::copy(slots_[s].begin(),
              slots_[s].begin() + sizes_[s],
              image.begin());
    return true;
}

auto Sol::has(int pid) const noexcept -> bool { return find_slot(pid) >= 0; }

auto Sol::free_slot(int pid) -> void {
    int s = find_slot(pid);
    if (s >= 0) { used_[s] = false; owner_[s] = -1; sizes_[s] = 0; }
}

auto Sol::count() const noexcept -> int {
    int n = 0;
    for (auto u : used_) if (u) ++n;
    return n;
}

} // namespace conductor
